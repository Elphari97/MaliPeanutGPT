"""Summarize complete Eden Nightly logs without modifying the originals."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


UNMAPPED = re.compile(r'Unmapped Device ReadBlock @ (0x[\da-f]+) \(start address = (0x[\da-f]+), size = (\d+)\)', re.I)
PATTERNS = {
    'environment': r'eden Version:|Device Model:|Vulkan Driver:|Vulkan API Version:|Report: (?:Driver|Device|Vulkan)|Dimensity|2506BPN',
    'identity': r'917504|0100AD80208A(?:8000|8800)|Demon Slayer|Build ID|Program ID|Title ID|LoadApplication|Game title|Update.*applied',
    'clip_caps': r'shaderClipDistance|shaderCullDistance|maxClipDistances|maxViewports|Unsuitable driver',
    'ignored_clip': r'ignoring.*clip.?distance|clip.?distance.*ignor',
    'shader_failure': r'(?:shader|spir.v|pipeline).*(?:failed|error|invalid|unsupported)|<(?:Error|Critical)>.*(?:shader_recompiler|Shaders)',
    'mapping': r'\b(?:unmapped|mapbuffer|mapping|failed to map|mmap.ing file)\b',
    'residency_or_allocation': r'allocat|residen|memory budget|memory usage|heap usage',
    'device_loss_oom_fatal': r'VK_ERROR_DEVICE_LOST|device (?:was )?lost|VK_ERROR_OUT_OF_(?:HOST|DEVICE)_MEMORY|out of memory|SIG(?:SEGV|ABRT)|fatal signal|<Critical>|\boom\b',
    'execution_end': r'shutdown|shutting down|stopemulation|emulation (?:ended|stopped)|process (?:exited|died)|crash',
}


def summarize(path):
    raw = path.read_bytes()
    text = raw.decode('utf-8-sig', errors='replace')
    lines = text.splitlines()
    patterns = {name: re.compile(pattern, re.I) for name, pattern in PATTERNS.items()}
    counts = Counter({key: 0 for key in patterns})
    samples = {name: [] for name in patterns}
    last = {}
    unmapped = Counter()
    blocks = Counter()
    seconds = Counter()
    spans = []
    first_unmapped = last_unmapped = None
    for n, line in enumerate(lines, 1):
        match = UNMAPPED.search(line)
        if match:
            address, start, size = int(match[1], 16), int(match[2], 16), int(match[3])
            unmapped[address] += 1
            blocks[start, size] += 1
            timestamp = re.match(r'\[\s*(\d+)\.\d+\]', line)
            if timestamp:
                seconds[int(timestamp[1])] += 1
            if first_unmapped is None:
                first_unmapped = [n, line]
            last_unmapped = [n, line]
            continue
        for name, pattern in patterns.items():
            if pattern.search(line):
                counts[name] += 1
                if len(samples[name]) < 18:
                    samples[name].append([n, line])
                last[name] = [n, line]
    for address in sorted(unmapped):
        if spans and address == spans[-1][1] + 4096:
            spans[-1][1] = address
        else:
            spans.append([address, address])
    return dict(name=path.name, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), lines=len(lines),
                decode_replacements=text.count('\ufffd'), counts=dict(counts), first_samples=samples, last=last,
                first_unmapped=first_unmapped, last_unmapped=last_unmapped,
                unmapped_count=sum(unmapped.values()), unmapped_unique_addresses=len(unmapped),
                unmapped_address_spans=[[hex(x), hex(y)] for x, y in spans],
                common_unmapped_addresses=[[hex(x), n] for x, n in unmapped.most_common(20)],
                common_read_blocks=[[hex(x), size, n] for (x, size), n in blocks.most_common(20)],
                unmapped_first_second=min(seconds, default=None), unmapped_last_second=max(seconds, default=None),
                peak_unmapped_per_second=seconds.most_common(5),
                final_lines=list(enumerate(lines[-8:], max(1, len(lines) - 7))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('logs', nargs=2, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.write_text(json.dumps([summarize(path) for path in args.logs], indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
