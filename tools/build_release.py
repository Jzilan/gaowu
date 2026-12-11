"""Build the current release channel from a complete exported Wan Zu character card."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def card_fields(data):
    keys = ('description', 'personality', 'scenario', 'first_mes', 'mes_example',
            'creator_notes', 'system_prompt', 'post_history_instructions', 'alternate_greetings')
    return {key: data[key] for key in keys if key in data}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('card', type=Path)
    p.add_argument('version')
    p.add_argument('--note', action='append', default=[])
    p.add_argument('--original', type=Path, help='首次建库时的原始角色卡')
    p.add_argument('--previous', type=Path, help='首次建库时上一张无版本号状态栏卡')
    args = p.parse_args()
    version = args.version
    if not re.fullmatch(r'(?:0|[1-9]\d{0,5})(?:\.(?:0|[1-9]\d{0,5})){2}', version):
        p.error('版本格式应为 1.0.0')
    root = Path(__file__).resolve().parents[1]
    data = read(args.card)['data']
    ext = data['extensions']
    if ext['gaowu_release']['version'] != version or data['character_version'] != version:
        p.error('角色卡中的版本与发布版本不一致')
    dest = root / 'release'
    dest.mkdir(exist_ok=True)
    legacy = root / 'baselines/legacy.json'
    if not legacy.exists():
        if not args.original or not args.previous:
            p.error('首次建库需提供 --original 和 --previous')
        orig, prev = (read(path)['data'] for path in (args.original, args.previous))
        legacy.parent.mkdir(exist_ok=True)
        legacy.write_bytes(encode({'book': orig['character_book'], 'fields': card_fields(orig),
                                   'previousBook': [row for row in prev['character_book']['entries']
                                                    if row not in orig['character_book']['entries']],
                                   'previousFields': card_fields(prev)}))
    files = []

    def emit(kind, name, value, count):
        raw = encode(value)
        (dest / name).write_bytes(raw)
        files.append({'kind': kind, 'path': 'release/' + name, 'sha256': sha(raw), 'count': count})

    helper = dict(ext['tavern_helper'])
    scripts = helper['scripts']
    regexes = ext['regex_scripts']
    book = data['character_book']
    rows = book['entries']
    for group, key in ((scripts, 'id'), (regexes, 'id'), (rows, 'id'), (rows, 'comment')):
        assert len(group) == len({row[key] for row in group})
    assert [s['id'] for s in scripts] == ext['gaowu_release']['scripts']
    assert [s['id'] for s in regexes] == ext['gaowu_release']['regexes']
    emit('card', 'card.json', card_fields(data), 1)
    emit('scripts', 'scripts.json', scripts, len(scripts))
    emit('regexes', 'regexes.json', regexes, len(regexes))
    for i in range(0, len(rows), 31):
        part = rows[i:i + 31]
        emit('world', f'world-{i // 31 + 1:02}.json', part, len(part))
    # Remove obsolete partitions if a future worldbook gets smaller.
    current_paths = {f['path'] for f in files}
    for path in dest.glob('world-*.json'):
        if 'release/' + path.name not in current_paths:
            path.unlink()
    manifest = {'format': 1, 'product': 'gaowu', 'version': version, 'notes': args.note,
                'book': {k: v for k, v in book.items() if k != 'entries'}, 'worldCount': len(rows),
                'files': files, 'legacy': {'path': 'baselines/legacy.json', 'sha256': sha(legacy.read_bytes())}}
    raw = encode(manifest)
    (dest / 'manifest.json').write_bytes(raw)
    (root / 'channels.json').write_bytes(encode({'format': 1, 'product': 'gaowu', 'stable': version,
                                                'sha256': sha(raw)}))
    print(f'{version}  {len(scripts)} 个脚本 / {len(regexes)} 条正则 / {len(rows)} 条世界书')


if __name__ == '__main__':
    main()
