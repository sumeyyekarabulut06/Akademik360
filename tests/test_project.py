
from pathlib import Path

from src.app import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_required_project_files_exist():
    """Teslim için gerekli temel proje dosyaları mevcut olmalı."""
    required_files = [
        "src/app.py",
        "src/config.py",
        "requirements.txt",
        ".env.example",
        "README.md",
    ]

    for filename in required_files:
        assert (PROJECT_ROOT / filename).is_file(), (
            f"Gerekli dosya bulunamadı: {filename}"
        )


def test_required_directories_exist():
    """Proje kaynak ve test klasörlerini içermeli."""
    assert (PROJECT_ROOT / "tests").is_dir()
    assert (PROJECT_ROOT / "templates").is_dir()
    assert (PROJECT_ROOT / "static").is_dir()


def test_health_endpoint():
    """Sağlık kontrolü başarılı yanıt vermeli."""
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret-key"
    client = app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_homepage_loads():
    """Ana sayfa başarıyla açılmalı."""
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret-key"
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
