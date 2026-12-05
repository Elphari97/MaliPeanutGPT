"""Compare IC-G18E captures independently with the preserved CPU clipping oracle."""

import argparse
import hashlib
import json
from pathlib import Path
import struct

from ic_g18_fixtures import D24, SIZE, fixtures, oracle


def mask(values):
    return tuple(bool(value) for value in values)


def summarize(actual, expected, border):
    out = dict(covered=sum(mask(actual)), expected=sum(mask(expected)), fp_interior=0, fp_boundary=0,
               fn_interior=0, fn_boundary=0, value_differences=0, max_mutual_error=0)
    for value, ref, edge in zip(actual, expected, border, strict=True):
        if bool(value) != bool(ref):
            out[('fp' if value else 'fn') + ('_boundary' if edge else '_interior')] += 1
        elif value and ref:
            out['value_differences'] += value != ref
            out['max_mutual_error'] = max(out['max_mutual_error'], abs(value - ref))
    return out


def apply_existing_discard(values):
    return tuple(value if (i % SIZE) % 4 else 0 for i, value in enumerate(values))


def expected_outputs(values, early):
    surviving = apply_existing_discard(values)
    depth = tuple(values) if early else surviving
    return dict(depth=depth, stencil=mask(depth), color=mask(surviving))


def main(run):
    statuses = json.loads((run / 'execution.json').read_text(encoding='utf-8'))
    results = {}
    for mode in ('D', 'E', 'L', 'F', 'Da', 'Ea', 'Fa'):
        rows = results[mode] = []
        for i, case in enumerate(fixtures()):
            name, enabled, vertices = case
            clipped, boundary = oracle(case)
            full, _ = oracle((name, 0, vertices))
            early = mode.endswith('a')
            reference = expected_outputs(clipped, early)
            ignore_reference = expected_outputs(full, early)
            case_row = {'case': name, 'enabled': enabled, 'reps': []}
            rows.append(case_row)
            for rep in range(2):
                key = f'{mode}/{rep}'
                base = run / key / f'{mode}_{i}_{rep}.d24'
                record = dict(execution=statuses.get(key))
                case_row['reps'].append(record)
                if not base.is_file():
                    continue
                raw = {ext: (base if not ext else base.with_suffix('.d24.' + ext)).read_bytes()
                       for ext in ('', 's8', 'rg32f', 'atomic')}
                record['sha256'] = {ext or 'd24': hashlib.sha256(data).hexdigest() for ext, data in raw.items()}
                depth = tuple(v & D24 for (v,) in struct.iter_unpack('<I', raw['']))
                stencil = tuple(raw['s8'])
                raw_color = tuple(struct.iter_unpack('<ff', raw['rg32f']))
                if not all(value in ((-99.0, -99.0), (11.0, 22.0)) for value in raw_color):
                    raise ValueError('Unexpected diagnostic RG32F output')
                color = tuple(value == (11.0, 22.0) for value in raw_color)
                channels = dict(depth=depth, stencil=stencil, color=color)
                record['against_clip'] = {k: summarize(v, reference[k], boundary) for k, v in channels.items()}
                record['against_ignore'] = {k: summarize(v, ignore_reference[k], boundary) for k, v in channels.items()}
                record['atomic_observed'] = struct.unpack('<II', raw['atomic'])
                if len(vertices) == 3:
                    record['atomic_ref'] = [sum(mask(clipped)), sum(reference['color'])]
                    record['atomic_predicted'] = [sum(mask(full if mode[0] in 'FL' else clipped)),
                                                  sum((ignore_reference if mode[0] == 'F' else reference)['color'])]
            a, b = case_row['reps']
            case_row['raw_reproducible'] = 'sha256' in a and 'sha256' in b and a['sha256'] == b['sha256']
    (run/'comparison.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    for mode, rows in results.items():
        print(mode, sum(row['raw_reproducible'] for row in rows), 'identical raw pairs')
        for row in (rows[2], rows[4], rows[5]):
            first = row['reps'][0]
            print(' ', row['case'], {k: (v['covered'], v['expected']) for k,v in first.get('against_clip',{}).items()},
                  first.get('atomic_observed'), first.get('atomic_ref'))
    # Whole-primitive CULL keeps a mixed-sign triangle for a single enabled plane.
    mixed = fixtures()[4]
    name, enabled, vertices = mixed
    assert enabled == 1 and min(v[4] for v in vertices) < 0 < max(v[4] for v in vertices)
    print('CPU mixed-sign CULL vs CLIP coverage:', sum(mask(oracle((name,0,vertices))[0])), sum(mask(oracle(mixed)[0])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    main(parser.parse_args().run)
