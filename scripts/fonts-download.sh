#!/usr/bin/env bash
# Install the vendored WOFF2 fonts of a topic-to-video theme into a project.
#
# Usage:
#   bash fonts-download.sh [target_dir] --theme <theme_dir|theme_name|all> [--dry-run]
#   bash fonts-download.sh --refresh --theme <theme_name|all> [--dry-run]
#     target_dir defaults to ./fonts
#
# The theme is always named explicitly with --theme: a bare positional style is
# not accepted, so a project copy of a theme cannot be picked up by accident and
# the installed fonts always come from the current library.
#
# Fonts are committed under resources/fonts/: one CSS per distinct font source
# lives in resources/fonts/shared/<key>.css, where <key> is a hash of that
# source's css2_families + rename, and the WOFF2 files it references live once,
# named by the hash of their Google Fonts URL, in the shared pool
# resources/fonts/files/. Themes that declare the same families therefore share
# one CSS file instead of each vendoring a copy. Installing copies the source's
# CSS under the theme's own fonts.css_filename plus the pool files it references
# into target_dir, and never touches the network. --refresh is the maintenance
# path: it re-downloads the families in modules/designs/<theme>/<theme>.md from
# Google Fonts, replaces that source's CSS, adds only the pool files that are
# missing, and prunes pool files no source references any more, so the result
# can be committed.
#
# Output: one JSON document on stdout, logs on stderr; exit 0 = success,
# 1 = runtime error, 2 = invalid arguments.
# Overrides (maintenance and tests): FONTS_RESOURCES_DIR (default
# <repo>/resources/fonts), FONTS_CSS2_URL (default
# https://fonts.googleapis.com/css2).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 - "$SCRIPT_DIR" "$@" <<'PY'
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(sys.argv[1]).parent
sys.path.insert(0, str(REPO / 'scripts'))
import video_contract

DESIGNS = REPO / 'modules' / 'designs'
RESOURCES = Path(os.environ.get('FONTS_RESOURCES_DIR') or REPO / 'resources' / 'fonts')
POOL = RESOURCES / 'files'
SHARED = RESOURCES / 'shared'
CSS2_URL = os.environ.get('FONTS_CSS2_URL') or 'https://fonts.googleapis.com/css2'
# A modern browser UA makes Google Fonts serve real WOFF2 (unicode-range
# subsets, variable axes kept); a bare UA gets static TrueType per instance.
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
        '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
    )
}


class BadArguments(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise BadArguments(message)


def log(message: str) -> None:
    print(f'[fonts] {message}', file=sys.stderr)


def print_json(payload: dict) -> None:
    print(json.dumps(payload, ensure_ascii=False))


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = Parser(prog='fonts-download.sh', add_help=False)
    parser.add_argument('positionals', nargs='*')
    parser.add_argument('--theme')
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_intermixed_args(argv)
    limit = 0 if args.refresh else 1
    if len(args.positionals) > limit:
        raise BadArguments(
            'usage: fonts-download.sh [target_dir] --theme <theme_dir|theme_name|all> [--dry-run] | '
            '--refresh --theme <theme_name|all> [--dry-run]'
        )
    if not args.theme:
        raise BadArguments('--theme is required: pass a design directory, a theme name, or all')
    args.spec = args.theme
    args.target = None if args.refresh else Path(args.positionals[0] if args.positionals else 'fonts')
    return args


def contract_path(theme: Path) -> Path:
    return theme / f'{theme.name}.md'


def known_themes() -> list[str]:
    return video_contract.available_designs(REPO)


def resolve_manifests(spec: str) -> list[Path]:
    if spec == 'all':
        return [contract_path(DESIGNS / theme) for theme in known_themes()]
    # A bare theme name always means modules/designs/<name>, whatever the
    # working directory contains; only path-like specs are resolved as paths.
    if '/' not in spec and contract_path(DESIGNS / spec).is_file():
        return [contract_path(DESIGNS / spec)]
    for base in (Path.cwd(), REPO):
        path = base / spec
        if path.is_file() and path.suffix == '.md' and path.stem == path.parent.name:
            return [path]
        if path.is_dir() and contract_path(path).is_file():
            return [contract_path(path)]
    raise BadArguments(f"unknown theme '{spec}'. Expected one of: {' '.join(known_themes())} all")


def load_manifest(path: Path) -> dict:
    return video_contract.parse_design_markdown(path)['fonts']


def css_refs(css: str) -> list[str]:
    """The bare WOFF2 file names a theme CSS references, in order, once each."""
    refs = [ref.strip('\'" ') for ref in re.findall(r'url\(([^)]+)\)', css)]
    for ref in refs:
        if Path(ref).name != ref:
            raise ValueError(f'font reference {ref!r} must be a bare file name in the shared pool')
    return list(dict.fromkeys(refs))


def font_source_key(manifest: dict) -> str:
    """File name of the vendored CSS for a font source (css2_families + rename).

    Themes declaring the same families and renames resolve to one file, so a
    shared font source is vendored once instead of once per theme.
    """
    return video_contract.font_source_key(manifest)


def shared_css(manifest: dict) -> Path:
    return SHARED / font_source_key(manifest)


def theme_files(theme: str, manifest: dict) -> tuple[Path, list[Path]]:
    """The vendored CSS of the theme's font source plus the pool files it references."""
    css = shared_css(manifest)
    if not css.is_file():
        raise FileNotFoundError(
            f'no vendored fonts for theme {theme} in {css}; '
            f'run: bash scripts/fonts-download.sh --refresh --theme {theme}'
        )
    refs = css_refs(css.read_text(encoding='utf-8'))
    missing = [ref for ref in refs if not (POOL / ref).is_file()]
    if missing:
        raise FileNotFoundError(
            f'theme {theme} references fonts missing from the shared pool {POOL}: {", ".join(missing)}; '
            f'run: bash scripts/fonts-download.sh --refresh --theme {theme}'
        )
    return css, sorted(POOL / ref for ref in refs)


def install(manifest_path: Path, target: Path, dry_run: bool) -> list[str]:
    theme = manifest_path.parent.name
    manifest = load_manifest(manifest_path)
    css, fonts = theme_files(theme, manifest)
    # The shared CSS is installed under the theme's own css_filename, so a
    # project still links assets/fonts/<theme>-fonts.css.
    files = [(css, manifest['css_filename']), *((font, font.name) for font in fonts)]
    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
        for source, name in files:
            shutil.copyfile(source, target / name)
    log(f"{'would install' if dry_run else 'installed'} {len(files)} files for {theme} into {target}")
    return [str((target / name).resolve()) for _source, name in files]


def prune_pool() -> None:
    """Delete pool files that no font source CSS references (a refresh can orphan them)."""
    if not POOL.is_dir():
        return
    referenced = {
        ref
        for css in sorted(SHARED.glob('*.css')) if SHARED.is_dir()
        for ref in css_refs(css.read_text(encoding='utf-8'))
    }
    for file in sorted(POOL.iterdir()):
        if file.name not in referenced:
            log(f'pruning unreferenced {file.name}')
            file.unlink()


def fetch(url: str, attempts: int = 3) -> bytes:
    request = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            # 4xx will not get better on retry; only server errors are retried.
            if exc.code < 500 or attempt == attempts:
                raise
            log(f'retry {attempt}/{attempts - 1} after {exc}')
            time.sleep(2 * attempt)
        except OSError as exc:
            if attempt == attempts:
                raise
            log(f'retry {attempt}/{attempts - 1} after {exc}')
            time.sleep(2 * attempt)
    raise AssertionError('unreachable')


def refresh(manifest_path: Path, dry_run: bool) -> list[str]:
    theme = manifest_path.parent.name
    manifest = load_manifest(manifest_path)
    css_url = CSS2_URL + '?family=' + '&family='.join(manifest['css2_families']) + '&display=swap'
    out = shared_css(manifest)
    if dry_run:
        log(f'dry-run {theme} css: {css_url}')
        log(f'dry-run {theme} output: {out}')
        return []
    css = fetch(css_url).decode('utf-8')
    urls = list(dict.fromkeys(re.findall(r'url\((https?://[^)]+)\)', css)))
    if not urls:
        raise ValueError(f'no font URLs found in the CSS for {theme}')
    # Download into a hidden staging dir and swap it in only when complete, so
    # a failed refresh leaves the committed fonts untouched and no debris.
    # staging/fonts holds the pool files this source adds, staging/css the new
    # CSS under its shared key.
    staging = RESOURCES / f'.{theme}.partial'
    shutil.rmtree(staging, ignore_errors=True)
    (staging / 'fonts').mkdir(parents=True)
    (staging / 'css').mkdir()
    try:
        for url in urls:
            filename = hashlib.sha256(url.encode('utf-8')).hexdigest()[:12] + '.woff2'
            if (POOL / filename).is_file():
                log(f'reusing {filename}')
            else:
                log(f'downloading {filename}')
                (staging / 'fonts' / filename).write_bytes(fetch(url))
            css = css.replace(url, filename)
        for old, new in manifest['rename'].items():
            css = css.replace(f"'{old}'", f"'{new}'")
        (staging / 'css' / out.name).write_text(css, encoding='utf-8')
        POOL.mkdir(parents=True, exist_ok=True)
        for file in (staging / 'fonts').iterdir():
            file.replace(POOL / file.name)
        SHARED.mkdir(parents=True, exist_ok=True)
        # os.replace keeps the committed CSS readable until the new one is complete.
        (staging / 'css' / out.name).replace(out)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    prune_pool()
    css_file, fonts = theme_files(theme, manifest)
    log(f'refreshed {theme}: {len(urls)} font files in {POOL}, css in {out}')
    return [str(file.resolve()) for file in [css_file, *fonts]]


def main(argv: list[str]) -> int:
    try:
        args = parse_args(argv)
        if args.refresh and args.spec != 'all' and (
            '/' in args.spec or not contract_path(DESIGNS / args.spec).is_file()
        ):
            # Refresh rewrites committed fonts, so it only takes theme names
            # under modules/designs, never paths to other manifests.
            raise BadArguments(
                f"--refresh takes a theme name under modules/designs: {' '.join(known_themes())} all"
            )
        manifests = resolve_manifests(args.spec)
        files: list[str] = []
        for manifest in manifests:
            if args.refresh:
                files += refresh(manifest, args.dry_run)
            else:
                files += install(manifest, args.target, args.dry_run)
        output_dir = RESOURCES if args.refresh else args.target
        print_json({
            'success': True,
            'mode': 'refresh' if args.refresh else 'install',
            'output_dir': str(output_dir.resolve()),
            'files': files,
        })
        return 0
    except BadArguments as exc:
        log(f'bad arguments: {exc}')
        print_json({'success': False, 'error': str(exc)})
        return 2
    except Exception as exc:  # noqa: BLE001 - every runtime failure becomes one JSON error
        log(f'error: {exc}')
        print_json({'success': False, 'error': str(exc)})
        return 1


sys.exit(main(sys.argv[2:]))
PY
