from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ductor-bot-builder" / "SKILL.md"


def text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_skill_mentions_required_scripts():
    content = text()
    for script in [
        "validate_request.py",
        "preflight.py",
        "telegram_get_me.py",
        "telegram_managed_bot_flow.py",
        "create_bot.py",
        "install_skills.py",
    ]:
        assert script in content


def test_skill_forbids_direct_side_effects():
    content = text()
    required_phrases = [
        "Do not directly edit agents.json",
        "Do not directly write target bot workspace files",
        "Do not manually install skills",
        "Do not modify Docker containers, images, or Dockerfiles",
        "Never print Telegram token values",
    ]
    for phrase in required_phrases:
        assert phrase in content


def test_skill_requires_json_intent():
    content = text()
    assert "Generate JSON intent" in content
    assert "bot_request.json" in content
