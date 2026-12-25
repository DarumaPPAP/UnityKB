"""UnityKB仕様 v1.2 のS1–S10を検査する読み取り専用Validator。"""
from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt
from yaml.nodes import MappingNode, ScalarNode, SequenceNode


REQUIRED_FILES = ("home.md", "topics.md", "README.md", "AGENTS.md", "meta/unity-spec.md", ".github/workflows/check-vault.yml")
GIT_REQUIRED_FILES = (".gitignore", ".obsidian/app.json", *REQUIRED_FILES)
GITHUB_REPO = "DarumaPPAP/UnityKB"
GITHUB_BRANCH = "main"
FILE_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
FOLDER_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RELEASE_LINE = re.compile(r"^\d{4}\.\d+$")
EDITOR_VERSION = re.compile(r"^\d{4}\.\d+\.\d+(?:[abfcp]\d+|x)(?:-[A-Za-z0-9][A-Za-z0-9._-]*)?$")
VERSION_FOLDER = re.compile(r"^\d{4}\.\d+$")
TYPE_VALUES = frozenset(("reference", "explanation", "howto", "tutorial", "experiment", "decision", "standard", "release_note", "known_issue", "migration"))
STATUS_VALUES = frozenset(("draft", "reviewed", "stale", "superseded"))
PIPELINE_VALUES = frozenset(("brp", "srp", "urp", "hdrp"))
STAGE_VALUES = frozenset(("alpha", "beta", "release", "unknown"))
VERSION_TYPES = frozenset(("release_note", "known_issue", "migration"))
LIST_FIELDS = frozenset(("unity_versions", "tested_editor_versions", "affected_editor_versions", "render_pipelines", "sources"))
EDITOR_LIST_FIELDS = ("tested_editor_versions", "affected_editor_versions")
EDITOR_SINGLE_FIELDS = ("introduced_in", "fixed_in")
SKIP_DIRS = frozenset((".git", "temp", "__pycache__", ".pytest_cache"))
MARKDOWN = MarkdownIt("commonmark").enable("table")


@dataclass(frozen=True)
class Finding:
    rule: str
    level: str  # ERROR, WARN, SKIP
    path: str
    detail: str


class UniqueKeySafeLoader(yaml.SafeLoader):
    """safe_loadに加えYAMLキーの重複を拒否する。"""


def construct_unique_mapping(loader: yaml.SafeLoader, node: MappingNode, deep: bool = False) -> dict:
    result: dict = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, (str, int, float, bool, tuple)):
            raise yaml.constructor.ConstructorError("", node.start_mark, "invalid mapping key", key_node.start_mark)
        if key in result:
            raise yaml.constructor.ConstructorError("", node.start_mark, f"duplicate YAML key: {key!r}", key_node.start_mark)
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeySafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_unique_mapping)


def is_inside_skipped_area(relative: Path) -> bool:
    return any(part in SKIP_DIRS for part in relative.parts)


def append(findings: list[Finding], rule: str, level: str, path: str, detail: str) -> None:
    findings.append(Finding(rule, level, path, detail))


def frontmatter(content: str, name: str, findings: list[Finding]) -> tuple[dict | None, MappingNode | None, str]:
    """先頭YAMLのみ解析。本文に現れる '---' は変更しない。"""
    lines = content.lstrip("\ufeff").splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None, None, content
    close_at = next((i for i in range(1, len(lines)) if lines[i].strip() in ("---", "...")), None)
    if close_at is None:
        append(findings, "S4", "ERROR", name, "YAML frontmatter の終端 --- がありません")
        return None, None, ""
    yaml_text = "".join(lines[1:close_at])
    body = "".join(lines[close_at + 1:])
    try:
        data = yaml.load(yaml_text, Loader=UniqueKeySafeLoader)
        node = yaml.compose(yaml_text, Loader=yaml.SafeLoader)
    except yaml.YAMLError as ex:
        append(findings, "S4", "ERROR", name, f"YAML解析エラー: {ex}")
        return None, None, body
    if data is None:
        data = {}
    if not isinstance(data, dict) or not isinstance(node, (MappingNode, type(None))):
        append(findings, "S4", "ERROR", name, "YAML frontmatterはMapping（キーと値）にしてください")
        return None, None, body
    if any(not isinstance(k, str) for k in data):
        append(findings, "S4", "ERROR", name, "YAMLキーは文字列にしてください")
    if any(isinstance(k, str) and not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", k) for k in data):
        append(findings, "S4", "ERROR", name, "YAMLキーはsnake_caseにしてください")
    return data, node, body


def field_nodes(root: MappingNode | None) -> dict[str, yaml.Node]:
    if root is None:
        return {}
    return {k.value: v for k, v in root.value if isinstance(k, ScalarNode)}


def check_double_quote(node: yaml.Node | None) -> bool:
    return isinstance(node, ScalarNode) and node.style == '"'


def check_version_string(value: object, node: yaml.Node | None, regex: re.Pattern, rule: str, name: str, key: str, findings: list[Finding]) -> None:
    if not isinstance(value, str) or not regex.fullmatch(value):
        append(findings, rule, "ERROR", name, f"{key}: Version文字列の形式が不正です（{value!r}）")
    elif not check_double_quote(node):
        append(findings, rule, "ERROR", name, f"{key}: Version文字列はYAMLでダブルクォートしてください")


def is_skill_manifest(relative: Path) -> bool:
    return (
        len(relative.parts) == 4
        and relative.parts[:2] == (".agents", "skills")
        and relative.name == "SKILL.md"
    )


def is_skill_resource(relative: Path) -> bool:
    """Skillの任意リソース。標準のreferences/REFERENCE.md等を許容する。"""
    return len(relative.parts) >= 4 and relative.parts[:2] == (".agents", "skills")


def check_skill_manifest(path: Path, root: Path, contents: str, findings: list[Finding]) -> None:
    """Agent Skills仕様の必須メタデータを検査する。技術ノートとは別契約。"""
    relative = path.relative_to(root)
    name = relative.as_posix()
    data, _, _ = frontmatter(contents, name, findings)
    if data is None:
        append(findings, "S4", "ERROR", name, "SKILL.mdにはYAML frontmatterが必要です")
        return
    skill_name = data.get("name")
    if (
        not isinstance(skill_name, str)
        or len(skill_name) > 64
        or not SKILL_NAME.fullmatch(skill_name)
        or skill_name != relative.parent.name
    ):
        append(findings, "S4", "ERROR", name, "Skill nameは親フォルダ名と一致する1〜64文字のkebab-caseにしてください")
    description = data.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        append(findings, "S4", "ERROR", name, "Skill descriptionは1〜1024文字の説明文が必要です")


def check_note_properties(path: Path, root: Path, contents: str, findings: list[Finding]) -> None:
    rel = path.relative_to(root)
    name = rel.as_posix()
    data, ast, _ = frontmatter(contents, name, findings)
    is_template = rel.parts[:2] == ("meta", "templates")
    is_version = rel.parts[:2] == ("domain", "version") and len(rel.parts) >= 4
    is_adr = rel.parts[:2] == ("meta", "decisions")
    is_tech = bool(rel.parts and rel.parts[0] in ("domain", "development", "external-pipeline"))
    needs_types = (is_tech or is_adr or name == "meta/unity-spec.md") and not is_template
    if data is None:
        if needs_types and not contents.startswith("---"):
            append(findings, "S4", "ERROR", name, "正式ノートにはYAML frontmatter（type/status）が必要です")
        return
    if is_template:
        # 雛形はplaceholderが許される。構文検査だけ行う。
        return
    nodes = field_nodes(ast)
    if needs_types and ("type" not in data or "status" not in data):
        append(findings, "S4", "ERROR", name, "正式ノートにはtypeとstatusが必須です")
    if "type" in data and (not isinstance(data["type"], str) or data["type"] not in TYPE_VALUES):
        append(findings, "S4", "ERROR", name, "typeが許容Enumに一致しません")
    if "status" in data and (not isinstance(data["status"], str) or data["status"] not in STATUS_VALUES):
        append(findings, "S4", "ERROR", name, "statusが許容Enumに一致しません")
    if is_adr and data.get("type") != "decision":
        append(findings, "S4", "ERROR", name, "ADRのtypeはdecisionです")
    if name == "meta/unity-spec.md" and data.get("type") != "standard":
        append(findings, "S4", "ERROR", name, "仕様書のtypeはstandardです")

    for key in LIST_FIELDS:
        if key in data and (not isinstance(data[key], list) or any(not isinstance(x, str) for x in data[key])):
            append(findings, "S5" if key == "unity_versions" else "S6" if key in EDITOR_LIST_FIELDS else "S4", "ERROR", name, f"{key}は文字列のListにしてください")
    if "render_pipelines" in data and isinstance(data["render_pipelines"], list):
        for value in data["render_pipelines"]:
            if value not in PIPELINE_VALUES:
                append(findings, "S4", "ERROR", name, f"render_pipelines: {value!r} は無効です")
    if "source_checked" in data and data["source_checked"] is not None:
        v = data["source_checked"]
        if isinstance(v, date) and not isinstance(v, str):
            valid = True
        elif isinstance(v, str):
            try:
                valid = date.fromisoformat(v).isoformat() == v
            except ValueError:
                valid = False
        else:
            valid = False
        if not valid:
            append(findings, "S4", "ERROR", name, "source_checkedは実際に確認したYYYY-MM-DD形式の日付にしてください")

    if "release_line" in data:
        check_version_string(data["release_line"], nodes.get("release_line"), RELEASE_LINE, "S5", name, "release_line", findings)
    if isinstance(data.get("unity_versions"), list):
        values_node = nodes.get("unity_versions")
        children = values_node.value if isinstance(values_node, SequenceNode) else []
        for i, v in enumerate(data["unity_versions"]):
            check_version_string(v, children[i] if i < len(children) else None, RELEASE_LINE, "S5", name, f"unity_versions[{i}]", findings)
    for key in EDITOR_LIST_FIELDS:
        if isinstance(data.get(key), list):
            values_node = nodes.get(key)
            children = values_node.value if isinstance(values_node, SequenceNode) else []
            for i, v in enumerate(data[key]):
                check_version_string(v, children[i] if i < len(children) else None, EDITOR_VERSION, "S6", name, f"{key}[{i}]", findings)
    for key in EDITOR_SINGLE_FIELDS:
        if key in data and data[key] is not None and data[key] != "":
            check_version_string(data[key], nodes.get(key), EDITOR_VERSION, "S6", name, key, findings)
    if "unity_versions" in data:
        append(findings, "S7", "ERROR", name, "unity_versionsは使用しません。特定Releaseの変更・不具合はdomain/version/のrelease_lineに記録してください")
    if is_version:
        folder = rel.parts[2]
        if data.get("release_line") != folder:
            append(findings, "S7", "ERROR", name, f"release_lineが親フォルダ {folder} と一致しません")
        if data.get("type") not in VERSION_TYPES:
            append(findings, "S7", "ERROR", name, "Versionノートのtypeはrelease_note/known_issue/migrationのみです")
        if data.get("release_stage") not in STAGE_VALUES:
            append(findings, "S8", "ERROR", name, "release_stageはalpha/beta/release/unknownのいずれかが必須です")
        if not data.get("source_checked"):
            append(findings, "S8", "WARN", name, "Versionノートのsource_checkedが未記入です。Release段階の確認日を記録してください")
    elif "release_stage" in data and data["release_stage"] not in STAGE_VALUES:
        append(findings, "S8", "ERROR", name, "release_stageに不正な値が設定されています")


def validate_link(dest: str, origin: Path, root: Path, findings: list[Finding], approx_line: int) -> None:
    """リンク先を静的に解決する。アンカー完全検証は行わず警告する。"""
    parts = urlsplit(dest)
    if parts.scheme or parts.netloc:
        return  # https:, mailto:, obsidian:などはVault外
    target_text = unquote(parts.path).replace("\\", "/")
    target = (origin.parent / target_text).resolve() if target_text else origin.resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        append(findings, "S3", "ERROR", origin.relative_to(root).as_posix(), f"L{approx_line}: Vault外へのリンク: {dest}")
        return
    if not target.exists() and not Path(target_text).suffix and target_text:
        markdown_candidate = target.with_suffix(".md")
        if markdown_candidate.is_file():
            target = markdown_candidate
    if not target.exists():
        append(findings, "S3", "ERROR", origin.relative_to(root).as_posix(), f"L{approx_line}: リンク先が存在しません: {dest}")
    elif parts.fragment:
        append(findings, "S3", "WARN", origin.relative_to(root).as_posix(), f"L{approx_line}: #アンカーの一致はPhase 1で未検査: {dest}")


def check_links(path: Path, root: Path, content: str, findings: list[Finding]) -> None:
    name = path.relative_to(root).as_posix()
    try:
        tokens = MARKDOWN.parse(content)
    except Exception as ex:
        append(findings, "S3", "ERROR", name, f"Markdown解析に失敗: {ex}")
        return
    for token in tokens:
        if token.type in ("html_inline", "html_block") and re.search(r"<\s*(?:a|img)\b", token.content, re.I):
            append(findings, "S3", "WARN", name, "HTML <a>/<img> のリンクは検査対象外です。Markdownリンクの利用を推奨します")
        if token.type != "inline":
            continue
        line = token.map[0] + 1 if token.map else 1
        children = token.children or []
        for child in children:
            if child.type == "link_open" and child.attrs.get("href") is not None:
                validate_link(str(child.attrs["href"]), path, root, findings, line)
            if child.type == "image" and child.attrs.get("src") is not None:
                validate_link(str(child.attrs["src"]), path, root, findings, line)
        # CommonMarkでコード・エスケープが解釈されたtext tokenに限定して候補を探す。
        # rawソースに無エスケープ[[が存在しない場合は\[\[の誤検出を防ぐ。
        raw_without_inline_code = re.sub(r"(?<!\\)(`+).*?\1", "", token.content, flags=re.S)
        raw_wiki = re.search(r"(?<!\\)(?:\\\\)*\[\[", raw_without_inline_code) is not None
        has_wiki_text = any(child.type == "text" and "[[" in child.content for child in children)
        if raw_wiki and has_wiki_text:
            append(findings, "S3", "ERROR", name, f"L{line}: 本文のWikilink構文は禁止です。相対Markdownリンクにしてください")


def check_git(root: Path, findings: list[Finding], *, pre_commit: bool = False) -> None:
    """Gitは必須。初回Commit前のみ --pre-commit でIndex検査を許可する。"""
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True, check=False)
    except OSError:
        append(findings, "S9", "ERROR", ".", "Gitが見つかりません。Git for Windowsをインストールしてください")
        return
    if top.returncode != 0:
        append(findings, "S9", "ERROR", ".", "Git Repositoryがありません。Obsidianを開く前にinit-git.ps1を実行してください")
        return
    if Path(top.stdout.strip()).resolve() != root.resolve():
        append(findings, "S9", "ERROR", ".", "Git RootがVaultと一致しません。親Repositoryへの混入を防いでください")
        return

    result = subprocess.run(["git", "ls-files", "-z", "--cached"], cwd=root, capture_output=True, check=False)
    if result.returncode:
        append(findings, "S9", "ERROR", ".", "git ls-filesに失敗しました")
        return
    tracked: set[str] = set()
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        p = raw.decode("utf-8", "replace").replace("\\", "/")
        tracked.add(p)
        if p == "temp" or p.startswith("temp/") or (p.startswith(".obsidian/") and p != ".obsidian/app.json"):
            append(findings, "S9", "ERROR", p, "Git追跡禁止のファイルがIndexに存在します")
    for needed in GIT_REQUIRED_FILES:
        if needed not in tracked:
            append(findings, "S9", "ERROR", needed, "必須ファイルがGit Indexで追跡されていません")

    head = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"], cwd=root, capture_output=True, check=False)
    if head.returncode != 0:
        if pre_commit:
            append(findings, "S9", "WARN", ".", "初回Commitは未実施。差分を確認してCommit後に通常検証を実行してください")
        else:
            append(findings, "S9", "ERROR", ".", "初回Commitがありません。--pre-commitで検証後、Commitしてください")
    else:
        committed_result = subprocess.run(["git", "ls-tree", "-r", "--name-only", "-z", "HEAD"], cwd=root, capture_output=True, check=False)
        if committed_result.returncode:
            append(findings, "S9", "ERROR", ".", "HEADの追跡ファイルを確認できません")
        else:
            committed = {v.decode("utf-8", "replace").replace("\\", "/") for v in committed_result.stdout.split(b"\0") if v}
            for needed in GIT_REQUIRED_FILES:
                if needed not in committed:
                    append(findings, "S9", "ERROR", needed, "必須ファイルがまだCommitされていません")



def parse_github_origin(value: str) -> str | None:
    """github.comのみ。URLのホスト偽装やhttps以外の平文通信は拒否。"""
    patterns = (
        r"https://github\.com/([^/\s]+/[^/\s]+?)(?:\.git)?/?",
        r"git@github\.com:([^/\s]+/[^/\s]+?)(?:\.git)?/?",
        r"ssh://git@github\.com/([^/\s]+/[^/\s]+?)(?:\.git)?/?",
    )
    for pattern in patterns:
        match = re.fullmatch(pattern, value.strip(), flags=re.I)
        if match:
            return match.group(1)
    return None


def check_github(root: Path, findings: list[Finding], *, bootstrap: bool = False, verify_remote: bool = False) -> None:
    """S10: GitHubのremote設定、必要時にPrivate/remote mainの到達性を検査。"""
    result = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True, check=False)
    if result.returncode:
        append(findings, "S10", "WARN" if bootstrap else "ERROR", ".", "GitHub originが未設定です。Private Repository作成・接続が必須です")
        return
    url = result.stdout.strip()
    repo = parse_github_origin(url)
    if repo is None or repo.casefold() != GITHUB_REPO.casefold():
        append(findings, "S10", "ERROR", ".", f"originはgithub.com/{GITHUB_REPO}を参照してください（現在: {url}）")
        return

    if not verify_remote:
        return  # 通常のオフライン検証はremote名とURLの契約のみを確認。

    try:
        metadata = subprocess.run(["gh", "repo", "view", GITHUB_REPO, "--json", "nameWithOwner,isPrivate,defaultBranchRef"],
                                  cwd=root, capture_output=True, text=True, check=False, timeout=25)
    except (OSError, subprocess.TimeoutExpired):
        append(findings, "S10", "ERROR", ".", "ghでGitHubを確認できません。gh auth login/ネットワークを確認してください")
        return
    if metadata.returncode:
        append(findings, "S10", "ERROR", ".", "GitHubリポジトリを認証付きで参照できません（gh repo view失敗）")
        return
    try:
        data = json.loads(metadata.stdout)
    except (json.JSONDecodeError, ValueError):
        append(findings, "S10", "ERROR", ".", "gh repo viewのJSONを解析できません")
        return
    if data.get("nameWithOwner", "").casefold() != GITHUB_REPO.casefold() or data.get("isPrivate") is not True:
        append(findings, "S10", "ERROR", ".", "GitHubリポジトリの所有者・Private設定が不正です")
    branch_info = data.get("defaultBranchRef")
    if not isinstance(branch_info, dict) or branch_info.get("name") != GITHUB_BRANCH:
        append(findings, "S10", "ERROR", ".", f"GitHubのDefault Branchは{GITHUB_BRANCH}が必須です")

    try:
        remote = subprocess.run(["git", "-C", str(root), "ls-remote", "--exit-code", "origin", f"refs/heads/{GITHUB_BRANCH}"],
                                capture_output=True, text=True, check=False, timeout=25,
                                env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.TimeoutExpired):
        append(findings, "S10", "ERROR", ".", "GitHub originへの接続に失敗・タイムアウトしました")
        return
    if remote.returncode:
        append(findings, "S10", "ERROR", ".", f"GitHub origin/{GITHUB_BRANCH}が確認できません。Pushを実行してください")
        return
    remote_sha = remote.stdout.split()[0] if remote.stdout.split() else None
    local = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", GITHUB_BRANCH], capture_output=True, text=True, check=False)
    if not remote_sha or local.returncode or remote_sha != local.stdout.strip():
        append(findings, "S10", "ERROR", ".", f"ローカル{GITHUB_BRANCH}とGitHubの{GITHUB_BRANCH}が一致しません（未Push/未Pull/分岐の可能性）")

def is_tech_source_path(relative: Path) -> bool:
    """domain/.../tech/<技術>/source/以下だけを技術Sampleの保存場所とする。"""
    parts = relative.parts
    if len(parts) < 4 or parts[0] != "domain":
        return False
    return any(
        parts[i] == "tech"
        and FOLDER_NAME.fullmatch(parts[i + 1]) is not None
        and parts[i + 2] == "source"
        for i in range(1, len(parts) - 2)
    )


def validate(root: Path, *, pre_commit: bool = False, verify_remote: bool = False) -> list[Finding]:
    root = root.resolve()
    findings: list[Finding] = []
    for required in REQUIRED_FILES:
        if not (root / required).is_file():
            append(findings, "S1", "ERROR", required, "必須ファイルがありません")
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if is_inside_skipped_area(rel):
            continue
        if path.is_symlink():
            append(findings, "S2", "WARN", rel.as_posix(), "シンボリックリンクの実体は通常の分類検査対象外です")
            continue
        if path.is_dir():
            if rel.parts in ((".obsidian",), (".github",), (".agents",)):
                continue
            if path.name == "source" and rel.parts[0] == "domain" and not is_tech_source_path(rel):
                append(findings, "S2", "ERROR", rel.as_posix(),
                       "技術Sourceはdomain/.../tech/<技術名>/source/に配置してください")
            if is_tech_source_path(rel) or is_skill_resource(rel):
                # 外部SourceとSkillの任意リソースは原来のディレクトリ名を維持する。
                continue
            # Muse Codeのネイティブmanifestに必須のディレクトリ名。
            if rel.as_posix() == "plugins/unitykb/hooks/.muse-plugin":
                continue
            if not (FOLDER_NAME.fullmatch(path.name) or VERSION_FOLDER.fullmatch(path.name)):
                append(findings, "S2", "ERROR", rel.as_posix(), "フォルダ名はkebab-caseまたはVersion系統形式にしてください")
        elif path.suffix.lower() == ".md":
            if is_tech_source_path(rel):
                # LICENSE.md / README.md 等は技術ノートではなく上流の原文。
                # frontmatterやノート命名、Vault内リンクを強制しない。
                continue
            if is_skill_resource(rel) and not is_skill_manifest(rel):
                # references/REFERENCE.md 等はSkillリソース。技術ノート規約は適用しない。
                continue
            if path.name not in ("README.md", "AGENTS.md") and not is_skill_manifest(rel) and not FILE_NAME.fullmatch(path.name):
                append(findings, "S2", "ERROR", rel.as_posix(), "Markdownのファイル名がkebab-caseではありません")
            try:
                content = path.read_text(encoding="utf-8-sig")
            except (UnicodeError, OSError) as ex:
                append(findings, "S4", "ERROR", rel.as_posix(), f"Markdownを読み込めません: {ex}")
                continue
            if is_skill_manifest(rel):
                check_skill_manifest(path, root, content, findings)
            else:
                check_note_properties(path, root, content, findings)
            check_links(path, root, content, findings)
    check_git(root, findings, pre_commit=pre_commit)
    # Git Rootが有効な場合のみGitHub remoteを検査。S9の診断エラーとは分離する。
    if not any(issue.rule == "S9" and issue.path == "." and issue.level == "ERROR" for issue in findings):
        check_github(root, findings, bootstrap=pre_commit, verify_remote=verify_remote)
    return findings

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="UnityKB Vault静的チェック (S1–S10)")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2], help="Vault Root（既定はスクリプトから2階層上）")
    parser.add_argument("--pre-commit", action="store_true", help="初回GitHub Push前のローカル検査（未Commit/未originはWARN）")
    parser.add_argument("--verify-remote", action="store_true", help="ghとネットワークを使いGitHub Private/Default Branch/Push済みSHAを検証（導入完了時）")
    args = parser.parse_args(argv)
    if not args.root.is_dir():
        parser.error(f"Vault Rootが見つかりません: {args.root}")
    if args.pre_commit and args.verify_remote:
        parser.error("--pre-commit と --verify-remote は併用できません")
    issues = validate(args.root, pre_commit=args.pre_commit, verify_remote=args.verify_remote)
    for issue in issues:
        print(f"[{issue.rule}][{issue.level}] {issue.path}: {issue.detail}")
    err = sum(f.level == "ERROR" for f in issues)
    warn = sum(f.level == "WARN" for f in issues)
    skip = sum(f.level == "SKIP" for f in issues)
    print(f"UnityKB Validator: errors={err}, warnings={warn}, skipped={skip}")
    if err:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS (静的検査。GitHubのPrivate/Push確認は --verify-remote が必要)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
