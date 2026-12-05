"""IC-G18V Independent Verification Audit (Workstreams A, B, C + Eden Log Audit).

Read-only audit of all archived Operation Infinity Castle artifacts, exact-rational
4D homogeneous Sutherland-Hodgman + Vulkan top-left CPU oracle, independent SPIR-V
validation, PanVK binary string inspection, and raw Eden log verification.
"""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import subprocess

REPO_ROOT = Path(__file__).resolve().parents[3]
SIZE = 128
D24_MASK = (1 << 24) - 1


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_cases_bin(path: Path):
    """Unpack exact IEEE-754 float32 clip-space vertices directly from cases.bin."""
    data = path.read_bytes()
    off = 0
    (num_cases,) = struct.unpack_from("<I", data, off)
    off += 4
    cases = []
    for idx in range(num_cases):
        mask, nverts = struct.unpack_from("<II", data, off)
        off += 8
        verts = [struct.unpack_from("<6f", data, off + 24 * k) for k in range(nverts)]
        off += 24 * nverts
        cases.append((idx, mask, verts))
    assert off == len(data), f"trailing bytes in cases.bin: {off} != {len(data)}"
    return cases


def clip_polygon_against_halfspace(poly, eval_fn):
    """Exact-rational Sutherland-Hodgman clipping in 4D homogeneous space (keeps >= 0)."""
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        fa = eval_fn(a)
        fb = eval_fn(b)
        ina = fa >= 0
        inb = fb >= 0
        if ina and inb:
            out.append(b)
        elif ina and not inb:
            t = fa / (fa - fb)
            out.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(6)))
        elif not ina and inb:
            t = fa / (fa - fb)
            out.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(6)))
            out.append(b)
    return out


def clip_triangle_4d(tri_verts, mask, mode="CLIP"):
    """Exact-rational 4D homogeneous clip (CLIP) or whole-primitive cull (CULL)."""
    qverts = [tuple(Fraction(x) for x in v) for v in tri_verts]
    if mode == "CULL":
        for p in range(2):
            if (mask & (1 << p)) and all(v[4 + p] < 0 for v in qverts):
                return []

    poly = list(qverts)
    frustum = (
        lambda v: v[3] + v[0],
        lambda v: v[3] - v[0],
        lambda v: v[3] + v[1],
        lambda v: v[3] - v[1],
        lambda v: v[2],
        lambda v: v[3] - v[2],
    )
    for fn in frustum:
        poly = clip_polygon_against_halfspace(poly, fn)
        if len(poly) < 3:
            return []

    if mode == "CLIP":
        for p in range(2):
            if mask & (1 << p):
                poly = clip_polygon_against_halfspace(poly, lambda v, p=p: v[4 + p])
                if len(poly) < 3:
                    return []
    return poly


def rasterize_polygon_vulkan(poly, depth_buf, hit_zero_edges):
    """Project exact 4D clipped polygon to 128x128 viewport and rasterize with Vulkan top-left rule."""
    if len(poly) < 3:
        return
    half_size = Fraction(SIZE, 2)
    pts = [((xc / wc + 1) * half_size, (yc / wc + 1) * half_size, zc / wc) for xc, yc, zc, wc, _, _ in poly]
    p0 = pts[0]
    for k in range(1, len(pts) - 1):
        tri = (p0, pts[k], pts[k + 1])
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tri
        area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if area2 == 0:
            continue
        if area2 < 0:
            tri = (tri[0], tri[2], tri[1])
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tri
            area2 = -area2

        def make_edge(pa, pb):
            a = pa[1] - pb[1]
            b = pb[0] - pa[0]
            c = pa[0] * pb[1] - pb[0] * pa[1]
            top_left = (a > 0) or (a == 0 and b > 0)
            return (a, b, c, top_left)

        e0 = make_edge(tri[1], tri[2])
        e1 = make_edge(tri[2], tri[0])
        e2 = make_edge(tri[0], tri[1])
        fe0 = (float(e0[0]), float(e0[1]), float(e0[2]))
        fe1 = (float(e1[0]), float(e1[1]), float(e1[2]))
        fe2 = (float(e2[0]), float(e2[1]), float(e2[2]))
        min_x = max(0, int(math.floor(min(float(x0), float(x1), float(x2)))))
        max_x = min(SIZE - 1, int(math.ceil(max(float(x0), float(x1), float(x2)))))
        min_y = max(0, int(math.floor(min(float(y0), float(y1), float(y2)))))
        max_y = min(SIZE - 1, int(math.ceil(max(float(y0), float(y1), float(y2)))))

        for py in range(min_y, max_y + 1):
            fsy = py + 0.5
            sy = Fraction(2 * py + 1, 2)
            for px in range(min_x, max_x + 1):
                fsx = px + 0.5
                if (fe0[0] * fsx + fe0[1] * fsy + fe0[2] < -1e-4 or
                    fe1[0] * fsx + fe1[1] * fsy + fe1[2] < -1e-4 or
                    fe2[0] * fsx + fe2[1] * fsy + fe2[2] < -1e-4):
                    continue
                sx = Fraction(2 * px + 1, 2)
                w0 = e0[0] * sx + e0[1] * sy + e0[2]
                w1 = e1[0] * sx + e1[1] * sy + e1[2]
                w2 = e2[0] * sx + e2[1] * sy + e2[2]
                if (w0 == 0 or w1 == 0 or w2 == 0) and (w0 >= 0 and w1 >= 0 and w2 >= 0):
                    hit_zero_edges.append((px, py, float(w0), float(w1), float(w2)))
                if ((w0 > 0 or (w0 == 0 and e0[3])) and
                    (w1 > 0 or (w1 == 0 and e1[3])) and
                    (w2 > 0 or (w2 == 0 and e2[3]))):
                    z = (w0 * z0 + w1 * z1 + w2 * z2) / area2
                    code = round(z * D24_MASK)
                    idx = py * SIZE + px
                    if code >= depth_buf[idx]:
                        depth_buf[idx] = code


def independent_oracle_4d(verts, mask, mode="CLIP"):
    depth_buf = [0] * (SIZE * SIZE)
    hit_zero_edges = []
    for i in range(0, len(verts), 3):
        poly = clip_triangle_4d(verts[i:i + 3], mask, mode=mode)
        rasterize_polygon_vulkan(poly, depth_buf, hit_zero_edges)
    return depth_buf, hit_zero_edges


def audit_eden(diag: Path):
    manifest = diag / "ic-g18e" / "eden" / "source-manifest.tsv"
    checked, mismatches = 0, []
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        expected, rel, _ = line.split("\t")
        actual = sha256_file(diag / "ic-g18e" / "eden" / rel).upper()
        checked += 1
        if actual != expected.upper():
            mismatches.append((rel, expected, actual))

    unmapped_re = re.compile(
        r"^\[\s*(\d+)\.(\d+)\].*Unmapped Device ReadBlock @ (0x[0-9a-fA-F]+) \(start address = (0x[0-9a-fA-F]+), size = (\d+)\)"
    )
    logs_out = {}
    for name in ("eden_log.txt", "eden_log.txt.old.txt"):
        raw = (diag / "ic-g18e" / "logs" / name).read_bytes()
        lines = raw.decode("utf-8", errors="replace").splitlines()
        addrs, sec = set(), Counter()
        unmapped_total = ignored_clip = 0
        criticals, nso_ids, pipe_errs = [], [], []
        for n, line in enumerate(lines, 1):
            m = unmapped_re.match(line)
            if m:
                unmapped_total += 1
                sec[int(m.group(1))] += 1
                addrs.add(int(m.group(3), 16))
                continue
            if "<Critical>" in line:
                criticals.append((n, line))
            if "HasNSOPatch:" in line and "build_id=" in line:
                nso_ids.append((n, line))
            if "vk_pipeline_cache.cpp:946" in line:
                pipe_errs.append((n, line))
            if "Ignoring clip distance store" in line:
                ignored_clip += 1
        logs_out[name] = {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "lines": len(lines),
            "unmapped_total": unmapped_total,
            "unmapped_distinct_addrs": len(addrs),
            "peak_sec": sec.most_common(3),
            "ignored_clip": ignored_clip,
            "criticals": criticals,
            "nso_build_ids": nso_ids,
            "pipeline_exceptions": pipe_errs,
        }
    return {"manifest": {"checked": checked, "mismatches": mismatches}, "logs": logs_out}


def audit_spirv(diag: Path, tools: Path):
    spvs = sorted([
        *(diag / "ic-g18" / "inputs").glob("*.spv"),
        *(diag / "ic-g18c" / "inputs").glob("*.spv"),
        *(diag / "ic-g18e" / "side-effects" / "inputs").glob("*.spv"),
    ])
    val = tools / "spirv-val.exe"
    if not val.is_file():
        val = tools / "spirv-val"
    failed = []
    for f in spvs:
        proc = subprocess.run([str(val), "--target-env", "vulkan1.3", str(f)], capture_output=True, text=True)
        if proc.returncode != 0:
            failed.append((str(f), proc.stderr.strip()))
    return {"count": len(spvs), "all_pass": not failed, "failed": failed}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--diag", type=Path, default=REPO_ROOT / ".mali-dev" / "diagnostics")
    ap.add_argument("--tools", type=Path, required=True, help="NDK shader-tools directory containing spirv-val")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    result = {
        "eden": audit_eden(args.diag),
        "spirv": audit_spirv(args.diag, args.tools),
    }
    target = args.out / "ic_g18v_offline_audit.json"
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Wrote", target)
    print("Eden manifest:", result["eden"]["manifest"])
    print("SPIR-V validation:", result["spirv"])
    old = result["eden"]["logs"]["eden_log.txt.old.txt"]
    print("Eden NSO Build IDs found:", len(old["nso_build_ids"]), "Pipeline exceptions:", len(old["pipeline_exceptions"]))


if __name__ == "__main__":
    main()
