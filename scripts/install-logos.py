#!/usr/bin/env python3
"""从离线品牌徽标池 resources/logos/ 查询或按需安装 SVG Logo 到工程目录。

完全离线工作（对标 scripts/fonts-download.sh），供 Phase 8 composition agent 在
画面中展示第三方科技/AI/开发品牌标识时使用。

用法：
  # 查询内置品牌（支持关键字过滤）：
  python3 scripts/install-logos.py --list [--search ai]

  # 按需安装指定品牌 SVG 到工程目录（默认 light 模式）：
  python3 scripts/install-logos.py composition/assets/logos \
      --names github,claude,openai [--mode light|dark|both] [--dry-run]

输出约定：
  stdout : 单个 JSON 对象
    list    : {"success": true, "count": N, "logos": [...]}
    install : {"success": true, "target_dir": ..., "mode": ..., "dry_run": bool,
               "installed": [...], "manifest_path": ...}
    error   : {"success": false, "error": "..."}
  stderr : 带 `[install-logos]` 前缀的人类可读进度
  退出码 : 0 = 成功，1 = 运行时错误（未知品牌/资产缺失等），2 = 参数非法

环境变量覆盖（维护与测试用）：
  LOGOS_RESOURCES_DIR : 覆盖默认 <skill_root>/resources/logos 目录
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import shutil
from pathlib import Path
from typing import Any

import cli

TOOL_NAME = 'install-logos'
DEFAULT_RESOURCES_DIR = Path(__file__).resolve().parent.parent / 'resources' / 'logos'
MODES = ('light', 'dark', 'both')

log = cli.make_logger(TOOL_NAME)


def resources_dir() -> Path:
    override = os.environ.get('LOGOS_RESOURCES_DIR')
    return Path(override).expanduser().resolve() if override else DEFAULT_RESOURCES_DIR


def load_catalog(root: Path) -> dict[str, dict[str, Any]]:
    manifest_path = root / 'logos.json'
    if not manifest_path.is_file():
        raise FileNotFoundError(f'logo catalog not found: {manifest_path}')
    data = json.loads(manifest_path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('version') != 1 or not isinstance(data.get('logos'), dict):
        raise ValueError(f'invalid logo catalog format: {manifest_path}')
    return data['logos']


def parse_args() -> argparse.Namespace:
    parser = cli.JsonArgumentParser(
        TOOL_NAME,
        description='List or install verified offline brand SVG logos into a composition.',
    )
    parser.add_argument(
        'target_dir',
        nargs='?',
        default=None,
        help='Destination directory for installed SVGs (e.g. composition/assets/logos).',
    )
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument(
        '--list',
        action='store_true',
        help='List available brand logo IDs without copying files.',
    )
    mode_group.add_argument(
        '--names',
        action='append',
        help='Brand IDs or aliases to install (comma-separated or repeated).',
    )
    parser.add_argument(
        '--search',
        default=None,
        help='Optional substring filter for --list (matches id, name, or aliases).',
    )
    parser.add_argument(
        '--mode',
        choices=MODES,
        default='light',
        help='Variant to install: light (default), dark (falls back to light if no dark file), or both.',
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Validate and report files to install without writing to disk.',
    )
    args = parser.parse_args()
    if args.list:
        if args.target_dir is not None:
            parser.error('target_dir cannot be passed together with --list')
        if args.dry_run:
            parser.error('--dry-run cannot be used with --list')
    else:
        if args.search is not None:
            parser.error('--search can only be used with --list')
        if not args.target_dir:
            parser.error('target_dir is required when using --names')
    return args


def _normalize_key(raw: str) -> str:
    return raw.strip().lower().replace('_', '-').replace(' ', '-')


def build_alias_map(catalog: dict[str, dict[str, Any]]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for logo_id, entry in catalog.items():
        mapping[logo_id.lower()] = logo_id
        mapping[_normalize_key(entry.get('name', ''))] = logo_id
        for alias in entry.get('aliases') or []:
            if isinstance(alias, str) and alias.strip():
                mapping[alias.strip().lower()] = logo_id
                mapping[_normalize_key(alias)] = logo_id
    return mapping


def parse_requested_names(raw_values: list[str]) -> list[str]:
    names: list[str] = []
    for raw in raw_values:
        for item in raw.split(','):
            cleaned = item.strip()
            if cleaned:
                names.append(cleaned)
    return names


def resolve_names(
    requested: list[str],
    catalog: dict[str, dict[str, Any]],
) -> list[str]:
    if not requested:
        raise ValueError('--names must specify at least one brand ID')
    alias_map = build_alias_map(catalog)
    all_keys = sorted(set(catalog) | set(alias_map))
    resolved: list[str] = []
    seen: set[str] = set()
    unknown: list[str] = []

    for item in requested:
        norm = _normalize_key(item)
        logo_id = alias_map.get(item.strip().lower()) or alias_map.get(norm)
        if logo_id is None:
            suggestions = difflib.get_close_matches(norm, all_keys, n=3, cutoff=0.5)
            hint = f' (did you mean: {", ".join(suggestions)})' if suggestions else ''
            unknown.append(f'{item!r}{hint}')
            continue
        if logo_id not in seen:
            seen.add(logo_id)
            resolved.append(logo_id)

    if unknown:
        raise ValueError(f'unknown brand logo(s): {"; ".join(unknown)}')
    return resolved


def list_logos(catalog: dict[str, dict[str, Any]], search: str | None) -> dict[str, Any]:
    needle = search.strip().lower() if search else None
    items: list[dict[str, Any]] = []
    for logo_id, entry in sorted(catalog.items()):
        aliases = list(entry.get('aliases') or [])
        if needle:
            haystack = ' '.join([logo_id, str(entry.get('name', '')), *aliases]).lower()
            if needle not in haystack:
                continue
        items.append(
            {
                'id': logo_id,
                'name': entry['name'],
                'light': entry['light'],
                'dark': entry.get('dark'),
                'has_dark': bool(entry.get('dark')),
                'aliases': aliases,
                'hex': entry.get('hex'),
                'license': entry.get('license'),
            }
        )
    return {'success': True, 'count': len(items), 'logos': items}


def _select_files(entry: dict[str, Any], mode: str) -> tuple[list[tuple[str, str]], bool]:
    """返回 [(variant, filename), ...] 以及 dark 模式是否触发了 light 回退。"""
    light_file = entry['light']
    dark_file = entry.get('dark')
    if mode == 'light':
        return [('light', light_file)], False
    if mode == 'dark':
        if dark_file:
            return [('dark', dark_file)], False
        return [('light', light_file)], True
    selected = [('light', light_file)]
    if dark_file:
        selected.append(('dark', dark_file))
    return selected, False


def install_logos(
    root: Path,
    catalog: dict[str, dict[str, Any]],
    target_dir: Path,
    logo_ids: list[str],
    *,
    mode: str,
    dry_run: bool,
) -> dict[str, Any]:
    plan: list[dict[str, Any]] = []
    for logo_id in logo_ids:
        entry = catalog[logo_id]
        selected, fallback = _select_files(entry, mode)
        copied_files: list[str] = []
        for _, filename in selected:
            src_path = root / filename
            if not src_path.is_file():
                raise FileNotFoundError(f'logo SVG missing from resource pool: {src_path}')
            copied_files.append(filename)
        plan.append(
            {
                'id': logo_id,
                'name': entry['name'],
                'files': copied_files,
                'primary': copied_files[0],
                'fallback_to_light': fallback,
                'owner': entry.get('owner', ''),
                'license': entry.get('license', ''),
                'source': entry.get('source', ''),
            }
        )

    manifest_path = target_dir / 'logos-manifest.json'
    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=True)
        existing_entries: dict[str, dict[str, Any]] = {}
        if manifest_path.is_file():
            try:
                old = json.loads(manifest_path.read_text(encoding='utf-8'))
                if isinstance(old, dict) and isinstance(old.get('installed'), dict):
                    existing_entries = dict(old['installed'])
            except (UnicodeDecodeError, json.JSONDecodeError):
                existing_entries = {}
        for item in plan:
            for filename in item['files']:
                shutil.copyfile(root / filename, target_dir / filename)
            prev = existing_entries.get(item['id'])
            merged_files = sorted(set((prev.get('files') if isinstance(prev, dict) else []) or []) | set(item['files']))
            existing_entries[item['id']] = {
                'name': item['name'],
                'files': merged_files,
                'owner': item['owner'],
                'license': item['license'],
                'source': item['source'],
            }
        manifest_path.write_text(
            json.dumps({'version': 1, 'installed': dict(sorted(existing_entries.items()))}, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
        )
        log(f'installed {len(plan)} brand logo(s) into {target_dir}')
    else:
        log(f'dry-run: would install {len(plan)} brand logo(s) into {target_dir}')

    return {
        'success': True,
        'target_dir': str(target_dir),
        'mode': mode,
        'dry_run': dry_run,
        'installed': plan,
        'manifest_path': str(manifest_path),
    }


def main() -> int:
    args = parse_args()
    root = resources_dir()
    catalog = load_catalog(root)

    if args.list:
        cli.print_json(list_logos(catalog, args.search))
        return 0

    requested = parse_requested_names(args.names)
    logo_ids = resolve_names(requested, catalog)
    target_dir = Path(args.target_dir).expanduser().resolve()
    result = install_logos(
        root,
        catalog,
        target_dir,
        logo_ids,
        mode=args.mode,
        dry_run=args.dry_run,
    )
    cli.print_json(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(cli.run(main, TOOL_NAME))
