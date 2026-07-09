import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_install_rejects_unknown_skill(tmp_path):
    request = tmp_path / "install.json"
    catalog = tmp_path / "catalog.json"
    workspace = tmp_path / "workspace"
    write_json(request, {"skills": ["unknown-skill"]})
    write_json(catalog, {"skills": []})
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "install_skills.py"),
            "--request",
            str(request),
            "--catalog",
            str(catalog),
            "--workspace",
            str(workspace),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    result = json.loads(completed.stdout)
    assert result["ok"] is False
    assert result["error_code"] == "SKILL_NOT_IN_CATALOG"


def test_install_local_catalog_skill(tmp_path):
    source = tmp_path / "source" / "skills" / "sample-skill"
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text("---\nname: sample-skill\ndescription: Use when testing.\n---\n", encoding="utf-8")
    request = tmp_path / "install.json"
    catalog = tmp_path / "catalog.json"
    workspace = tmp_path / "workspace"
    write_json(request, {"skills": ["sample-skill"]})
    write_json(catalog, {"skills": [{"id": "sample-skill", "source": "local", "path": str(source)}]})
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "install_skills.py"),
            "--request",
            str(request),
            "--catalog",
            str(catalog),
            "--workspace",
            str(workspace),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    result = json.loads(completed.stdout)
    assert result["ok"] is True
    assert result["installed_skills"] == ["sample-skill"]
    assert (workspace / "skills" / "sample-skill" / "SKILL.md").is_file()


def test_install_warns_when_skill_missing_skill_md(tmp_path):
    source = tmp_path / "source" / "skills" / "broken-skill"
    source.mkdir(parents=True)
    request = tmp_path / "install.json"
    catalog = tmp_path / "catalog.json"
    workspace = tmp_path / "workspace"
    write_json(request, {"skills": ["broken-skill"]})
    write_json(catalog, {"skills": [{"id": "broken-skill", "source": "local", "path": str(source)}]})
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "install_skills.py"),
            "--request",
            str(request),
            "--catalog",
            str(catalog),
            "--workspace",
            str(workspace),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    result = json.loads(completed.stdout)
    assert result["ok"] is True
    assert result["installed_skills"] == []
    assert result["warnings"] == [{"code": "SKILL_INSTALL_FAILED", "skill": "broken-skill"}]
