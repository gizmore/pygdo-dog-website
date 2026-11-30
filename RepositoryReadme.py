import re
from functools import lru_cache
from pathlib import Path

from gdo.base.Application import Application


def readme_intro(core, module):
    if core not in ('phpgdo', 'pygdo') or not re.fullmatch(r'[A-Za-z0-9_-]+', module):
        return ''
    root = Path(Application.file_path()).resolve()
    modules = root / 'gdo' if core == 'pygdo' else root.parent / 'phpgdo' / 'GDO'
    try:
        path = (modules / module / 'README.md').resolve(strict=True)
        if path.parent != modules / module or not path.is_file():
            return ''
        return first_paragraph(path, path.stat().st_mtime_ns)
    except (OSError, RuntimeError):
        return ''


@lru_cache(maxsize=512)
def first_paragraph(path, _mtime):
    with path.open(encoding='utf-8', errors='replace') as readme:
        text = readme.read(24_576)
    text = re.sub(r'\A(?:\ufeff)?---\s*\n.*?\n---[^\S\n]*\n', '', text, flags=re.S)
    text = re.sub(r'<!--.*?(?:-->|\Z)', '', text, flags=re.S)
    lines = []
    fence = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(('```', '~~~')):
            if lines:
                break
            if fence is None:
                fence = line[:3]
            elif line.startswith(fence):
                fence = None
            continue
        if fence:
            continue
        if lines and re.fullmatch(r'(?:-+|=+)', line):
            lines.clear()  # Setext heading.
            continue
        if not line or line.startswith(('#', '<', '!', '[!', '>', '- ', '* ', '+ ', '|', '---')):
            if lines:
                break
            continue
        lines.append(line)
    paragraph = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', ' '.join(lines))
    paragraph = re.sub(r'(?<!\w)(\*\*|__|\*|`)(.+?)\1', r'\2', paragraph).strip()
    return paragraph[:500].rstrip() + '…' if len(paragraph) > 500 else paragraph
