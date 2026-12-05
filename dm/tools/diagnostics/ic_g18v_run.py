"""Build, run, and independently verify the IC-G18V discriminating device matrix."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess

from ic_g18v_audit import D24_MASK, REPO_ROOT, SIZE, independent_oracle_4d

TRIANGLE = ((13, 19), (108, 31), (46, 114))
MIRROR_TRI = ((115, 19), (82, 114), (20, 31))


def make_verts(pts, w, d0, d1=(1.0, 1.0, 1.0), z=0.5):
    return [
        ((2.0 * x / SIZE - 1.0) * wi, (2.0 * y / SIZE - 1.0) * wi, z * wi, float(wi), float(a), float(b))
        for (x, y), wi, a, b in zip(pts, w, d0, d1)
    ]


CASES = [
    ("all_neg", 1, make_verts(TRIANGLE, (1, 1, 1), (-1, -1, -1))),
    ("mixed_w3", 1, make_verts(TRIANGLE, (1, 3, 2), (-3, 2, 1))),
    ("pos_ctrl", 1, make_verts(TRIANGLE, (1, 1, 1), (1, 1, 1))),
    ("zero_ctrl", 1, make_verts(TRIANGLE, (1, 1, 1), (0, 0, 0))),
    ("mirror_right_edge", 1, make_verts(MIRROR_TRI, (1, 1, 1), (1, 1, 1))),
]

SHADERS = {
    "vs_native_clip.vert": "#version 450\nlayout(location=0) in vec4 position;\nlayout(location=1) in vec2 distance;\nout gl_PerVertex { vec4 gl_Position; float gl_ClipDistance[1]; };\nvoid main() { gl_Position = position; gl_ClipDistance[0] = distance.x; }\n",
    "vs_native_cull.vert": "#version 450\nlayout(location=0) in vec4 position;\nlayout(location=1) in vec2 distance;\nout gl_PerVertex { vec4 gl_Position; float gl_CullDistance[1]; };\nvoid main() { gl_Position = position; gl_CullDistance[0] = distance.x; }\n",
    "vs_emu.vert": "#version 450\nlayout(location=0) in vec4 position;\nlayout(location=1) in vec2 distance;\nout gl_PerVertex { vec4 gl_Position; };\nlayout(location=17, component=0) out float plane0;\nvoid main() { gl_Position = position; plane0 = distance.x; }\n",
    "vs_omit.vert": "#version 450\nlayout(location=0) in vec4 position;\nlayout(location=1) in vec2 distance;\nout gl_PerVertex { vec4 gl_Position; };\nvoid main() { gl_Position = position; }\n",
    "fs_E.frag": "#version 450\nlayout(location=17, component=0) in float plane0;\nlayout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;\nlayout(location=0) out vec2 color;\nvoid main() { if (plane0 < 0.0) discard; atomicAdd(c.before, 1); if ((int(gl_FragCoord.x) & 3) == 0) discard; atomicAdd(c.after, 1); color = vec2(11.0, 22.0); }\n",
    "fs_L.frag": "#version 450\nlayout(location=17, component=0) in float plane0;\nlayout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;\nlayout(location=0) out vec2 color;\nvoid main() { atomicAdd(c.before, 1); if (plane0 < 0.0) discard; if ((int(gl_FragCoord.x) & 3) == 0) discard; atomicAdd(c.after, 1); color = vec2(11.0, 22.0); }\n",
    "fs_Ea.frag": "#version 450\nlayout(early_fragment_tests) in;\nlayout(location=17, component=0) in float plane0;\nlayout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;\nlayout(location=0) out vec2 color;\nvoid main() { if (plane0 < 0.0) discard; atomicAdd(c.before, 1); if ((int(gl_FragCoord.x) & 3) == 0) discard; atomicAdd(c.after, 1); color = vec2(11.0, 22.0); }\n",
    "fs_F.frag": "#version 450\nlayout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;\nlayout(location=0) out vec2 color;\nvoid main() { atomicAdd(c.before, 1); if ((int(gl_FragCoord.x) & 3) == 0) discard; atomicAdd(c.after, 1); color = vec2(11.0, 22.0); }\n",
    "fs_N_late.frag": "#version 450\nlayout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;\nlayout(location=0) out vec2 color;\nvoid main() { atomicAdd(c.before, 1); if ((int(gl_FragCoord.x) & 3) == 0) discard; atomicAdd(c.after, 1); color = vec2(11.0, 22.0); }\n",
    "fs_N_early.frag": "#version 450\nlayout(early_fragment_tests) in;\nlayout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;\nlayout(location=0) out vec2 color;\nvoid main() { atomicAdd(c.before, 1); if ((int(gl_FragCoord.x) & 3) == 0) discard; atomicAdd(c.after, 1); color = vec2(11.0, 22.0); }\n",
}

MATRIX = [
    ("S", "E"), ("S", "L"), ("S", "Ea"), ("S", "F"),
    ("P", "N_vsonly"), ("P", "N_late"), ("P", "N_early"), ("P", "CULL_late"), ("P", "CULL_vsonly"),
    ("F", "N_early"), ("F", "CULL_late"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ndk", type=Path, required=True)
    ap.add_argument("--adb", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--diag", type=Path, default=REPO_ROOT / ".mali-dev" / "diagnostics")
    args = ap.parse_args()

    build = args.out / "probe_build"
    inputs = build / "inputs"
    run_out = args.out / "device_run"
    inputs.mkdir(parents=True, exist_ok=True)
    run_out.mkdir(parents=True, exist_ok=True)

    payload = bytearray(struct.pack("<I", len(CASES)))
    for _, mask, verts in CASES:
        payload.extend(struct.pack("<II", mask, len(verts)))
        for v in verts:
            payload.extend(struct.pack("<6f", *v))
    (inputs / "cases_v.bin").write_bytes(payload)

    tools = args.ndk / "shader-tools" / "windows-x86_64"
    clang = args.ndk / "toolchains" / "llvm" / "prebuilt" / "windows-x86_64" / "bin" / "clang++.exe"
    for filename, src in SHADERS.items():
        p = inputs / filename
        p.write_text(src, encoding="utf-8")
        spv = inputs / (p.stem + ".spv")
        subprocess.run([str(tools / "glslc.exe"), "--target-env=vulkan1.3", "--target-spv=spv1.3", str(p), "-o", str(spv)], check=True)
        subprocess.run([str(tools / "spirv-val.exe"), "--target-env", "vulkan1.3", str(spv)], check=True)

    exe = build / "ic_g18v_probe"
    probe_cpp = Path(__file__).resolve().parent / "ic_g18v_probe.cpp"
    subprocess.run([
        str(clang), "--target=aarch64-linux-android31", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror",
        "-static-libstdc++", "-I", str(REPO_ROOT / "dm/third_party/vulkan-headers/include"),
        "-I", str(REPO_ROOT / "dm/third_party/libadrenotools/include"),
        str(probe_cpp), "-ldl", "-o", str(exe),
    ], check=True)

    def adb(*cmd, check=True):
        return subprocess.run([str(args.adb), *map(str, cmd)], check=check, capture_output=True, text=True, timeout=60)

    devs = [l for l in adb("devices").stdout.splitlines() if l.endswith("\tdevice")]
    assert len(devs) == 1, f"Expected 1 device, got {devs}"
    assert adb("shell", "getprop", "ro.product.model").stdout.strip() == "2506BPN68G"

    remote = "/data/local/tmp/malipeanut-icg18v"
    adb("shell", "rm", "-rf", remote)
    adb("shell", "mkdir", "-p", f"{remote}/inputs", f"{remote}/hooks", f"{remote}/faux", f"{remote}/panvk", f"{remote}/out")
    adb("push", exe, f"{remote}/ic_g18v_probe")
    adb("shell", "chmod", "700", f"{remote}/ic_g18v_probe")
    for f in sorted(inputs.glob("*.spv")) + [inputs / "cases_v.bin"]:
        adb("push", f, f"{remote}/inputs/{f.name}")
    adb("push", args.diag / "ic-g18/run-g18de-20261206-025753-500698/libvulkan_panfrost.so", f"{remote}/panvk/libvulkan_panfrost.so")
    adb("push", args.diag / "ic-g18/driver/libvulkan_panfrost.so", f"{remote}/faux/libvulkan_panfrost.so")
    hooks_dir = REPO_ROOT / "android/app/build/intermediates/stripped_native_libs/debug/stripDebugDebugSymbols/out/lib/arm64-v8a"
    for lib in ("libnxadreno.so", "libmain_hook.so", "libhook_impl.so"):
        adb("push", hooks_dir / lib, f"{remote}/hooks/{lib}")
    libcpp = hooks_dir / "libc++_shared.so"
    if not libcpp.is_file():
        libcpp = args.ndk / "toolchains/llvm/prebuilt/windows-x86_64/sysroot/usr/lib/aarch64-linux-android/libc++_shared.so"
    adb("push", libcpp, f"{remote}/hooks/libc++_shared.so")

    for drv, mode in MATRIX:
        for rep in (0, 1):
            key = f"{drv}_{mode}_r{rep}"
            sub = f"{remote}/out/{key}"
            adb("shell", "mkdir", "-p", sub)
            drv_dir = f"{remote}/faux/" if drv == "F" else f"{remote}/panvk/"
            env_prefix = f"LD_LIBRARY_PATH={remote}/hooks " if drv == "F" else ""
            cmd = f"MESA_SHADER_CACHE_DISABLE=true {env_prefix}{remote}/ic_g18v_probe {drv} {mode} {remote}/inputs {sub} {remote}/hooks/ {drv_dir} {rep}"
            res = adb("shell", cmd, check=False)
            local_dir = run_out / key
            local_dir.mkdir(parents=True, exist_ok=True)
            (local_dir / "driver.log").write_text(res.stdout + res.stderr, encoding="utf-8")
            adb("pull", f"{sub}/.", local_dir, check=False)
            print(f"{key:18s}: exit={res.returncode}")

    raw_bin = (inputs / "cases_v.bin").read_bytes()
    off = 4
    oracles = []
    for name, _, _ in CASES:
        mask, nv = struct.unpack_from("<II", raw_bin, off)
        off += 8
        verts = [struct.unpack_from("<6f", raw_bin, off + 24 * k) for k in range(nv)]
        off += 24 * nv
        d_clip, _ = independent_oracle_4d(verts, mask, mode="CLIP")
        d_cull, _ = independent_oracle_4d(verts, mask, mode="CULL")
        oracles.append({"name": name, "clip": d_clip, "cull": d_cull})

    summary = {}
    for drv, mode in MATRIX:
        has_fs = mode not in ("N_vsonly", "CULL_vsonly")
        is_cull = mode.startswith("CULL_")
        early = mode in ("Ea", "N_early")
        rows = []
        for idx, o in enumerate(oracles):
            base_ref = o["cull"] if is_cull else o["clip"]
            surv_ref = [v if ((p % SIZE) & 3) != 0 else 0 for p, v in enumerate(base_ref)] if has_fs else base_ref
            exp_d = base_ref if (early or not has_fs) else surv_ref
            exp_s = [1 if v != 0 else 0 for v in exp_d]
            exp_c = [v != 0 for v in surv_ref] if has_fs else None
            exp_at = [sum(v != 0 for v in base_ref), sum(exp_c)] if has_fs else None
            p0 = run_out / f"{drv}_{mode}_r0" / f"{drv}_{mode}_c{idx}_r0"
            p1 = run_out / f"{drv}_{mode}_r1" / f"{drv}_{mode}_c{idx}_r1"
            d0, d1 = p0.with_suffix(".d24").read_bytes(), p1.with_suffix(".d24").read_bytes()
            s0, s1 = p0.with_suffix(".s8").read_bytes(), p1.with_suffix(".s8").read_bytes()
            obs_d = [v & D24_MASK for (v,) in struct.iter_unpack("<I", d0)]
            obs_s = list(s0)
            repro = (d0 == d1) and (s0 == s1)
            obs_c = obs_a = None
            if has_fs:
                c0, c1 = p0.with_suffix(".rg32f").read_bytes(), p1.with_suffix(".rg32f").read_bytes()
                a0, a1 = p0.with_suffix(".atomic").read_bytes(), p1.with_suffix(".atomic").read_bytes()
                repro = repro and (c0 == c1) and (a0 == a1)
                obs_c = [rg == (11.0, 22.0) for rg in struct.iter_unpack("<ff", c0)]
                obs_a = list(struct.unpack("<II", a0))
            rows.append({
                "case": o["name"], "repro": repro,
                "depth_exact": obs_d == exp_d, "stencil_exact": obs_s == exp_s,
                "color_exact": (obs_c == exp_c) if has_fs else None,
                "atomics_exact": (obs_a == exp_at) if has_fs else None,
                "sha256_d24": hashlib.sha256(d0).hexdigest(),
            })
        summary[f"{drv}_{mode}"] = rows
    (run_out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
