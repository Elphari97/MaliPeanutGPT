"""Generate and compare the standalone IC-G18 D24 clipping experiment."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

from ic_g15_clip import fragment_assembly, parse


SIZE = 128
D24 = (1 << 24) - 1
DEPTH_TOLERANCE = 1
BOUNDARY_PIXELS = 1
TRIANGLE = ((13, 19), (108, 31), (46, 114))
OVERLAP = ((29, 25), (117, 54), (55, 105))


def tri(a, b=(1, 1, 1), w=(1, 1, 1), depth=0.5, points=TRIANGLE):
    return [[x, y, weight, depth, da, db] for (x, y), weight, da, db in zip(points, w, a, b)]


def fixtures():
    return [
        ('disabled_negative', 0, tri((-1, -1, -1))),
        ('positive', 1, tri((1, 1, 1))),
        ('negative', 1, tri((-1, -1, -1))),
        ('zero', 1, tri((0, 0, 0))),
        ('crossing', 1, tri((-3, 2, 1))),
        ('perspective', 1, tri((-3, 2, 1), w=(1, 4, 2))),
        ('two_planes', 3, tri((-3, 2, 1), (2, -1, 2), w=(1, 4, 2))),
        ('overlap', 1, tri((1, 1, 1), depth=0.75) + tri((-3, 2, 1), depth=0.25, points=OVERLAP)),
    ]


def vertex_source(mask, native):
    lines = ['#version 450', 'layout(location=0) in vec4 position;', 'layout(location=1) in vec2 distance;']
    per_vertex = 'out gl_PerVertex { vec4 gl_Position;'
    if native and mask:
        per_vertex += f' float gl_ClipDistance[{mask.bit_count()}];'
    lines.append(per_vertex + ' };')
    if not native:
        lines += ['layout(location=17, component=0) out float plane0;',
                  'layout(location=17, component=1) out float plane1;']
    lines += ['void main() {', '    gl_Position = position;']
    if native:
        lines += [f'    gl_ClipDistance[{p}] = distance[{p}];' for p in range(mask.bit_count())]
    else:
        lines += ['    plane0 = distance.x;', '    plane1 = distance.y;']
    return '\n'.join(lines + ['}', ''])


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def inspect(vs_text, fs_text, native, mask):
    vs = parse(vs_text)
    assert any(r.op == 'OpCapability' and r.args == ('ClipDistance',) for r in vs) == bool(native and mask)
    assert not any(r.op == 'OpCapability' and r.args == ('CullDistance',) for r in vs)
    distance_decs = {r.args[-1] for r in vs if r.op in ('OpMemberDecorate', 'OpDecorate')}
    assert ('ClipDistance' in distance_decs) == bool(native and mask)
    assert 'CullDistance' not in distance_decs
    if native:
        return

    def scalar_interface(rows, storage):
        defs = {r.result: r for r in rows if r.result}
        entry, = (r for r in rows if r.op == 'OpEntryPoint')
        planes = set()
        for r in rows:
            if r.op != 'OpDecorate' or r.args[1:] != ('Location', '17'):
                continue
            var = r.args[0]
            decorations = {d.args[1]: d.args[2:] for d in rows if d.op == 'OpDecorate' and d.args[0] == var}
            assert not {'Flat', 'NoPerspective', 'Centroid', 'Sample'} & decorations.keys()
            assert var in entry.args[3:]
            pointer, declared_storage = defs[var].args
            assert defs[var].op == 'OpVariable' and declared_storage == storage
            pointer_storage, scalar = defs[pointer].args
            assert defs[pointer].op == 'OpTypePointer' and pointer_storage == storage
            assert defs[scalar].op == 'OpTypeFloat' and defs[scalar].args == ('32',)
            component = int(decorations['Component'][0])
            assert component in (0, 1) and component not in planes
            planes.add(component)
        return planes

    fs = parse(fs_text)
    assert scalar_interface(vs, 'Output') == {0, 1}
    assert scalar_interface(fs, 'Input') == {p for p in range(2) if mask & (1 << p)}
    assert not any(r.op == 'OpVariable' and r.args[1] == 'Output' for r in fs)
    assert [r.args[1] for r in fs if r.op == 'OpExecutionMode'] == ['OriginUpperLeft']
    assert sum(r.op == 'OpFOrdLessThan' for r in fs) == mask.bit_count()
    assert ('OpKill' in fs_text) == bool(mask)


def generate(out, tools):
    out.mkdir(parents=True, exist_ok=True)
    cases = fixtures()
    payload = bytearray(struct.pack('<I', len(cases)))
    for _, mask, vertices in cases:
        payload.extend(struct.pack('<II', mask, len(vertices)))
        for x, y, w, d, a, b in vertices:
            payload.extend(struct.pack('<6f', (2*x/SIZE-1)*w, (2*y/SIZE-1)*w, d*w, w, a, b))
    (out / 'cases.bin').write_bytes(payload)
    (out / 'cases.json').write_text(json.dumps(cases, indent=2), encoding='utf-8')
    print(f'cases.bin SHA256 {digest(payload)}')

    def run(tool, *args):
        cmd = [str(tools / (tool + '.exe')), *map(str, args)]
        print(subprocess.list2cmdline(cmd), flush=True)
        subprocess.run(cmd, check=True)

    def check(name):
        binary = out / (name + '.spv')
        dis = out / (name + '.dis.spvasm')
        data = binary.read_bytes()
        assert struct.unpack_from('<II', data) == (0x07230203, 0x00010300)
        run('spirv-val', '--target-env', 'vulkan1.3', binary)
        run('spirv-dis', '--raw-id', binary, '-o', dis)
        print(f'{name}: {len(data)} bytes SHA256 {digest(data)}')
        return dis.read_text(encoding='utf-8')

    for mask in (0, 1, 3):
        fragment = fragment_assembly({0: (17, 0), 1: (17, 1)}, mask)
        source = out / f'emu{mask}.fs.spvasm'
        source.write_text(fragment, encoding='utf-8')
        run('spirv-as', '--target-env', 'spv1.3', source, '-o', out / f'emu{mask}.fs.spv')
        fs_text = check(f'emu{mask}.fs')
        for native in (True, False):
            if not native and mask != 0:
                name = 'emu.vs'
            else:
                name = f'native{mask}.vs' if native else 'emu.vs'
                source = out / (name + '.glsl')
                source.write_text(vertex_source(mask, native), encoding='utf-8')
                run('glslc', '-fshader-stage=vertex', '--target-env=vulkan1.3', '--target-spv=spv1.3', source, '-o', out / (name + '.spv'))
            inspect(check(name), fs_text, native, mask)
        print(f'PASS fixture interface mask 0x{mask:02x}')


def affine(triangle, mask):
    def edge(a, b):
        ax, ay, *_ = a
        bx, by, *_ = b
        return ay-by, bx-ax, ax*by-bx*ay

    edges = [edge(triangle[(i+1) % 3], triangle[(i+2) % 3]) for i in range(3)]
    ax, ay, *_ = triangle[0]
    assert edges[0][0]*ax + edges[0][1]*ay + edges[0][2] > 0
    planes = [tuple(sum(e[axis]*v[4+p]*(4//v[2]) for e, v in zip(edges, triangle)) for axis in range(3))
              for p in range(2) if mask & (1 << p)]
    return edges, planes, round(triangle[0][3]*D24)


def oracle(case):
    _, mask, vertices = case
    triangles = [affine(vertices[i:i+3], mask) for i in range(0, len(vertices), 3)]
    depth, boundaries = [], []
    for y in range(SIZE):
        for x in range(SIZE):
            code, boundary = 0, False
            for edges, planes, d in triangles:
                tests = [a*(x+0.5)+b*(y+0.5)+c for a, b, c in edges+planes]
                margins = [BOUNDARY_PIXELS*math.hypot(a, b) for a, b, _ in edges+planes]
                if all(t >= -m for t, m in zip(tests, margins)):
                    boundary |= any(m and abs(t) <= m for t, m in zip(tests, margins))
                if all(t >= 0 for t in tests):
                    code = max(code, d)
            depth.append(code)
            boundaries.append(boundary)
    return depth, boundaries


def compare(out, modes):
    manifest = json.loads((out / 'cases.json').read_text(encoding='utf-8'))
    assert manifest == json.loads(json.dumps(fixtures())), 'fixture manifest mismatch'
    summary = []
    failed = False
    csv_path = out / ('mismatches-' + '-'.join(modes) + '.csv')
    with csv_path.open('w', newline='', encoding='utf-8') as file:
        rows = csv.writer(file)
        rows.writerow(['case', 'comparison', 'x', 'y', 'boundary', 'observed_D24', 'reference_D24', 'abs_diff', 'kind'])
        for index, case in enumerate(manifest):
            ref, boundary = oracle(case)
            name = case[0]
            results = {}

            def difference(label, a, b, tolerance, use_boundary):
                counts = dict(coverage=0, depth=0, interior_coverage=0, interior_depth=0, raw_code_changes=0)
                for i, (va, vb) in enumerate(zip(a, b)):
                    if va == vb:
                        continue
                    counts['raw_code_changes'] += 1
                    if (va != 0) != (vb != 0):
                        kind = 'coverage'
                    elif abs(va-vb) > tolerance:
                        kind = 'depth'
                    else:
                        kind = 'within_tolerance'
                    if kind != 'within_tolerance':
                        counts[kind] += 1
                        if not (use_boundary and boundary[i]):
                            counts['interior_' + kind] += 1
                    rows.writerow([name, label, i % SIZE, i // SIZE, int(boundary[i]), va, vb, abs(va-vb), kind])
                return counts

            for mode in modes:
                repeat = []
                hashes = []
                for run in (0, 1):
                    raw = (out / f'{mode}_{index}_{run}.d24').read_bytes()
                    codes = [v & D24 for v in struct.unpack(f'<{SIZE*SIZE}I', raw)]
                    repeat.append(codes)
                    hashes.append({'raw': digest(raw), 'depth24': digest(struct.pack(f'<{SIZE*SIZE}I', *codes))})
                results[mode] = repeat[0]
                det = difference(f'{mode} repeat', repeat[0], repeat[1], 0, False)
                cpu = difference(f'{mode} vs CPU', repeat[0], ref, DEPTH_TOLERANCE, True)
                failed |= bool(det['raw_code_changes'] or cpu['interior_coverage'] or cpu['interior_depth'])
                summary.append(dict(case=name, test=f'{mode} vs CPU', coverage=sum(v != 0 for v in repeat[0]),
                                    cpu_coverage=sum(v != 0 for v in ref), boundary_pixels=sum(boundary),
                                    comparisons=cpu, repeat=det, hashes=hashes))
            for first, second in [('A', 'B'), ('B', 'C')]:
                if first in results and second in results:
                    pair = difference(f'{second} vs {first}', results[second], results[first], DEPTH_TOLERANCE, True)
                    # Strict pair gate: any coverage or beyond-tolerance depth mismatch,
                    # including classified boundary differences, requires review before C.
                    failed |= bool(pair['coverage'] or pair['depth'])
                    summary.append(dict(case=name, test=f'{second} vs {first}', comparisons=pair))
    (out / ('summary-' + '-'.join(modes) + '.json')).write_text(json.dumps(summary, indent=2), encoding='utf-8')
    for row in summary:
        print(row['case'], row['test'], row.get('coverage', ''), row['comparisons'])
    return int(failed)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output', type=Path)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--tools', type=Path)
    group.add_argument('--compare', choices=('A', 'AB', 'ABC'))
    args = ap.parse_args()
    if args.tools:
        generate(args.output, args.tools)
    else:
        raise SystemExit(compare(args.output, tuple(args.compare)))
