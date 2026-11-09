"""S1–S10の正常系・失敗系と誤検出リスクの回帰テスト。"""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import textwrap

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_vault import validate, parse_github_origin, GITHUB_REPO  # noqa: E402


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    for path in ("home.md", "topics.md", "README.md", "AGENTS.md"):
        (tmp_path / path).write_text("# テスト\n", encoding="utf-8")
    (tmp_path / "meta").mkdir()
    (tmp_path / "meta/unity-spec.md").write_text("---\ntype: standard\nstatus: reviewed\n---\n# Spec\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("/temp/\n/.obsidian/*\n!/.obsidian/app.json\n", encoding="utf-8")
    (tmp_path / ".obsidian").mkdir()
    (tmp_path / ".obsidian/app.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / ".github/workflows").mkdir(parents=True)
    (tmp_path / ".github/workflows/check-vault.yml").write_text("name: Sample CI\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", ".gitignore", ".obsidian/app.json", "README.md", "AGENTS.md", "home.md", "topics.md", "meta/unity-spec.md", ".github/workflows/check-vault.yml"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "remote", "add", "origin", "https://github.com/DarumaPPAP/UnityKB.git"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=UnityKB Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "initial"], check=True)
    return tmp_path


def write(vault: Path, path: str, content: str) -> None:
    full = vault / path
    full.parent.mkdir(parents=True, exist_ok=True)
    full.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")


def errors(vault: Path, rule: str | None = None):
    return [x for x in validate(vault) if x.level == "ERROR" and (rule is None or x.rule == rule)]


def test_base_valid(vault):
    assert errors(vault) == []


def test_s1_required(vault):
    (vault / "home.md").unlink()
    assert len(errors(vault, "S1")) == 1


def test_s2_bad_markdown_and_folder(vault):
    write(vault, "domain/Bad Folder/Memo_1.md", "# note\n")
    assert len(errors(vault, "S2")) == 2


def test_s2_version_folder_and_ignored_cache(vault):
    write(vault, "domain/version/6000.3/release-notes.md", '''
        ---
        type: release_note
        status: draft
        release_line: "6000.3"
        release_stage: unknown
        ---
        # note
    ''')
    write(vault, "temp/private.md", "# temp\n")
    assert errors(vault, "S2") == []
    assert errors(vault, "S7") == []
    assert errors(vault, "S8") == []


def test_agent_skill_manifest_valid(vault):
    write(vault, ".agents/skills/unitydb-tech-source-import/SKILL.md", """
        ---
        name: unitydb-tech-source-import
        description: Use when importing a GitHub reference sample into a UnityKB technology folder.
        ---
        # Skill
        Source review only.
    """)
    assert errors(vault, "S2") == []
    assert errors(vault, "S4") == []


def test_agent_skill_reference_resource_can_have_standard_name(vault):
    write(vault, ".agents/skills/unitydb-tech-source-import/SKILL.md", """
        ---
        name: unitydb-tech-source-import
        description: Import reference source under tech directories.
        ---
        # Skill
        See reference.
    """)
    write(vault, ".agents/skills/unitydb-tech-source-import/references/REFERENCE.md", """
        # Reference
        External resources are stored separately.
    """)
    write(vault, ".agents/skills/unitydb-tech-source-import/assets/SampleAsset.md", """
        # Asset
        Auxiliary note, not a UnityKB domain note.
    """)
    assert errors(vault, "S2") == []
    assert errors(vault, "S4") == []


def test_agent_skill_manifest_invalid_metadata(vault):
    write(vault, ".agents/skills/unitydb-tech-source-import/SKILL.md", """
        ---
        name: wrong-name
        description: ""
        ---
        # Skill
    """)
    assert len(errors(vault, "S4")) == 2


def test_agent_skill_manifest_is_not_global_markdown_name_exception(vault):
    write(vault, "domain/SKILL.md", "# Invalid placement")
    write(vault, ".agents/skills/unitydb-tech-source-import/OTHER.md", "# Invalid name")
    assert len(errors(vault, "S2")) == 2


def test_tech_source_location_valid(vault):
    write(vault, "domain/rendering/tech/sample-tech/sample-tech.md", """
        ---
        type: explanation
        status: draft
        ---
        # Sample technology
    """)
    write(vault, "domain/rendering/tech/sample-tech/source/sample-repository/Assets/Scripts/SampleFeature.cs", "// sample")
    write(vault, "domain/tech/another-tech/source/another-repository/Assets/source/example.txt", "example")
    write(vault, "domain/rendering/tech/sample-tech/source/sample-repository/LICENSE.md", """
        License text
        [Upstream link](missing-in-local-vault.md)
    """)
    assert errors(vault, "S2") == []
    assert errors(vault, "S3") == []
    assert errors(vault, "S4") == []


@pytest.mark.parametrize("path", [
    "domain/rendering/sample-tech/source/SampleFeature.cs",
    "domain/rendering/tech/source/SampleFeature.cs",
    "domain/rendering/tech/sample-tech/extra/source/SampleFeature.cs",
])
def test_tech_source_location_rejected(vault, path):
    write(vault, path, "// sample")
    assert len(errors(vault, "S2")) == 1


def test_skill_source_condition_is_not_global_outside_domain(vault):
    write(vault, "meta/source/example.txt", "metadata")
    assert errors(vault, "S2") == []


def test_s3_relative_markdown_link(vault):
    write(vault, "domain/ood/note.md", "[仕様](../../meta/unity-spec.md)\n")
    assert errors(vault, "S3") == []


def test_s3_broken_link(vault):
    write(vault, "domain/ood/note.md", "[不存在](no-such-file.md)\n")
    assert len(errors(vault, "S3")) == 1


def test_s3_encoded_path_and_image(vault):
    (vault / "attachments").mkdir()
    (vault / "attachments/a b.png").write_bytes(b"test")
    write(vault, "domain/editor/test.md", "![image](../../attachments/a%20b.png)\n")
    assert errors(vault, "S3") == []


def test_s3_multiline_links(vault):
    write(vault, "domain/ood/test.md", "[仕様](\n../../meta/unity-spec.md\n)\n")
    assert errors(vault, "S3") == []


def test_s3_code_fence_inline_and_escaped_not_checked(vault):
    write(vault, "domain/ood/test.md", r'''
        ```markdown
        [missing](oops.md) [[Wikilink]]
        ```
        `[[InlineCode]]` and \[\[escaped\]\] and `[missing](oops.md)`
    ''')
    assert errors(vault, "S3") == []


def test_s3_wikilink_rejected(vault):
    write(vault, "domain/ood/test.md", "A [[My Note]] should not be used.\n")
    assert len(errors(vault, "S3")) == 1


def test_s3_vault_escape_rejected(vault):
    write(vault, "domain/test.md", "[bad](../../outside.md)\n")
    assert len(errors(vault, "S3")) == 1


def test_s3_fragment_warn_only(vault):
    write(vault, "domain/test.md", "[Spec](../meta/unity-spec.md#scope)\n")
    issues = validate(vault)
    assert not any(x.level == "ERROR" and x.rule == "S3" for x in issues)
    assert any(x.level == "WARN" and x.rule == "S3" for x in issues)


def test_s4_yaml_safe_load_rejects_python_tag(vault):
    write(vault, "domain/test.md", '''
        ---
        title: !!python/object/apply:os.system ["echo unsafe"]
        type: explanation
        status: draft
        ---
        # test
    ''')
    assert errors(vault, "S4")


def test_s4_yaml_duplicate_key(vault):
    write(vault, "domain/test.md", '''
        ---
        type: reference
        type: explanation
        status: draft
        ---
        # test
    ''')
    assert errors(vault, "S4")


def test_s4_missing_type_status(vault):
    write(vault, "domain/test.md", "# no frontmatter\n")
    assert errors(vault, "S4")


def test_s4_management_file_exempt(vault):
    write(vault, "meta/rollout-plan.md", "# no frontmatter\n")
    assert errors(vault, "S4") == []


def test_s4_template_placeholder_exempt(vault):
    write(vault, "meta/templates/reference.md", "# {{title}}\n")
    assert errors(vault, "S4") == []


def test_s4_status_enum(vault):
    write(vault, "domain/test.md", "---\ntype: explanation\nstatus: published\n---\n")
    assert errors(vault, "S4")


def test_s5_version_unquoted_number(vault):
    write(vault, "domain/test.md", "---\ntype: reference\nstatus: draft\nunity_versions: [6000.0]\n---\n")
    assert errors(vault, "S5")


def test_s5_version_single_quote_rejected(vault):
    write(vault, "domain/test.md", "---\ntype: reference\nstatus: draft\nunity_versions: ['6000.3']\n---\n")
    assert errors(vault, "S5")


def test_s5_release_double_quote_valid(vault):
    write(vault, "domain/version/6000.3/note.md", '''
        ---
        type: release_note
        status: draft
        release_line: "6000.3"
        release_stage: unknown
        ---
        # note
    ''')
    assert errors(vault) == []


@pytest.mark.parametrize("value", ['"6000.3.12f1"', '"6000.7.0b1"', '"6000.0.0x"', '"2019.3.0f11-Sunflower"'])
def test_s6_editor_version_valid(vault, value):
    write(vault, "domain/test.md", f'---\ntype: experiment\nstatus: draft\ntested_editor_versions: [{value}]\n---\n')
    assert errors(vault, "S6") == []


@pytest.mark.parametrize("value", ['"6000.3"', '6000.3.12f1', '"6000.3.12q1"', '"6000.3.12x1"'])
def test_s6_editor_version_invalid(vault, value):
    write(vault, "domain/test.md", f'---\ntype: experiment\nstatus: draft\ntested_editor_versions: [{value}]\n---\n')
    assert errors(vault, "S6")


def test_s7_release_folder_mismatch_and_type(vault):
    write(vault, "domain/version/6000.3/test.md", '''
        ---
        type: explanation
        status: draft
        release_line: "6000.2"
        release_stage: release
        source_checked: 2026-11-05
        ---
        # test
    ''')
    assert len(errors(vault, "S7")) == 2


@pytest.mark.parametrize("version_property", ['unity_versions: []', 'unity_versions: ["6000.3"]'])
def test_s7_generic_unity_versions_rejected(vault, version_property):
    write(vault, "domain/general.md", f"---\ntype: explanation\nstatus: draft\n{version_property}\n---\n")
    assert errors(vault, "S7")


def test_s7_generic_without_unity_versions_valid(vault):
    write(vault, "domain/general.md", "---\ntype: explanation\nstatus: draft\n---\n")
    assert errors(vault, "S7") == []


def test_s7_unity_versions_mixed(vault):
    write(vault, "domain/version/6000.3/test.md", '''
        ---
        type: migration
        status: draft
        release_line: "6000.3"
        release_stage: release
        unity_versions: ["6000.3"]
        ---
        # test
    ''')
    assert errors(vault, "S7")


def test_s8_release_stage_missing(vault):
    write(vault, "domain/version/6000.3/test.md", '''
        ---
        type: known_issue
        status: draft
        release_line: "6000.3"
        ---
        # test
    ''')
    assert errors(vault, "S8")


def test_s9_without_git_is_error(vault):
    shutil.rmtree(vault / ".git")
    assert errors(vault, "S9")


def test_s9_unborn_head_requires_precommit(vault):
    shutil.rmtree(vault / ".git")
    subprocess.run(["git", "init", "-q", "-b", "main", str(vault)], check=True)
    subprocess.run(["git", "-C", str(vault), "add", ".gitignore", ".obsidian/app.json", "README.md", "AGENTS.md", "home.md", "topics.md", "meta/unity-spec.md", ".github/workflows/check-vault.yml"], check=True)
    assert errors(vault, "S9")
    assert not [i for i in validate(vault, pre_commit=True) if i.level == "ERROR" and i.rule == "S9"]
    assert any(i.rule == "S9" and i.level == "WARN" for i in validate(vault, pre_commit=True))


def test_s9_required_file_not_tracked(vault):
    subprocess.run(["git", "-C", str(vault), "rm", "--cached", "-q", "README.md"], check=True)
    assert any("README.md" in i.path for i in errors(vault, "S9"))


def test_s9_required_file_is_staged_but_not_committed(vault):
    subprocess.run(["git", "-C", str(vault), "-c", "user.name=UnityKB Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "rm", "-q", ".obsidian/app.json"], check=True)
    subprocess.run(["git", "-C", str(vault), "-c", "user.name=UnityKB Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "remove tracked setup"], check=True)
    write(vault, ".obsidian/app.json", "{}\n")
    subprocess.run(["git", "-C", str(vault), "add", ".obsidian/app.json"], check=True)
    assert any("まだCommit" in i.detail for i in errors(vault, "S9"))


def test_s9_parent_git_root_is_error(vault):
    child = vault / "child"
    child.mkdir()
    for name in ("README.md", "AGENTS.md", "home.md", "topics.md"):
        (child / name).write_text("# note\n", encoding="utf-8")
    (child / "meta").mkdir()
    (child / "meta/unity-spec.md").write_text("---\ntype: standard\nstatus: reviewed\n---\n", encoding="utf-8")
    assert any("Git Root" in i.detail for i in validate(child) if i.rule == "S9")


def test_s9_missing_git_command_is_error(vault, monkeypatch):
    original_run = subprocess.run
    def fake_run(args, *pos, **kwargs):
        if args and args[0] == "git":
            raise FileNotFoundError("git")
        return original_run(args, *pos, **kwargs)
    monkeypatch.setattr(subprocess, "run", fake_run)
    assert any("Gitが見つかりません" in i.detail for i in errors(vault, "S9"))


def test_s9_forbidden_tracked_files(vault):
    write(vault, "temp/private.md", "secret\n")
    write(vault, ".obsidian/workspace.md", "tracked\n")
    subprocess.run(["git", "-C", str(vault), "add", "-f", "temp/private.md", ".obsidian/workspace.md"], check=True)
    assert len(errors(vault, "S9")) == 2


def test_s9_app_json_allowed(vault):
    write(vault, ".obsidian/app.json", "{}\n")
    subprocess.run(["git", "-C", str(vault), "add", ".obsidian/app.json"], check=True)
    assert errors(vault, "S9") == []


def test_s10_missing_origin_errors(vault):
    subprocess.run(["git", "-C", str(vault), "remote", "remove", "origin"], check=True)
    assert errors(vault, "S10")
    issues = validate(vault, pre_commit=True)
    assert any(issue.rule == "S10" and issue.level == "WARN" for issue in issues)


@pytest.mark.parametrize("bad", [
    "https://github.com.evil.example/DarumaPPAP/UnityKB.git",
    "http://github.com/DarumaPPAP/UnityKB.git",
    "https://github.com/Other/UnityKB.git",
    "https://github.com/DarumaPPAP/UnityKB-other.git",
    "https://github.com/DarumaPPAP/UnityKB.git/extra",
])
def test_s10_rejects_wrong_origin(vault, bad):
    subprocess.run(["git", "-C", str(vault), "remote", "set-url", "origin", bad], check=True)
    assert errors(vault, "S10")


@pytest.mark.parametrize("valid", [
    "https://github.com/DarumaPPAP/UnityKB.git",
    "https://github.com/DarumaPPAP/UnityKB",
    "git@github.com:DarumaPPAP/UnityKB.git",
    "ssh://git@github.com/DarumaPPAP/UnityKB.git",
])
def test_s10_accepts_github_urls(vault, valid):
    subprocess.run(["git", "-C", str(vault), "remote", "set-url", "origin", valid], check=True)
    assert errors(vault, "S10") == []
    assert parse_github_origin(valid).casefold() == GITHUB_REPO.casefold()


def fake_github_subprocess(vault, monkeypatch, *, private=True, branch="main", match=True):
    original = subprocess.run
    sha = original(["git", "-C", str(vault), "rev-parse", "main"], capture_output=True, text=True, check=True).stdout.strip()
    if not match:
        sha = "0" * 40
    def mocked(cmd, *args, **kwargs):
        if cmd[0] == "gh":
            return subprocess.CompletedProcess(cmd, 0, json.dumps({"nameWithOwner": GITHUB_REPO, "isPrivate": private, "defaultBranchRef": {"name": branch}}), "")
        if cmd[:3] == ["git", "-C", str(vault)] and "ls-remote" in cmd:
            return subprocess.CompletedProcess(cmd, 0, f"{sha}\trefs/heads/main\n", "")
        return original(cmd, *args, **kwargs)
    monkeypatch.setattr(subprocess, "run", mocked)


def test_s10_remote_verification_success(vault, monkeypatch):
    fake_github_subprocess(vault, monkeypatch)
    assert errors(vault, "S10") == []
    assert [i for i in validate(vault, verify_remote=True) if i.rule == "S10" and i.level == "ERROR"] == []


def test_s10_remote_verification_requires_private(vault, monkeypatch):
    fake_github_subprocess(vault, monkeypatch, private=False)
    assert any("Private" in i.detail for i in validate(vault, verify_remote=True) if i.rule == "S10")


def test_s10_remote_verification_branch_mismatch(vault, monkeypatch):
    fake_github_subprocess(vault, monkeypatch, branch="develop")
    assert any("Default Branch" in i.detail for i in validate(vault, verify_remote=True) if i.rule == "S10")


def test_s10_remote_verification_sha_mismatch(vault, monkeypatch):
    fake_github_subprocess(vault, monkeypatch, match=False)
    assert any("一致しません" in i.detail for i in validate(vault, verify_remote=True) if i.rule == "S10")


def test_s1_github_workflow_required(vault):
    (vault / ".github/workflows/check-vault.yml").unlink()
    assert errors(vault, "S1")
