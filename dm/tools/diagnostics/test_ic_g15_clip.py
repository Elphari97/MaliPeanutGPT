"""Build and inspect offline clip fixtures using the supplied NDK tools."""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess

from ic_g15_clip import Unsupported, lower, parse


def check_raises(source, message, **options):
    try:
        lower(source, options.pop('enabled_mask', 1), **options)
    except Unsupported as error:
        assert message in str(error), str(error)
    else:
        raise AssertionError(f'expected rejection: {message}')
    print(f'PASS reject: {message}')


def locations(source):
    rows = parse(source)
    decorations = {(r.args[0], r.args[1]): int(r.args[2]) for r in rows
                   if r.op == 'OpDecorate' and r.args[1] in {'Location', 'Component'}}
    return {key: (loc, decorations[key, 'Component']) for (key, kind), loc in decorations.items()
            if kind == 'Location' and (key, 'Component') in decorations}


def distance_interface(source, storage):
    rows = parse(source)
    definitions = {row.result: row for row in rows if row.result}
    entry, = (row for row in rows if row.op == 'OpEntryPoint')
    interface = {}
    for var, slot in locations(source).items():
        assert var in entry.args[3:]
        declaration = definitions[var]
        assert declaration.op == 'OpVariable' and declaration.args[1:] == (storage,)
        pointer = definitions[declaration.args[0]]
        assert pointer.op == 'OpTypePointer' and pointer.args[0] == storage
        scalar = definitions[pointer.args[1]]
        assert scalar.op == 'OpTypeFloat' and scalar.args == ('32',)
        assert not any(row.op == 'OpDecorate' and row.args[0] == var and
                       row.args[1] in {'Flat', 'NoPerspective', 'Sample', 'Centroid'} for row in rows)
        assert slot not in interface
        interface[slot] = var
    return interface


def reference_samples():
    # Offline oracle for fixture construction, with positive clip-space w.
    def passes(distances, weights, w, mask):
        return all(sum(l * d / v for d, l, v in zip(values, weights, w)) >= 0
                   for p, values in enumerate(distances) if mask & (1 << p))

    mid = (0.5, 0.25, 0.25)
    uniform = (1, 1, 1)
    assert passes([(2, 3, 1)], mid, uniform, 1)
    assert not passes([(-2, -3, -1)], mid, uniform, 1)
    assert passes([(0, 0, 0)], mid, uniform, 1)
    assert passes([(-0.0, 0.0, -0.0)], mid, uniform, 1)
    assert passes([(-1, -1, -1)], mid, uniform, 0)
    assert passes([(-1, 1, 1)], mid, uniform, 1)
    assert not passes([(-1, 1, 1)], mid, (0.5, 2, 2), 1)
    assert passes([(-1, 1, 1)], (0.1, 0.5, 0.4), uniform, 1)
    assert not passes([(1, 1, 1), (-1, -1, -1)], mid, uniform, 3)
    print('PASS CPU sign oracle: positive, negative, zero, disabled, multiple, crossing, perspective')


def main():
    args = argparse.ArgumentParser(description=__doc__)
    for argument in ('sdk_tools', 'original', 'output'):
        args.add_argument(argument, type=Path)
    options = args.parse_args()

    def spirv(tool, *command):
        exe = options.sdk_tools / (tool + '.exe')
        print(subprocess.list2cmdline([str(exe), *map(str, command)]), flush=True)
        subprocess.run([exe, *command], check=True)

    output = options.output
    output.mkdir(parents=True, exist_ok=True)
    original = output / 'original.spvasm'
    # Keeping the source's SPIR-V 1.3 version also keeps its entry-interface rules.
    header = bytes.fromhex('0302230700030100')  # magic and version words, little endian
    assert options.original.read_bytes().startswith(header)
    spirv('spirv-val', '--target-env', 'vulkan1.3', options.original)
    spirv('spirv-dis', '--raw-id', options.original, '-o', original)
    source = original.read_text(encoding='utf-8')
    for label, mask in [('plane0', 1), ('disabled', 0), ('planes0_2_7', 0x85)]:
        vertex, fragment = lower(source, mask)
        vs_locations = locations(vertex)
        assert set(vs_locations.values()) == {(slot, component) for slot in (17, 18) for component in range(4)}
        assert set(locations(fragment).values()) == {loc for p, loc in enumerate(vs_locations.values()) if mask & (1 << p)}
        assert 'OpStore %ic15_distance_0 %359' in vertex
        assert sum(r.op == 'OpStore' and r.args[0].startswith('%ic15_distance_') for r in parse(vertex)) == 9
        assert sum(r.op == 'OpFOrdLessThan' for r in parse(fragment)) == mask.bit_count()
        assert ('OpKill' in fragment) == bool(mask)
        assert 'EarlyFragmentTests' not in fragment and 'FragDepth' not in fragment
        assert not any(r.op == 'OpVariable' and r.args[1] == 'Output' for r in parse(fragment))
        assert 'BuiltIn ClipDistance' not in vertex and 'BuiltIn CullDistance' not in vertex
        assembled = {}
        for stage, assembly in [('vs', vertex), ('fs', fragment)]:
            asm = output / f'{label}.{stage}.spvasm'
            binary = output / f'{label}.{stage}.spv'
            dis = output / f'{label}.{stage}.dis.spvasm'
            asm.write_text(assembly, encoding='utf-8')
            spirv('spirv-as', '--target-env', 'spv1.3', '--preserve-numeric-ids', asm, '-o', binary)
            spirv('spirv-val', '--target-env', 'vulkan1.3', binary)
            spirv('spirv-dis', '--raw-id', binary, '-o', dis)
            data = binary.read_bytes()
            assert data.startswith(header)
            assembled[stage] = dis.read_text(encoding='utf-8')
            print(f'PASS {binary.name}: SPIR-V 1.3, {len(data)} bytes, SHA256 {hashlib.sha256(data).hexdigest().upper()}')
        outputs = distance_interface(assembled['vs'], 'Output')
        inputs = distance_interface(assembled['fs'], 'Input')
        assert set(inputs) == set(locations(fragment).values()) and inputs.keys() <= outputs.keys()
        assert any(r.op == 'OpStore' and r.args == (outputs[(17, 0)], '%359') for r in parse(assembled['vs']))
        print(f'PASS {label} assembled stage interface and live plane-0 store')

    collision = source.replace('OpDecorate %382 Location 16', 'OpDecorate %382 Location 17')
    assert locations(lower(collision, 1)[0])['%ic15_distance_0'] == (16, 0)
    print('PASS occupied-slot relocation')
    check_raises(source, 'no disjoint varying components', fragment_limit=68)
    check_raises(source, 'primitive CULL', cull_mask=1)
    check_raises(source, 'existing fragment shader', existing_fragment=True)
    check_raises(source, 'MSAA', samples=4)
    check_raises(source, 'stencil', stencil=True)
    check_raises(source, 'early tests', early_tests=True)
    dynamic = re.sub(r'(%362\s*= OpAccessChain %132 %31 %139) %135', r'\1 %ic_index', source)
    dynamic = dynamic.replace('%362 =', '%ic_index = OpIAdd %6 %135 %131\n%362 =')
    check_raises(dynamic, 'dynamic index')
    check_raises(source.replace('OpStore %362 %359', '%ic_copy = OpCopyObject %132 %362\nOpStore %ic_copy %359'), 'clip pointer escapes')
    check_raises(source.replace('OpAccessChain %132 %31 %139 %135', 'OpAccessChain %132 %31 %141 %135', 1), 'CullDistance is accessed')
    check_raises(source.replace('OpStore %143 %137', 'OpStore %143 %137 Volatile'), 'unsupported memory operands')
    in_bounds = source.replace('OpAccessChain %132 %31 %139 %135', 'OpInBoundsAccessChain %132 %31 %139 %135')
    assert lower(in_bounds, 1) == lower(source, 1)
    print('PASS direct InBoundsAccessChain')
    reference_samples()


if __name__ == '__main__':
    main()
