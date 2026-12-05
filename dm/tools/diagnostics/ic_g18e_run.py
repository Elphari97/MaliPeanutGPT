"""Run the new IC-G18E side-effect fixtures in independent Android processes."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess


def run(adb, build, driver, out):
    library_hash = hashlib.sha256(driver.read_bytes()).hexdigest()
    if library_hash != '80acd461bdf07f5fb99af5c7f516e272103340b6775c22dcd347a6d418c7ac0d':
        raise ValueError('Expected the preserved PanVK G925 ICD')
    tag = datetime.now().strftime('run-%Y%m%d-%H%M%S-%f')
    out = out / tag
    out.mkdir(parents=True)
    remote = '/data/local/tmp/malipeanut-icg18e/' + tag
    print(out, flush=True)

    def call(*args, check=True):
        if args != ('devices',):
            with (out/'adb-commands.log').open('a', encoding='utf-8') as log:
                log.write(subprocess.list2cmdline(['adb', *map(str, args)]) + '\n')
        return subprocess.run([str(adb), *map(str, args)], check=check, capture_output=True,
                              encoding='utf-8', errors='replace', timeout=50)

    online = [line for line in call('devices').stdout.splitlines() if line.rstrip().endswith('\tdevice')]
    if len(online) != 1 or call('shell', 'getprop', 'ro.product.model').stdout.strip() != '2506BPN68G':
        raise RuntimeError('Expected exactly one authorized Xiaomi 15T Pro')
    call('shell', 'mkdir', '-p', remote + '/inputs', remote + '/driver')

    inputs = [build/'inputs/cases.bin', *sorted((build/'inputs').glob('*.spv'))]
    files = [(build/'side_effects', remote+'/side_effects'), (driver, remote+'/driver/libvulkan_panfrost.so')]
    files.extend((path, f'{remote}/inputs/{path.name}') for path in inputs)
    with (out/'staged.sha256').open('w', encoding='utf-8') as manifest:
        for local, target in files:
            digest = hashlib.sha256(local.read_bytes()).hexdigest()
            call('push', local, target)
            if call('shell', 'sha256sum', target).stdout.split()[0] != digest:
                raise RuntimeError(f'Staged input hash mismatch: {local.name}')
            manifest.write(f'{digest}  {target}\n')
    call('shell', 'chmod', '700', remote+'/side_effects')

    results = {}
    for mode in ('D', 'E', 'L', 'F', 'Da', 'Ea', 'Fa'):
        for rep in (0, 1):
            key = f'{mode}/{rep}'
            local = out/key
            local.mkdir(parents=True)
            dest = f'{remote}/{key}'
            call('shell','mkdir','-p',dest)
            command = f'MESA_SHADER_CACHE_DISABLE=true {remote}/side_effects P {mode} {remote}/inputs {dest} {remote}/driver/ {remote}/driver/ {rep}'
            result = call('shell', command, check=False)
            (local/'driver.log').write_text(result.stdout + result.stderr, encoding='utf-8')
            pull = call('pull', dest+'/.', local, check=False)
            (local/'pull.log').write_text(pull.stdout + pull.stderr, encoding='utf-8')
            count = len(list(local.glob('*.d24')))
            results[key] = {'exit': result.returncode, 'pull_exit': pull.returncode, 'depth_files': count, 'command': command}
            (out/'execution.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
            print(key, 'exit', result.returncode, 'depth', count, flush=True)
            if result.returncode:
                print(result.stdout + result.stderr, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for param in ('adb', 'build', 'driver', 'out'):
        parser.add_argument(param, type=Path)
    args = parser.parse_args()
    run(args.adb, args.build, args.driver, args.out)
