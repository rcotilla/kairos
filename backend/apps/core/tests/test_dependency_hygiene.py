from pathlib import Path

REPO = Path(__file__).resolve().parents[4]


def _read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_root_requirements_single_source():
    lines = [line.strip() for line in _read("requirements.txt").splitlines() if line.strip()]
    assert "-r backend/requirements.txt" in lines


def test_templates_use_patched_bootstrap_assets():
    for rel in ("backend/templates/base.html", "backend/templates/base_panel.html"):
        text = _read(rel)
        assert "bootstrap@5.3.9/" in text, rel
        assert "bootstrap@5.3.0/" not in text, rel
    landing = _read("backend/templates/landing/index.html")
    assert "bootstrap-icons@1.13.2/" in landing
    assert "bootstrap-icons@1.11.3/" not in landing


def test_docs_have_no_vulnerable_django_pin():
    for rel in ("README.md", "docs/ARQUITECTURA.md", "docs/ROADMAP.md"):
        text = _read(rel)
        assert "Django 5.1" not in text, rel
        assert "Django==5.1" not in text, rel
