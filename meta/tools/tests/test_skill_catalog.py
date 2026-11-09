"""UnityKBのAgent Skillsカタログの実ファイル・契約を回帰検査する。"""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "meta/tools"))
from check_vault import check_skill_manifest  # noqa: E402

SKILL_NAMES = (
    "unitydb-tech-source",
    "unitydb-entry",
    "unitydb-evidence-review",
    "unitydb-overlapping-check",
    "unitydb-release-diff",
    "unitydb-result-record",
)


@pytest.mark.parametrize("skill_name", SKILL_NAMES)
def test_registered_skill_manifest_and_boundaries(skill_name):
    path = ROOT / ".agents" / "skills" / skill_name / "SKILL.md"
    assert path.is_file()
    contents = path.read_text(encoding="utf-8")
    findings = []
    check_skill_manifest(path, ROOT, contents, findings)
    assert not [f for f in findings if f.level == "ERROR"]
    assert "## 完了報告" in contents
    if skill_name != "unitydb-tech-source":
        assert "## 適用範囲" in contents
        assert "## 入力" in contents


def test_skill_catalog_names_and_links():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    for name in SKILL_NAMES:
        link = f".agents/skills/{name}/SKILL.md"
        assert link in readme
        assert link in agents
    assert not (ROOT / ".agents/skills/unitydb-tech-source-import/SKILL.md").exists()


def test_skill_roles_remain_distinct():
    entry = (ROOT / ".agents/skills/unitydb-entry/SKILL.md").read_text(encoding="utf-8")
    evidence = (ROOT / ".agents/skills/unitydb-evidence-review/SKILL.md").read_text(encoding="utf-8")
    overlap = (ROOT / ".agents/skills/unitydb-overlapping-check/SKILL.md").read_text(encoding="utf-8")
    release = (ROOT / ".agents/skills/unitydb-release-diff/SKILL.md").read_text(encoding="utf-8")
    result = (ROOT / ".agents/skills/unitydb-result-record/SKILL.md").read_text(encoding="utf-8")
    assert "## 効果" in (ROOT / "meta/templates/explanation.md").read_text(encoding="utf-8")
    assert "`unitydb-tech-source`" in entry
    assert "読み取り専用" in evidence
    assert "重複" in overlap and "矛盾" in overlap
    assert "domain/version/" in release and "Package" in release
    assert "測定値が渡されない場合" in result and "type: experiment" in result
