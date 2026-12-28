"""UnityKBの固定Revisionから規約原文を取得し、SessionStartへ供給する。"""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
from time import monotonic
from urllib.parse import quote


REPOSITORY = 'DarumaPPAP/UnityKB'
INDEX = 'plugins/unitykb/rule-context-index.json'
ROOT = Path(__file__).resolve().parents[1]


def unity_workspace(cwd):
    return any((p / 'Assets').is_dir()
               and (p / 'Packages/manifest.json').is_file()
               and (p / 'ProjectSettings/ProjectVersion.txt').is_file()
               for p in (cwd, *cwd.parents))


def roaming_app_data():
    """WindowsのRoaming AppDataを既知フォルダから取得する。"""
    import ctypes

    class Guid(ctypes.Structure):
        _fields_ = [('data1', ctypes.c_ulong), ('data2', ctypes.c_ushort),
                    ('data3', ctypes.c_ushort), ('data4', ctypes.c_ubyte * 8)]

    # FOLDERID_RoamingAppData
    folder = Guid(0x3EB685DB, 0x65F9, 0x4CF6,
                  (ctypes.c_ubyte * 8)(0xA0, 0x3A, 0xE3, 0xEF, 0x65, 0x72, 0x9F, 0x3D))
    pointer = ctypes.c_wchar_p()
    shell32 = ctypes.windll.shell32
    if shell32.SHGetKnownFolderPath(ctypes.byref(folder), 0, None, ctypes.byref(pointer)) != 0:
        return None
    try:
        return pointer.value
    finally:
        ctypes.windll.ole32.CoTaskMemFree(pointer)


def github_env():
    env = {**os.environ, 'GH_PROMPT_DISABLED': '1'}
    # Museのhook環境ではAPPDATA等が渡らないため、ghの既定設定先を再構成する。
    if (sys.platform == 'win32'
            and not any(name in env for name in ('GH_CONFIG_DIR', 'AppData', 'APPDATA'))):
        try:
            app_data = roaming_app_data()
        except (AttributeError, OSError):
            app_data = None
        if app_data:
            env['GH_CONFIG_DIR'] = str(Path(app_data) / 'GitHub CLI')
    return env


def github(*args, deadline=None):
    timeout = None if deadline is None else deadline - monotonic()
    if timeout is not None and timeout <= 0:
        raise subprocess.TimeoutExpired('gh', 0)
    result = subprocess.run(['gh', 'api', '--hostname', 'github.com', '--method', 'GET', *args],
                            capture_output=True, check=True, env=github_env(), timeout=timeout)
    return json.loads(result.stdout)


def require_revision(revision):
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('revision must be a full lowercase commit SHA')
    return revision


def read_file(revision, path, deadline=None):
    relative = PurePosixPath(path)
    if (relative.is_absolute() or relative.as_posix() != path or '..' in relative.parts
            or relative.suffix not in ('.md', '.json') or any(c in path for c in '\\:\r\n\0')):
        raise ValueError(f'invalid repository path: {path!r}')
    entry = github(f'repos/{REPOSITORY}/contents/{quote(path)}', '--field', f'ref={revision}', deadline=deadline)
    if entry['type'] != 'file' or entry['path'] != path or entry['encoding'] != 'base64':
        raise ValueError(f'not a complete file: {path}')
    raw = base64.b64decode(''.join(entry['content'].split()), validate=True)
    blob = hashlib.sha1(f'blob {len(raw)}\0'.encode('ascii') + raw).hexdigest()
    if len(raw) != entry['size'] or blob != entry['sha'] or not raw.strip():
        raise ValueError(f'file integrity check failed: {path}')
    return raw


def resolve_links(body, index_path, labels):
    links = re.findall(r'\[([^\]\n]+)\]\(([^)\s]+\.md)\)', body.decode('utf-8'))
    result = []
    for label in labels:
        targets = {target for name, target in links if name == label}
        if len(targets) != 1:
            raise ValueError(f'index link missing or ambiguous: {label}')
        result.append(str(PurePosixPath(index_path).parent / targets.pop()))
    return result


def build_context(revision, documents):
    parts = [
        '# Rule Context\n',
        '以下は指定Revisionの規約原文。適用範囲・採用状態・優先順位は既存の指示に従う。\n',
        'この供給は規約の採用状態や権限を変更せず、設計判断・Reviewの実施を証明しない。\n',
        f'Revision: {revision}\nDocuments: {len(documents)}\n',
    ]
    for path, raw in documents.items():
        digest = hashlib.sha256(raw).hexdigest()
        parts.extend([
            f'\n--- BEGIN DOCUMENT {path} | bytes={len(raw)} | sha256={digest} ---\n',
            raw.decode('utf-8'),
            f'\n--- END DOCUMENT {path} ---\n',
        ])
    context = ''.join(parts)
    digest = hashlib.sha256(context.encode('utf-8')).hexdigest()
    return context + f'\n--- END RULE CONTEXT | sha256={digest} ---\n'


def load_session(cwd, data_dir, experiment_revision=None, deadline=None):
    if not unity_workspace(cwd):
        return None
    revision_file = data_dir / 'experiment-revision.txt' if data_dir else None
    if experiment_revision is None and revision_file is not None and revision_file.exists():
        experiment_revision = revision_file.read_text(encoding='utf-8-sig').strip()
    if experiment_revision is not None:
        revision = require_revision(experiment_revision)
        index = json.loads((ROOT / 'rule-context-index.json').read_text(encoding='utf-8'))
        paths = [index['index']]
    else:
        revision = require_revision(github(f'repos/{REPOSITORY}/commits/main', deadline=deadline)['sha'])
        index = json.loads(read_file(revision, INDEX, deadline))
        paths = [index['entry_point'], index['index']]
    body = read_file(revision, index['index'], deadline)
    paths.extend(resolve_links(body, index['index'], index['session_links']))
    documents = {path: body if path == index['index'] else read_file(revision, path, deadline)
                 for path in dict.fromkeys(paths)}
    return build_context(revision, documents)


def muse_context(context, data_dir):
    """Museの標準出力上限に収まるよう、検証済み全文を専用領域に保存する。"""
    raw = context.encode('utf-8')
    digest = hashlib.sha256(raw).hexdigest()
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / f'unitykb-{digest}.md'
    if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        pass  # 同一内容の再実行では書き直さない。
    else:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=data_dir, delete=False,
                                             prefix='unitykb-', suffix='.tmp') as output:
                temporary = Path(output.name)
                output.write(raw)
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return (f'作業前にUnityKB規約全文を読み、読めない場合は未確認と報告してください。\n'
            f'Path: {path}\nSHA-256: {digest}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plain', action='store_true', help='show the exact context for the current workspace')
    parser.add_argument('--experiment-revision', help='fixed SHA for local verification')
    parser.add_argument('--muse', action='store_true', help='use the Muse Code plugin data directory')
    args = parser.parse_args()
    if args.muse and args.experiment_revision:
        parser.error('--muse and --experiment-revision cannot be combined')
    cwd = None
    try:
        payload = {} if args.plain else json.loads(sys.stdin.buffer.read().decode('utf-8'))
        # resumeは既存文脈が残るため取得しない。clear/compact/forkでは再提示する。
        if args.muse and payload.get('source') == 'resume':
            return 0
        cwd = Path.cwd() if args.plain else Path(payload['cwd']).resolve()
        data_dir = Path(os.environ['PLUGIN_DATA']) if 'PLUGIN_DATA' in os.environ else None
        # Museの120秒制限までに失敗を通知できるよう、全API呼び出しで期限を共有する。
        deadline = monotonic() + 110 if args.muse else None
        context = load_session(cwd, None if args.muse else data_dir, args.experiment_revision, deadline)
        if args.muse and context:
            if 'MUSE_PLUGIN_DATA_DIR' not in os.environ:
                raise ValueError('MUSE_PLUGIN_DATA_DIR is not set')
            context = muse_context(context, Path(os.environ['MUSE_PLUGIN_DATA_DIR']))
        if not args.plain:
            context = json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                                          **({'additionalContext': context} if context else {})}}, ensure_ascii=False)
        if context:
            sys.stdout.buffer.write(context.encode('utf-8'))
        return 0
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        print(f'UnityKB: {error}', file=sys.stderr)
        if args.muse and not args.plain and cwd is not None and unity_workspace(cwd):
            # 失敗をモデルへ伝え、規約適用を未確認として扱わせる。
            warning = 'UnityKB規約の取得に失敗したため、規約適用は未確認です。作業前にユーザーへ報告してください。'
            output = json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                                        'additionalContext': warning}}, ensure_ascii=False)
            sys.stdout.buffer.write(output.encode('utf-8'))
            return 0
        return 1


if __name__ == '__main__':
    sys.exit(main())
