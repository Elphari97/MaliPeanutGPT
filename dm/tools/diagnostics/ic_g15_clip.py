"""Offline SPIR-V assembly experiment for vertex-only, single-sample CLIP.

Inputs are raw-ID spirv-dis output and an explicit synthetic plane mask.
Validate the input and both assembled outputs independently with spirv-val.
"""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re


class Unsupported(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Unsupported(reason)


@dataclass(frozen=True)
class Instruction:
    result: str | None
    op: str
    args: tuple[str, ...]

    def __str__(self):
        code = ' '.join((self.op, *self.args))
        return f'{self.result} = {code}' if self.result else code


def parse(source):
    rows = []
    for line in source.splitlines():
        words = re.findall(r'"(?:\\.|[^"\\])*"|;.*|[^\s;]+', line)
        if words and words[-1].startswith(';'):
            words.pop()
        if words:
            result, op, args = (words[0], words[2], words[3:]) if words[1:2] == ['='] else (None, words[0], words[1:])
            rows.append(Instruction(result, op, tuple(args)))
    return rows


def pack_components(occupied, planes, component_limit):
    free = ((slot, component) for slot in range(component_limit // 4)
            if slot not in occupied for component in range(4))
    locations = {}
    for plane in sorted(planes):
        location = next(free, None)
        require(location is not None, 'no disjoint varying components within device limits')
        locations[plane] = location
    return locations


def fragment_assembly(locations, enabled_mask):
    active = {p: loc for p, loc in locations.items() if enabled_mask & (1 << p)}
    names = {p: f'%distance_{p}' for p in active}
    entry = 'OpEntryPoint Fragment %main "main"' + ''.join(f' {name}' for name in names.values())
    lines = ['OpCapability Shader', 'OpMemoryModel Logical GLSL450', entry, 'OpExecutionMode %main OriginUpperLeft']
    for plane, (slot, component) in active.items():
        lines += [f'OpDecorate {names[plane]} Location {slot}', f'OpDecorate {names[plane]} Component {component}']
    lines += ['%void = OpTypeVoid', '%function = OpTypeFunction %void', '%float = OpTypeFloat 32']
    if active:
        lines += ['%bool = OpTypeBool', '%input = OpTypePointer Input %float', '%zero = OpConstant %float 0']
        lines += [f'{name} = OpVariable %input Input' for name in names.values()]
    lines += ['%main = OpFunction %void None %function', '%entry = OpLabel']
    reject = None
    for plane, name in names.items():
        lines += [f'%value_{plane} = OpLoad %float {name}', f'%negative_{plane} = OpFOrdLessThan %bool %value_{plane} %zero']
        if reject is None:
            reject = f'%negative_{plane}'
        else:
            lines.append(f'%reject_{plane} = OpLogicalOr %bool {reject} %negative_{plane}')
            reject = f'%reject_{plane}'
    if reject:
        lines += ['OpSelectionMerge %keep None', f'OpBranchConditional {reject} %kill %keep', '%kill = OpLabel', 'OpKill', '%keep = OpLabel']
    return '\n'.join(lines + ['OpReturn', 'OpFunctionEnd', ''])


def lower(source, enabled_mask, *, cull_mask=0, existing_fragment=False, samples=1,
          stencil=False, early_tests=False, vertex_limit=128, fragment_limit=128):
    require(0 <= enabled_mask < 256, 'an explicit eight-bit CLIP mask is required')
    require(cull_mask == 0, 'primitive CULL is unsupported')
    require(not existing_fragment and samples == 1 and not stencil and not early_tests,
            'existing fragment shader, MSAA, stencil and early tests are unsupported')
    rows = parse(source)
    definitions = {row.result: row for row in rows if row.result}
    uses = defaultdict(set)
    for index, row in enumerate(rows):
        for arg in row.args:
            if arg.startswith('%'):
                uses[arg].add(index)

    def only(indices, predicate, reason):
        indices = list(indices)
        require(len(indices) == 1 and predicate(indices[0]), reason)
        return indices[0]

    def integer(result):
        constant = definitions.get(result)
        require(constant and constant.op == 'OpConstant' and len(constant.args) == 2 and
                definitions[constant.args[0]].op == 'OpTypeInt', 'dynamic index or non-integer index')
        return int(constant.args[1], 0)

    for row in rows:
        require(row.op not in {'OpDecorationGroup', 'OpGroupDecorate', 'OpGroupMemberDecorate', 'OpDecorateId', 'OpDecorateString', 'OpMemberDecorateString'},
                'indirect decorations are unsupported')
        require(row.op != 'OpDecorate' or row.args[1:] not in {('BuiltIn', 'ClipDistance'), ('BuiltIn', 'CullDistance')},
                'standalone distance built-in is unsupported')
    entry = only((i for i, row in enumerate(rows) if row.op == 'OpEntryPoint'),
                 lambda i: rows[i].args[0] == 'Vertex', 'expected a single vertex entry point')
    fn = only((i for i, row in enumerate(rows) if row.op == 'OpFunction'),
              lambda i: rows[i].result == rows[entry].args[1], 'expected a single entry function')
    first_label = only((i for i in [fn + 1] if i < len(rows)),
                       lambda i: rows[i].op == 'OpLabel', 'expected an entry basic block')
    block_end = next((i for i in range(first_label + 1, len(rows))
                      if rows[i].op.startswith('OpBranch') or rows[i].op in {'OpReturn', 'OpSwitch', 'OpUnreachable'}), fn)
    distance = [(i, row.args) for i, row in enumerate(rows) if row.op == 'OpMemberDecorate'
                and row.args[2:] in {('BuiltIn', 'ClipDistance'), ('BuiltIn', 'CullDistance')}]
    require(len(distance) == 2, 'expected exactly one ClipDistance and one CullDistance member')
    by_kind = {args[-1]: (i, args[0], int(args[1])) for i, args in distance}
    require(len(by_kind) == 2, 'expected both distance built-in members')
    _, struct, clip = by_kind['ClipDistance']
    _, cull_struct, cull = by_kind['CullDistance']
    fields = definitions[struct].args
    require(definitions[struct].op == 'OpTypeStruct' and struct == cull_struct and
            (clip, cull) == (len(fields) - 2, len(fields) - 1), 'distance members must be the final two fields')
    clip_array = definitions[fields[clip]]
    cull_array = definitions[fields[cull]]
    require(clip_array.op == cull_array.op == 'OpTypeArray' and
            clip_array.args[0] == cull_array.args[0], 'expected same-element distance arrays')
    scalar = clip_array.args[0]
    require(definitions[scalar].op == 'OpTypeFloat' and definitions[scalar].args == ('32',), 'expected FP32 distances')
    length = integer(clip_array.args[1])
    require(0 < length <= 8 and enabled_mask < (1 << length), 'mask or array length exceeds supported planes')

    updated = {}
    struct_uses = [i for i in uses[struct] if rows[i].op not in {'OpName', 'OpDecorate', 'OpMemberName', 'OpMemberDecorate'}]
    ptr_row = rows[only(struct_uses, lambda i: rows[i].op == 'OpTypePointer' and rows[i].args == ('Output', struct), 'shared or escaped per-vertex type')]
    block = rows[only(uses[ptr_row.result], lambda i: rows[i].op == 'OpVariable' and rows[i].args == (ptr_row.result, 'Output'), 'per-vertex output pointer escapes')].result
    require(block in rows[entry].args[3:], 'per-vertex block missing from interface')

    occupied = set()
    for out in (row for row in rows if row.op == 'OpVariable' and row.args[1] == 'Output' and row.result != block):
        require(out.result in rows[entry].args[3:], 'output missing from interface')
        pointee = definitions[definitions[out.args[0]].args[1]]
        scalar_type = definitions[pointee.args[0]] if pointee.op == 'OpTypeVector' else pointee
        require(scalar_type.op in {'OpTypeFloat', 'OpTypeInt'} and scalar_type.args[0] == '32', 'unsupported existing output shape')
        location_decs = [i for i in uses[out.result] if rows[i].op == 'OpDecorate' and rows[i].args[1] == 'Location']
        loc = int(rows[only(location_decs, lambda i: len(rows[i].args) == 3, 'missing or ambiguous output location')].args[2])
        require(0 <= loc < vertex_limit // 4, 'existing vertex output exceeds limit')
        occupied.add(loc)

    stores = {}
    initialized = set()
    scalar_ptr = None
    for i in sorted(uses[block]):
        row = rows[i]
        if i == entry or row.op == 'OpName':
            continue
        require(row.op in {'OpAccessChain', 'OpInBoundsAccessChain'} and row.args[1] == block, 'per-vertex variable escapes')
        member = integer(row.args[2])
        require(member != cull, 'CullDistance is accessed')
        if member != clip:
            continue
        require(len(row.args) == 4 and definitions[row.args[0]].args == ('Output', scalar), 'unsupported clip pointer shape')
        plane = integer(row.args[3])
        require(0 <= plane < length, 'clip plane out of bounds')
        require(scalar_ptr is None or scalar_ptr == row.args[0], 'multiple Output FP32 pointer types')
        scalar_ptr = row.args[0]
        targets = uses[row.result]
        require(targets, 'clip pointer without a direct store')
        for j in targets:
            store = rows[j]
            require(store.op == 'OpStore' and len(store.args) == 2 and store.args[0] == row.result,
                    'clip pointer escapes or has unsupported memory operands')
            stores[j] = plane
            if first_label < j < block_end:
                initialized.add(plane)
        updated[i] = None
    require(all(p in initialized for p in range(length) if enabled_mask & (1 << p)), 'enabled plane could be undefined on entry paths')

    planes = set(stores.values())
    locations = pack_components(occupied, planes, min(vertex_limit, fragment_limit))
    require(all(not ident.startswith('%ic15_') for ident in definitions), 'generated ID prefix collision')
    names = {p: f'%ic15_distance_{p}' for p in locations}
    updated[entry] = str(rows[entry]) + ''.join(f' {name}' for name in names.values())
    for j, plane in stores.items():
        updated[j] = f'OpStore {names[plane]} {rows[j].args[1]}'
    for i, row in enumerate(rows):
        if row.op in {'OpMemberDecorate', 'OpMemberName'} and row.args[0] == struct and int(row.args[1]) in {clip, cull}:
            updated[i] = None
        if row.op == 'OpCapability' and row.args[0] in {'ClipDistance', 'CullDistance'}:
            updated[i] = None
        if row.result == struct:
            updated[i] = f'{struct} = OpTypeStruct ' + ' '.join(fields[:-2])
    first_type = next(i for i, row in enumerate(rows) if row.op.startswith('OpType'))
    decorations = []
    declarations = []
    for plane, (slot, component) in locations.items():
        name = names[plane]
        decorations += [f'OpDecorate {name} Location {slot}', f'OpDecorate {name} Component {component}']
        declarations.append(f'{name} = OpVariable {scalar_ptr} Output')
    result = []
    for i, row in enumerate(rows):
        if i == first_type:
            result.extend(decorations)
        if i == fn:
            result.extend(declarations)
        value = updated.get(i, str(row))
        if value is not None:
            result.append(value)
    return '\n'.join(result) + '\n', fragment_assembly(locations, enabled_mask)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assembly', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--clip-mask', required=True, type=lambda value: int(value, 0))
    opt = parser.parse_args()
    try:
        vertex, fragment = lower(opt.assembly.read_text(encoding='utf-8'), opt.clip_mask)
    except (Unsupported, KeyError, IndexError, ValueError) as error:
        parser.error(str(error))
    opt.output.mkdir(parents=True, exist_ok=True)
    (opt.output / 'vertex.spvasm').write_text(vertex, encoding='utf-8')
    (opt.output / 'fragment.spvasm').write_text(fragment, encoding='utf-8')


if __name__ == '__main__':
    main()
