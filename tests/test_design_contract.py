"""Each theme Markdown holds the single-file CSS + metadata contract consistent with designs.md."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

import video_contract
from cli_helpers import parse_stdout

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_COMPOSITION = REPO_ROOT / 'scripts' / 'check-composition.py'
DESIGNS_ROOT = REPO_ROOT / 'modules' / 'designs'
# 全部注册主题都要过契约，不只是最初三个。
DESIGN_NAMES = video_contract.available_designs(REPO_ROOT)


def design_dir(name: str) -> Path:
    return DESIGNS_ROOT / name


def load_contract(name: str) -> dict:
    return video_contract.load_design_preset(REPO_ROOT, name)


def contract_tokens() -> set[str]:
    return set(video_contract.DESIGN_TOKEN_NAMES)


def font_source(fonts: dict) -> tuple:
    """主题字体来源的可比较签名：(css2_families 顺序, rename 键值对)。"""
    return (tuple(fonts['css2_families']), tuple(sorted(fonts['rename'].items())))


# 允许的字体来源只有这两套；新增来源要在这里登记，并跑
# bash scripts/fonts-download.sh --refresh --theme <主题> 把它的共享 CSS vendor 进来。
REGISTERED_FONT_SOURCES = {
    font_source({
        'css2_families': ['Noto+Sans+SC:wght@100..900', 'IBM+Plex+Mono:wght@400;500;600;700'],
        'rename': {'Noto Sans SC': 'NotoSansSC', 'IBM Plex Mono': 'IBMPlexMono'},
    }),
    font_source({
        'css2_families': [
            'Noto+Sans:wdth,wght@62.5..100,100..900',
            'Noto+Sans+SC:wght@100..900',
            'Noto+Sans+Mono:wdth,wght@62.5..100,100..900',
        ],
        'rename': {},
    }),
}


@pytest.mark.parametrize('name', DESIGN_NAMES)
def test_theme_markdown_contract_tokens_floors_fonts_and_links(name: str):
    doc_path = design_dir(name) / f'{name}.md'
    text = doc_path.read_text(encoding='utf-8')
    contract = load_contract(name)

    assert contract['design'] == name
    assert video_contract.REQUIRED_DESIGN_TOKEN_NAMES <= set(contract['tokens'])
    assert set(contract['tokens']) <= (video_contract.REQUIRED_DESIGN_TOKEN_NAMES | video_contract.OPTIONAL_DESIGN_TOKEN_NAMES)
    assert contract['fonts']['css_filename'] == f'{name}-fonts.css'
    assert font_source(contract['fonts']) in REGISTERED_FONT_SOURCES, (
        f'{name}: font source is not registered; add it to REGISTERED_FONT_SOURCES and vendor it with '
        f'bash scripts/fonts-download.sh --refresh --theme {name}'
    )

    floor_line = next(line for line in text.splitlines() if '字号下限' in line and '阅读文字不小于' in line)
    reading = int(re.search(r'阅读文字不小于\s*(\d+)px', floor_line).group(1))
    ui = int(re.search(r'界面小字不小于\s*(\d+)px', floor_line).group(1))
    assert contract['min_font_px'] == {'reading': reading, 'ui': ui}
    assert 'caption_font_px' not in contract
    assert contract['fonts']['css_filename'] in text
    assert '--motion-' not in text
    assert re.search(r'^##\s+\d+\.\s+动效\s*$', text, flags=re.MULTILINE) is None

    headings = {
        match.group(1)
        for match in re.finditer(r'^#{2,3}\s+(\d+(?:\.\d+)?)', text, flags=re.MULTILINE)
    }
    for ref in re.findall(r'见\s*(?:第\s*)?(\d+(?:\.\d+)?)\s*(?:节)?', text):
        assert ref in headings, f'{name}: broken section reference {ref}'

    links = re.findall(r'\[[^\]]+\]\(([^)]+)\)', text)
    assert any(link.split('#', 1)[0] == '../designs.md' for link in links), name
    for link in links:
        rel_target = link.split('#', 1)[0]
        if not rel_target:
            continue
        target = (doc_path.parent / rel_target).resolve()
        assert target.is_file(), f'{name}: broken link {link}'


@pytest.mark.parametrize('name', ['default', 'producthunt', 'editorial-paper', 'pastel-chapter'])
def test_light_chrome_text_contrast(name):
    tokens = load_contract(name)['tokens']
    def luminance(color):
        rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))
    bg = luminance(tokens['--c-chrome'])
    for key in ('--c-chrome-ink', '--c-chrome-muted'):
        fg = luminance(tokens[key])
        assert (max(bg, fg) + 0.05) / (min(bg, fg) + 0.05) >= 4.5


def test_all_optional_design_tokens_parse(tmp_path):
    source = (design_dir('default') / 'default.md').read_text()
    source = re.sub(r'--(?:cb|nb|el|action)-[\w-]+:[^;]+;', '', source)
    extensions = '\n'.join(f'{name}: none;' for name in sorted(
        video_contract.OPTIONAL_DESIGN_TOKEN_NAMES - video_contract.DESIGN_TOKEN_NAMES))
    doc = tmp_path / 'extended.md'
    doc.write_text(source.replace(':root {', ':root {\n' + extensions))
    tokens = video_contract.parse_design_markdown(doc)['tokens']
    assert video_contract.OPTIONAL_DESIGN_TOKEN_NAMES <= tokens.keys()


def test_shared_design_doc_excludes_motion_contract():
    text = (DESIGNS_ROOT / 'designs.md').read_text(encoding='utf-8')
    assert '--motion-' not in text
    assert re.search(r'^###\s+运动\s*$', text, flags=re.MULTILINE) is None


def test_parse_design_markdown_rejects_duplicated_tokens_or_broken_blocks(tmp_path: Path):
    assert list(DESIGNS_ROOT.glob('*/*.json')) == []
    source = (design_dir('default') / 'default.md').read_text(encoding='utf-8')
    doc = tmp_path / 'broken.md'

    doc.write_text(source.replace('"min_font_px"', '"tokens": {}, "min_font_px"'), encoding='utf-8')
    with pytest.raises(ValueError, match='exactly min_font_px and fonts'):
        video_contract.parse_design_markdown(doc)

    doc.write_text(source.replace('--c-canvas: #f3f1ec;', ''), encoding='utf-8')
    with pytest.raises(ValueError, match='--c-canvas'):
        video_contract.parse_design_markdown(doc)


@pytest.mark.parametrize('name', DESIGN_NAMES)
def test_optional_tokens_and_strict_unknown_names(tmp_path: Path, name: str):
    source = (design_dir(name) / f'{name}.md').read_text(encoding='utf-8')
    source = re.sub(r'--c-tile[0-4]:[^;]+;', '', source)
    doc = tmp_path / 'theme.md'
    doc.write_text(source, encoding='utf-8')
    parsed = video_contract.parse_design_markdown(doc)
    assert video_contract.REQUIRED_DESIGN_TOKEN_NAMES <= parsed['tokens'].keys()
    for unknown in ('--c-accent', '--cb-bgg'):
        doc.write_text(source.replace(':root {', f':root {{ {unknown}: red;'), encoding='utf-8')
        with pytest.raises(ValueError, match='unknown tokens'):
            video_contract.parse_design_markdown(doc)


def test_every_design_doc_yields_reading_and_ui_floors(tmp_path: Path):
    snapshots = tmp_path / 'snapshots.json'
    snapshots.write_text('[]', encoding='utf-8')
    for name in DESIGN_NAMES:
        proc = subprocess.run(
            [
                sys.executable,
                str(CHECK_COMPOSITION),
                str(tmp_path),
                '--layout', str(REPO_ROOT / 'modules' / 'layouts' / 'landscape.json'),
                '--design', str(design_dir(name) / f'{name}.md'),
                '--snapshots-from', str(snapshots),
            ],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, f'{name}: {proc.stderr}'
        report = parse_stdout(proc)
        assert (report['min_font_size'], report['min_ui_font_size']) == (26, 20), name
