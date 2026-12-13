"""UnityKBの規約索引を解決し、Codexの共通Hookへ原文を供給する。"""

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import sys

from rule_context import build_context, git


ROOT = Path(__file__).resolve().parents[2]
INDEX = 'meta/tools/rule-context-index.json'
HOOK_NAME = 'Rule Context (global)'


def unity_workspace(cwd):
    return any((p / 'Assets').is_dir()
               and (p / 'Packages/manifest.json').is_file()
               and (p / 'ProjectSettings/ProjectVersion.txt').is_file()
               for p in (cwd, *cwd.parents))


def require_revision(repo, revision):
    if not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', revision):
        raise ValueError('revision must be a full lowercase commit SHA')
    if git(repo, 'rev-parse', '--verify', revision + '^{commit}').decode('ascii').strip() != revision:
        raise ValueError('revision must identify a commit')
    return revision


def main_revision(repo):
    ref = 'refs/heads/main'
    result = git(repo, 'ls-remote', '--exit-code', 'origin', ref).decode('ascii').split()
    if len(result) != 2 or result[1] != ref or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', result[0]):
        raise ValueError('could not resolve origin/main')
    revision = result[0]
    try:
        git(repo, 'cat-file', '-e', revision + '^{commit}')
    except subprocess.CalledProcessError:
        git(repo, 'fetch', '--no-tags', '--no-recurse-submodules', '--no-write-fetch-head', 'origin', revision)
    return require_revision(repo, revision)


def resolve_links(repo, revision, index_path, labels):
    body = git(repo, 'cat-file', 'blob', f'{revision}:{index_path}').decode('utf-8')
    links = re.findall(r'\[([^\]\n]+)\]\(([^)\s]+\.md)\)', body)
    result = []
    for label in labels:
        targets = {target for name, target in links if name == label}
        if len(targets) != 1:
            raise ValueError(f'index link missing or ambiguous: {label}')
        result.append(str(PurePosixPath(index_path).parent / targets.pop()))
    return result


def load_session(repo, cwd, experiment_revision=None):
    if not unity_workspace(cwd):
        return None
    if experiment_revision:
        revision = require_revision(repo, experiment_revision)
        index = json.loads((repo / INDEX).read_text(encoding='utf-8'))
        paths = [index['index']]
    else:
        revision = main_revision(repo)
        index = json.loads(git(repo, 'cat-file', 'blob', f'{revision}:{INDEX}'))
        paths = [index['entry_point'], index['index']]
    paths.extend(resolve_links(repo, revision, index['index'], index['session_links']))
    return build_context(repo, revision, list(dict.fromkeys(paths)))


def hook_group(repo, experiment_revision):
    script = str(repo / 'meta/tools/rule_context_index.py')
    if os.name == 'nt':
        if any(c in script for c in '%$`!"\r\n'):
            raise ValueError('unsupported shell metacharacter in UnityKB path')
        command = f'python "{script}" --hook'
    else:
        command = shlex.join([sys.executable, script, '--hook'])
    if experiment_revision:
        command += f' --experiment-revision {experiment_revision}'
    return {'matcher': 'startup', 'hooks': [{
        'type': 'command', 'command': command, 'statusMessage': HOOK_NAME,
        'additionalContextLimit': 0, 'onFailure': 'block', 'timeout': 120,
    }]}


def install(repo, home, experiment_revision=None):
    if experiment_revision:
        require_revision(repo, experiment_revision)
    hooks_path = home / 'hooks.json'
    original = json.loads(hooks_path.read_text(encoding='utf-8-sig')) if hooks_path.exists() else {}
    config = json.loads(json.dumps(original))
    groups = config.setdefault('hooks', {}).setdefault('SessionStart', [])
    managed = [i for i, group in enumerate(groups) if any(
        hook.get('statusMessage') == HOOK_NAME for hook in group['hooks'])]
    if len(managed) > 1 or (managed and len(groups[managed[0]]['hooks']) != 1):
        raise ValueError('existing Rule Context hook is ambiguous; inspect hooks.json')
    new_group = hook_group(repo, experiment_revision)
    if managed:
        groups[managed[0]] = new_group
    else:
        groups.append(new_group)
    if config == original:
        return
    home.mkdir(parents=True, exist_ok=True)
    if hooks_path.exists():
        backup = home / 'hooks.json.rule-context.bak'
        if not backup.exists():
            shutil.copyfile(hooks_path, backup)
    hooks_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install', action='store_true')
    parser.add_argument('--hook', action='store_true')
    parser.add_argument('--codex-home', type=Path, default=Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex'))
    parser.add_argument('--experiment-revision')
    args = parser.parse_args()
    try:
        if args.install:
            install(ROOT, args.codex_home.resolve(), args.experiment_revision)
            print(f'Installed UnityKB hook in {args.codex_home.resolve()}; review and trust it in Codex.')
            return 0
        cwd = Path(json.loads(sys.stdin.buffer.read().decode('utf-8'))['cwd']).resolve() if args.hook else Path.cwd()
        context = load_session(ROOT, cwd, args.experiment_revision)
        if args.hook:
            context = json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                                          **({'additionalContext': context} if context else {})}}, ensure_ascii=False)
        if context:
            sys.stdout.buffer.write(context.encode('utf-8'))
        return 0
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f'Rule Context: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
