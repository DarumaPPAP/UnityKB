"""規約供給Pluginの原文・Revision・Scope・失敗時の回帰テスト。"""

import base64
import hashlib
import io
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from urllib.parse import unquote

import pytest

PLUGIN = Path(__file__).resolve().parents[1] / 'plugins' / 'unitykb'
sys.path.insert(0, str(PLUGIN / 'hooks'))
import session_start as loader

REVISION = 'a' * 40
LATEST = 'b' * 40
INDEX = 'development/README.md'
DOCS = ['development/design.md', 'development/decision.md', 'development/review.md']


@pytest.fixture
def api(monkeypatch):
    body = ('[設計原則](design.md)\r\n[Architecture判断](decision.md)\r\n'
            '[共通レビューChecklist](review.md)\r\n[設計原則](design.md)\r\n').encode()
    files = {loader.INDEX: (PLUGIN / 'rule-context-index.json').read_bytes(),
             'AGENTS.md': '入口\n'.encode(), INDEX: body,
             **{path: ('# 規約\r\n' + '本文・条件・例外\n' * 4000 + '末尾').encode() for path in DOCS}}
    history = {REVISION: dict(files), LATEST: dict(files)}
    calls = []

    def run(args, **kwargs):
        assert args[:6] == ['gh', 'api', '--hostname', 'github.com', '--method', 'GET']
        assert kwargs['env']['GH_PROMPT_DISABLED'] == '1'
        assert kwargs['capture_output'] and kwargs['check']
        calls.append(args[6:])
        prefix = f'repos/{loader.REPOSITORY}/'
        assert args[6].startswith(prefix)
        if args[6] == prefix + 'commits/main':
            entry = {'sha': LATEST}
        else:
            assert args[6].startswith(prefix + 'contents/')
            assert args[7] == '--field'
            ref = args[8].removeprefix('ref=')
            path = unquote(args[6][len(prefix + 'contents/'):])
            if path not in history[ref]:
                raise subprocess.CalledProcessError(1, args)
            raw = history[ref][path]
            entry = {'type': 'file', 'path': path, 'encoding': 'base64', 'size': len(raw),
                     'content': base64.encodebytes(raw).decode(),
                     'sha': hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}
        return SimpleNamespace(stdout=json.dumps(entry).encode())

    monkeypatch.setattr(loader.subprocess, 'run', run)
    return history, calls


@pytest.fixture
def project(tmp_path):
    for name in ['Assets', 'Packages', 'ProjectSettings']:
        (tmp_path / name).mkdir()
    (tmp_path / 'Packages/manifest.json').write_text('{}')
    (tmp_path / 'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 6000.3.2f1')
    return tmp_path


def assert_payload(context, revision, files, paths):
    assert f'Revision: {revision}\nDocuments: {len(paths)}\n' in context
    data = context.encode('utf-8')
    for path in paths:
        raw = files[path]
        begin = f'--- BEGIN DOCUMENT {path} | bytes={len(raw)} | sha256={hashlib.sha256(raw).hexdigest()} ---\n'.encode()
        end = f'\n--- END DOCUMENT {path} ---\n'.encode()
        assert begin + raw + end in data
    prefix, footer = data.rsplit(b'\n--- END RULE CONTEXT | sha256=', 1)
    assert footer == hashlib.sha256(prefix).hexdigest().encode() + b' ---\n'
    assert data.count(b'--- BEGIN DOCUMENT ') == len(paths)


def test_experiment_exact_payload_and_no_main_lookup(project, api):
    history, calls = api
    context = loader.load_session(project / 'Assets', None, REVISION)
    assert_payload(context, REVISION, history[REVISION], [INDEX, *DOCS])
    assert len(calls) == 4
    assert all(call[-1] == f'ref={REVISION}' for call in calls)
    assert context == loader.load_session(project, None, REVISION)


def test_normal_main_is_resolved_once_and_index_link_updates(project, api):
    history, calls = api
    files = history[LATEST]
    files[INDEX] = files[INDEX].replace(b'design.md', b'new.md')
    files['development/new.md'] = files.pop(DOCS[0])
    context = loader.load_session(project, None)
    assert_payload(context, LATEST, files, ['AGENTS.md', INDEX, 'development/new.md', *DOCS[1:]])
    assert calls[0] == [f'repos/{loader.REPOSITORY}/commits/main']
    assert len(calls) == 7
    assert all(call[-1] == f'ref={LATEST}' for call in calls[1:])


def test_non_unity_does_not_access_api(tmp_path, api):
    assert loader.load_session(tmp_path, None) is None
    assert api[1] == []


def test_plugin_data_switches_revision_without_project_changes(project, api):
    data = project / 'plugin-data'
    data.mkdir()
    pin = data / 'experiment-revision.txt'
    pin.write_text(REVISION, encoding='utf-8-sig')
    assert_payload(loader.load_session(project, data), REVISION, api[0][REVISION], [INDEX, *DOCS])
    pin.unlink()
    assert_payload(loader.load_session(project, data), LATEST, api[0][LATEST], ['AGENTS.md', INDEX, *DOCS])
    assert not (project / '.codex').exists()


@pytest.mark.parametrize('change', [b'', '[設計原則](other.md)\n'.encode()])
def test_missing_or_ambiguous_link_is_rejected(project, api, change):
    files = api[0][REVISION]
    files[INDEX] = files[INDEX] + change if change else b'# no links'
    with pytest.raises(ValueError):
        loader.load_session(project, None, REVISION)


@pytest.mark.parametrize('field,value', [('sha', '0' * 40), ('size', 1), ('encoding', 'none'), ('type', 'dir')])
def test_incomplete_or_wrong_blob_rejected(monkeypatch, field, value):
    raw = b'body'
    entry = {'type': 'file', 'path': INDEX, 'encoding': 'base64', 'size': len(raw),
             'content': base64.b64encode(raw).decode(),
             'sha': hashlib.sha1(b'blob 4\0' + raw).hexdigest()}
    entry[field] = value
    monkeypatch.setattr(loader, 'github', lambda *args, **kwargs: entry)
    with pytest.raises(ValueError):
        loader.read_file(REVISION, INDEX)


def test_hook_json_and_late_failure_no_partial_context(project, api, monkeypatch, capsysbinary):
    def invoke():
        monkeypatch.setattr(sys, 'argv', ['session_start.py', '--experiment-revision', REVISION])
        monkeypatch.setattr(sys, 'stdin', SimpleNamespace(buffer=io.BytesIO(json.dumps({'cwd': str(project)}).encode())))
        return loader.main()
    assert invoke() == 0
    out = json.loads(capsysbinary.readouterr().out)['hookSpecificOutput']
    assert out['hookEventName'] == 'SessionStart'
    assert_payload(out['additionalContext'], REVISION, api[0][REVISION], [INDEX, *DOCS])
    del api[0][REVISION][DOCS[-1]]
    assert invoke() == 1
    output = capsysbinary.readouterr()
    assert output.out == b'' and output.err


def test_reject_mutable_revision_before_api(project, api):
    with pytest.raises(ValueError):
        loader.load_session(project, None, 'main')
    assert api[1] == []


def test_package_wiring():
    manifest = json.loads((PLUGIN / 'plugin.json').read_bytes())
    assert manifest['$schema'] == 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
    assert manifest['name'] == 'unitykb'
    config = json.loads((PLUGIN / manifest['extensions']['com.openai']['hooks']).read_bytes())
    group = config['hooks']['SessionStart'][0]
    hook = group['hooks'][0]
    assert group['matcher'] == 'startup'
    assert hook['additionalContextLimit'] == 0 and hook['onFailure'] == 'block'
    for key in ['command', 'commandWindows']:
        assert hook[key].endswith('"${PLUGIN_ROOT}/hooks/session_start.py"')
    assert (PLUGIN / 'hooks/session_start.py').is_file()
    marketplace = json.loads((PLUGIN.parents[1] / '.agents/plugins/marketplace.json').read_bytes())
    entry = marketplace['plugins'][0]
    assert entry['name'] == manifest['name']
    assert (PLUGIN.parents[1] / entry['source']['path']).resolve() == PLUGIN


def test_muse_session_start(project, api, monkeypatch, capsysbinary, tmp_path):
    package = PLUGIN / 'hooks'
    manifest = json.loads((package / '.muse-plugin/plugin.json').read_bytes())
    hook, = manifest['capabilities']['hooks']
    assert hook['event'] == 'SessionStart'
    assert hook['statusMessage'] == 'Loading UnityKB rules'
    assert (package / hook['command'][1]).resolve() == Path(loader.__file__).resolve()
    monkeypatch.setattr(sys, 'argv', hook['command'][1:])
    data = tmp_path / 'Muse Data'
    monkeypatch.setenv('MUSE_PLUGIN_DATA_DIR', str(data))

    def invoke(source):
        payload = json.dumps({'source': source, 'cwd': str(project)}).encode()
        monkeypatch.setattr(sys, 'stdin', SimpleNamespace(buffer=io.BytesIO(payload)))
        return loader.main()

    assert invoke('resume') == 0
    assert api[1] == [] and not data.exists()
    assert invoke('startup') == 0
    output = capsysbinary.readouterr().out
    assert len(output) <= 16384
    result = json.loads(output)['hookSpecificOutput']
    assert result['hookEventName'] == 'SessionStart'
    saved, = data.iterdir()
    raw = saved.read_bytes()
    assert str(saved) in result['additionalContext']
    assert hashlib.sha256(raw).hexdigest() in result['additionalContext']
    assert_payload(raw.decode(), LATEST, api[0][LATEST], ['AGENTS.md', INDEX, *DOCS])
    # 同一内容の再実行では書き直さず、clear/compact/forkでもポインタを再提示する。
    os.utime(saved, (1000000000, 1000000000))
    for source in ['startup', 'clear', 'compact', 'fork']:
        assert invoke(source) == 0
        repeated = json.loads(capsysbinary.readouterr().out)['hookSpecificOutput']
        assert str(saved) in repeated['additionalContext']
        assert saved.stat().st_mtime == 1000000000
    del api[0][LATEST][DOCS[-1]]
    # 取得失敗はモデルへ未確認として伝え、部分的なポインタは返さない。
    assert invoke('startup') == 0
    failed = json.loads(capsysbinary.readouterr().out)['hookSpecificOutput']
    assert '未確認' in failed['additionalContext']
    assert str(saved) not in failed['additionalContext']


def test_muse_non_unity_does_not_access_api(tmp_path, api, monkeypatch, capsysbinary):
    monkeypatch.setattr(sys, 'argv', ['session_start.py', '--muse'])
    monkeypatch.setenv('MUSE_PLUGIN_DATA_DIR', str(tmp_path / 'data'))
    payload = json.dumps({'source': 'startup', 'cwd': str(tmp_path)}).encode()
    monkeypatch.setattr(sys, 'stdin', SimpleNamespace(buffer=io.BytesIO(payload)))
    assert loader.main() == 0
    result = json.loads(capsysbinary.readouterr().out)['hookSpecificOutput']
    assert 'additionalContext' not in result
    assert api[1] == [] and not (tmp_path / 'data').exists()


def test_muse_plain_shows_pointer(project, api, monkeypatch, capsysbinary, tmp_path):
    monkeypatch.chdir(project)
    monkeypatch.setattr(sys, 'argv', ['session_start.py', '--plain', '--muse'])
    monkeypatch.setenv('MUSE_PLUGIN_DATA_DIR', str(tmp_path / 'data'))
    assert loader.main() == 0
    output = capsysbinary.readouterr().out.decode()
    assert output.startswith('作業前にUnityKB規約全文を読み')
    assert 'Path: ' in output and 'SHA-256: ' in output


def test_muse_rejects_experiment_revision(monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['session_start.py', '--muse', '--experiment-revision', REVISION])
    with pytest.raises(SystemExit):
        loader.main()


def test_github_env_reconstructs_windows_config_dir(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    for name in ['GH_CONFIG_DIR', 'AppData', 'APPDATA']:
        monkeypatch.delenv(name, raising=False)
    app_data = 'C:\\Users\\test\\AppData\\Roaming'
    monkeypatch.setattr(loader, 'roaming_app_data', lambda: app_data)
    env = loader.github_env()
    assert env['GH_CONFIG_DIR'] == str(Path(app_data) / 'GitHub CLI')
    monkeypatch.setenv('GH_CONFIG_DIR', 'custom')
    assert loader.github_env()['GH_CONFIG_DIR'] == 'custom'


def test_muse_timeout_reports_failure(project, api, monkeypatch, capsysbinary):
    monkeypatch.setattr(sys, 'argv', ['session_start.py', '--muse'])
    payload = json.dumps({'source': 'startup', 'cwd': str(project)}).encode()
    monkeypatch.setattr(sys, 'stdin', SimpleNamespace(buffer=io.BytesIO(payload)))
    clock = iter([0, 0, 100])
    monkeypatch.setattr(loader, 'monotonic', lambda: next(clock))
    run = subprocess.run
    timeouts = []

    def stall(args, **kwargs):
        timeouts.append(kwargs['timeout'])
        if len(timeouts) == 1:
            return run(args, **kwargs)
        raise subprocess.TimeoutExpired(args, kwargs['timeout'])

    monkeypatch.setattr(subprocess, 'run', stall)
    assert loader.main() == 0
    assert timeouts == [110, 10]
    result = json.loads(capsysbinary.readouterr().out)['hookSpecificOutput']
    assert '未確認' in result['additionalContext']
    assert 'Path:' not in result['additionalContext']


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows only')
def test_roaming_app_data_on_windows(monkeypatch):
    app_data = loader.roaming_app_data()
    assert app_data and Path(app_data).is_dir()
    for name in ['GH_CONFIG_DIR', 'AppData', 'APPDATA']:
        monkeypatch.delenv(name, raising=False)
    env = loader.github_env()
    assert env['GH_CONFIG_DIR'] == str(Path(app_data) / 'GitHub CLI')


@pytest.mark.skipif(not (os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')),
                    reason='GH_TOKEN is required for the real GitHub API')
def test_muse_subprocess_real_api(project, tmp_path):
    """hookと同じargv・stdin・制限環境で起動し、実APIから保存まで確認する。

    GH_TOKENはCI専用の注入であり、実hookへtokenが渡ることの確認ではない。
    認証情報の発見はWindows実機確認の対象として残る。
    """
    package = PLUGIN / 'hooks'
    manifest = json.loads((package / '.muse-plugin/plugin.json').read_bytes())
    hook, = manifest['capabilities']['hooks']
    python = shutil.which(hook['command'][0])
    assert python, hook['command'][0]
    data = tmp_path / 'Muse Data'
    env = {name: os.environ[name] for name in
           ['PATH', 'HOME', 'USER', 'LOGNAME', 'TMPDIR', 'TEMP', 'TMP', 'SHELL',
            'LANG', 'LC_ALL', 'TERM', 'COMSPEC', 'PATHEXT', 'SystemRoot', 'WINDIR']
           if name in os.environ}
    env['MUSE_PLUGIN_DATA_DIR'] = str(data)
    env['GH_TOKEN'] = os.environ.get('GH_TOKEN') or os.environ['GITHUB_TOKEN']

    def invoke(source):
        payload = json.dumps({'hook_event_name': 'SessionStart', 'source': source,
                              'cwd': str(project)}).encode()
        return subprocess.run([python, str(package / 'session_start.py'), '--muse'],
                              input=payload, capture_output=True, env=env, timeout=120)

    result = invoke('startup')
    assert result.returncode == 0, result.stderr.decode()
    assert len(result.stdout) <= 16384
    context = json.loads(result.stdout)['hookSpecificOutput']['additionalContext']
    saved, = data.iterdir()
    raw = saved.read_bytes()
    assert str(saved) in context
    assert hashlib.sha256(raw).hexdigest() in context
    assert b'Revision: ' in raw and b'--- BEGIN DOCUMENT AGENTS.md' in raw
    os.utime(saved, (1000000000, 1000000000))
    repeated = invoke('clear')
    assert repeated.returncode == 0, repeated.stderr.decode()
    assert str(saved) in json.loads(repeated.stdout)['hookSpecificOutput']['additionalContext']
    assert saved.stat().st_mtime == 1000000000
