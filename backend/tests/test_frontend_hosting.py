"""With STATIC_DIR set, one service serves both the built website and the API."""
import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def site(app_settings, monkeypatch, tmp_path):
    """A client for an app that hosts a tiny fake frontend build."""
    from app.config import get_settings
    from app.main import create_app

    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<div id=root>the app</div>")
    (dist / "assets" / "app.js").write_text("console.log('app')")
    (tmp_path / "secret.txt").write_text("outside the build")
    monkeypatch.setenv("STATIC_DIR", str(dist))
    get_settings.cache_clear()
    return TestClient(create_app())


@pytest.mark.parametrize("path", ["/", "/bookings", "/events/3"])
def test_app_routes_serve_the_page_so_reload_works(site, path):
    response = site.get(path)

    assert response.status_code == 200
    assert "the app" in response.text


def test_built_files_are_served(site):
    assert "console.log" in site.get("/assets/app.js").text


def test_missing_built_file_is_not_answered_with_the_page(site):
    assert site.get("/assets/old-build.js").status_code == 404


def test_api_still_answers_and_unknown_api_paths_stay_json_404(site):
    assert site.get("/api/health").json() == {"status": "ok"}
    missing = site.get("/api/nope")
    assert (missing.status_code, missing.json()) == (404, {"detail": "Not Found"})


@pytest.mark.parametrize("path", ["/..%2Fsecret.txt", "/%2E%2E/secret.txt", "/assets/..%2F..%2Fsecret.txt"])
def test_files_outside_the_build_are_never_served(site, path):
    assert "outside the build" not in site.get(path).text


def test_without_static_dir_only_the_api_is_served(client):
    assert client.get("/").status_code == 404
