"""The repository ships one self-contained agent skill that installers copy as is."""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

import pytest

from conftest import PACKAGE, ROOT, SCRIPTS, SKILL

LAUNCHER = SCRIPTS / 'flat-svg-pictures.py'
MAX_SKILL_LINES = 200
MIN_PYTHON = (3, 9)
NAME = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
# Markdown as the hexagonal-skill-creator's `check` reads it (its core/markdown.py, copied): code blocks and spans
# are not prose, and a link may have a "title", 'title' or (title).
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
CODE_SPAN = re.compile(r'(`+)(?:.+?)\1')
INLINE_LINK = re.compile(r'\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'|\([^)]*\)))?\s*\)')
REFERENCE = re.compile(r'^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)')
SCHEME = re.compile(r'^[a-z][a-z0-9+.-]*:', re.I)
REPOSITORY_DOCUMENTS = ('README.md', 'CONTRIBUTING.md', 'SECURITY.md', 'CHANGELOG.md', 'RELEASING.md',
                        'CODE_OF_CONDUCT.md')


def skill_text():
    return (SKILL / 'SKILL.md').read_text(encoding='utf-8')


def frontmatter():
    """The top-level `key: value` lines of the frontmatter, values unquoted (enough for these checks)."""
    text = skill_text()
    assert text.startswith('---\n') and '\n---\n' in text[3:], 'SKILL.md must start with a closed --- block'
    block = text[4:text.index('\n---\n', 3)]
    fields = dict(line.split(':', 1) for line in block.splitlines() if ':' in line and line[:1] not in ' \t#')
    return {key.strip(): value.strip().strip('"\'') for key, value in fields.items()}


def version():
    tree = ast.parse((SCRIPTS / PACKAGE / '__init__.py').read_text(encoding='utf-8'))
    return next(node.value.value for node in tree.body
                if isinstance(node, ast.Assign) and node.targets[0].id == '__version__')


def prose(text: str) -> str:
    """The text with fenced code blocks and inline code spans blanked out, line numbers kept."""
    kept, fence = [], None
    for line in text.split('\n'):
        opening = FENCE.match(line)
        if fence is not None:
            if opening and opening.group(1)[0] == fence[0] and len(opening.group(1)) >= len(fence):
                fence = None
            kept.append('')
        elif opening:
            fence = opening.group(1)
            kept.append('')
        else:
            kept.append(CODE_SPAN.sub(lambda match: ' ' * len(match.group(0)), line))
    return '\n'.join(kept)


def relative_links(path):
    """(target, raw link) for every relative Markdown link outside code in path: inline (with <...> or a title) and
    reference links; anchors dropped and %20 decoded."""
    body = prose(path.read_text(encoding='utf-8'))
    raws = INLINE_LINK.findall(body) + [match.group(1) for match in map(REFERENCE.match, body.split('\n')) if match]
    for raw in raws:
        target = raw[1:-1] if raw.startswith('<') else raw
        relative = unquote(target.split('#', 1)[0])
        if relative and not SCHEME.match(target):
            yield (path.parent / relative).resolve(), raw


def test_frontmatter_follows_the_agent_skills_format():
    fields = frontmatter()
    assert fields['name'] == SKILL.name and NAME.match(fields['name']) and len(fields['name']) <= 64
    assert 0 < len(fields['description']) <= 1024
    assert fields['license'] == 'MIT'
    assert len(skill_text().splitlines()) <= MAX_SKILL_LINES


def test_the_version_has_a_changelog_entry_and_matches_the_plugin():
    changelog = (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8')
    heading = r'^## \[?' + re.escape(version()) + r'\]?(?: [—-] \d{4}-\d{2}-\d{2})?\s*$'
    assert re.search(heading, changelog, re.M), 'CHANGELOG.md has no entry for ' + version()
    plugin = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    assert plugin.get('version', version()) == version()


def test_licenses_are_mit_and_identical():
    assert (ROOT / 'LICENSE').read_text(encoding='utf-8').startswith('MIT License')
    assert (SKILL / 'LICENSE').read_bytes() == (ROOT / 'LICENSE').read_bytes()


def test_plugin_manifests_point_at_the_skill():
    plugin = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    market = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    assert plugin['license'] == 'MIT' and plugin['name'] == SKILL.name
    assert [(ROOT / path).resolve() for path in plugin['skills']] == [SKILL.resolve()]
    assert market['owner']['name'] and [entry['source'] for entry in market['plugins']] == ['./']


def test_skill_links_resolve_inside_the_skill():
    for document in [SKILL / 'SKILL.md', SKILL / 'README.md'] + sorted((SKILL / 'references').glob('*.md')):
        for target, raw in relative_links(document):
            assert target.exists(), '{}: broken link {}'.format(document.name, raw)
            assert target == SKILL.resolve() or SKILL.resolve() in target.parents, (
                '{}: {} leaves the skill folder'.format(document.name, raw))


def test_repository_documents_links_resolve():
    for name in REPOSITORY_DOCUMENTS:
        for target, raw in relative_links(ROOT / name):
            assert target.exists(), '{}: broken link {}'.format(name, raw)


def test_codex_path_is_a_relative_symlink_to_the_skill():
    link = ROOT / '.agents' / 'skills' / SKILL.name
    if os.name == 'nt' and not link.is_symlink():
        pytest.skip('checkout without symlink support')
    assert link.is_symlink()
    assert os.readlink(str(link)).replace('\\', '/') == '../../.claude/skills/' + SKILL.name


def test_scripts_parse_on_the_oldest_supported_python():
    for path in [LAUNCHER] + sorted((SCRIPTS / PACKAGE).rglob('*.py')):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path), feature_version=MIN_PYTHON)


def test_an_installed_copy_runs_without_the_repository(tmp_path):
    """A copy of the skill folder alone (what `npx skills add` installs) runs and writes no bytecode into it."""
    copy = tmp_path / 'skills' / SKILL.name
    shutil.copytree(str(SKILL), str(copy), ignore=shutil.ignore_patterns('__pycache__'))
    env = {key: value for key, value in os.environ.items() if key != 'PYTHONDONTWRITEBYTECODE'}
    launcher = str(copy / 'scripts' / LAUNCHER.name)
    result = subprocess.run([sys.executable, launcher, '--version'], cwd=str(tmp_path), capture_output=True,
                            text=True, env=env, timeout=60)
    assert result.returncode == 0 and result.stdout.strip() == 'flat-svg-pictures ' + version(), result.stderr
    result = subprocess.run([sys.executable, launcher, 'doctor'], cwd=str(tmp_path), capture_output=True,
                            text=True, env=env, timeout=60)
    assert result.returncode in (0, 1) and 'python' in result.stdout, result.stderr
    assert not list(copy.rglob('__pycache__')), 'the launcher must not write bytecode into the skill'
