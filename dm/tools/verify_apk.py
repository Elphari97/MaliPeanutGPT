#!/usr/bin/env python3
"""Verify an Android APK's identity, native libraries, packer assets, and full profile inventory."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RELEASE_TITLES = REPO / 'peanuts' / 'release-titles.txt'


def load_expected_titles(manifest: Path) -> list[str]:
    titles = []
    for line in manifest.read_text(encoding='utf-8').splitlines():
        s = line.strip()
        if s and not s.startswith('#'):
            titles.append(s)
    return titles


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest().upper()


def read_aapt2_badging(apk: Path, aapt2: str | None) -> dict[str, str]:
    if not aapt2:
        return {}
    try:
        out = subprocess.check_output([aapt2, 'dump', 'badging', str(apk)], text=True, stderr=subprocess.STDOUT)
    except Exception:
        return {}
    info = {}
    m = re.search(r"package:\s+name='([^']+)'\s+versionCode='([^']+)'\s+versionName='([^']+)'", out)
    if m:
        info['package'] = m.group(1)
        info['versionCode'] = m.group(2)
        info['versionName'] = m.group(3)
    return info


def verify_apk(apk: Path, manifest: Path = RELEASE_TITLES, pack_engine: str = 'native',
               allow_single_game: bool = False, aapt2: str | None = None) -> tuple[bool, dict]:
    errors: list[str] = []
    expected = load_expected_titles(manifest)
    if not expected:
        errors.append(f'Empty manifest: {manifest}')

    if not apk.is_file():
        return False, {'errors': [f'APK not found: {apk}']}

    digest = sha256_file(apk)
    size = apk.stat().st_size
    badging = read_aapt2_badging(apk, aapt2)

    with zipfile.ZipFile(apk) as z:
        infos = {i.filename: i for i in z.infolist()}
        names = set(infos.keys())

        # Native libraries check
        libs = sorted(n for n in names if n.startswith('lib/arm64-v8a/') and n.endswith('.so'))
        per_title_hosts = [n for n in libs if re.match(r'^lib/arm64-v8a/libnxhost_[0-9A-F]{16}\.so$', n)]
        has_generic_host = 'lib/arm64-v8a/libnxhost.so' in names and 'lib/arm64-v8a/libnxlaunch.so' in names

        if not allow_single_game:
            if not has_generic_host:
                errors.append('Missing generic host libraries (libnxhost.so / libnxlaunch.so)')
            if per_title_hosts:
                errors.append(f'Unexpected per-title host libraries in full build: {per_title_hosts[:3]}')

        if pack_engine == 'native':
            req_pack_libs = [
                'lib/arm64-v8a/libpython3.14.so',
                'lib/arm64-v8a/libnxpack.so',
                'lib/arm64-v8a/libzbicdec.so',
                'lib/arm64-v8a/libcra.so',
                'lib/arm64-v8a/libdmsh_xlate.so',
                'lib/arm64-v8a/libdmsh_spvn.so',
                'lib/arm64-v8a/libdmsh_rwspin.so',
                'lib/arm64-v8a/libunoodle.so',
                'lib/arm64-v8a/libSPIRV-Tools-shared.so',
            ]
            for pl in req_pack_libs:
                if pl not in names or infos[pl].file_size == 0:
                    errors.append(f'Missing or empty native packer library: {pl}')
            for pa in ['assets/pack/python.zip', 'assets/pack/tools.zip', 'assets/pack/version.txt']:
                if pa not in names or infos[pa].file_size == 0:
                    errors.append(f'Missing or empty packer asset: {pa}')

        # Profile assets check
        prof_bins = sorted(
            n[len('assets/profiles/'):-len('.profile.bin')]
            for n in names
            if n.startswith('assets/profiles/') and n.endswith('.profile.bin')
        )
        seed_bins = sorted(
            n[len('assets/profiles/'):-len('.seed')]
            for n in names
            if n.startswith('assets/profiles/') and n.endswith('.seed')
        )

        if not allow_single_game:
            missing_profs = sorted(set(expected) - set(prof_bins))
            extra_profs = sorted(set(prof_bins) - set(expected))
            missing_seeds = sorted(set(expected) - set(seed_bins))
            if missing_profs:
                errors.append(f'Missing {len(missing_profs)} .profile.bin assets: {missing_profs[:5]}')
            if extra_profs:
                errors.append(f'Unexpected {len(extra_profs)} .profile.bin assets not in manifest: {extra_profs[:5]}')
            if missing_seeds:
                errors.append(f'Missing {len(missing_seeds)} .seed assets: {missing_seeds[:5]}')
            for tid in expected:
                pb = f'assets/profiles/{tid}.profile.bin'
                if pb in infos and infos[pb].file_size == 0:
                    errors.append(f'Empty profile asset: {pb}')

    report = {
        'apk': str(apk),
        'size_bytes': size,
        'sha256': digest,
        'badging': badging,
        'expected_profile_count': len(expected),
        'packaged_profile_count': len(prof_bins),
        'packaged_seed_count': len(seed_bins),
        'has_generic_host': has_generic_host,
        'per_title_hosts': per_title_hosts,
        'libs': libs,
        'packaged_profiles': prof_bins,
        'errors': errors,
        'ok': len(errors) == 0,
    }
    return len(errors) == 0, report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('apk', type=Path)
    ap.add_argument('--manifest', type=Path, default=RELEASE_TITLES)
    ap.add_argument('--pack-engine', choices=['native', 'fake'], default='native')
    ap.add_argument('--allow-single-game', action='store_true')
    ap.add_argument('--aapt2', default=None)
    ap.add_argument('--json-out', type=Path, default=None)
    args = ap.parse_args()

    ok, report = verify_apk(
        args.apk,
        manifest=args.manifest,
        pack_engine=args.pack_engine,
        allow_single_game=args.allow_single_game,
        aapt2=args.aapt2,
    )
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    print(f"[verify_apk] APK: {report.get('apk')}")
    print(f"[verify_apk] Size: {report.get('size_bytes')} bytes | SHA-256: {report.get('sha256')}")
    if report.get('badging'):
        b = report['badging']
        print(f"[verify_apk] Identity: {b.get('package')} versionName={b.get('versionName')} versionCode={b.get('versionCode')}")
    print(f"[verify_apk] Generic host: {report.get('has_generic_host')} | Profiles: {report.get('packaged_profile_count')}/{report.get('expected_profile_count')} | Seeds: {report.get('packaged_seed_count')}")
    if report['errors']:
        for e in report['errors']:
            print(f"[verify_apk] FAIL: {e}", file=sys.stderr)
        return 1
    print("[verify_apk] PASS")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
