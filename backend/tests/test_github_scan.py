"""Exercise scan boundaries, source evidence, and the public API contract."""

import json
import stat
from io import BytesIO
from zipfile import ZipFile, ZipInfo

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend import github_scan
from backend.main import create_app
from backend.settings import Settings

COMMIT = "a" * 40


@pytest.mark.parametrize("url", [
    "https://github.com.attacker.example/acme/app",
    "https://github.com@127.0.0.1/acme/app",
    "https://user@github.com/acme/app",
    "http://github.com/acme/app",
    "https://github.com/acme/..",
    "https://github.com/acme/%2e%2e",
    "https://github.com/acme/app/tree/main",
    "https://github.com/acme/app?token=example",
])
def test_only_public_github_repository_urls(url):
    with pytest.raises(github_scan.ScanError) as error:
        github_scan.repository_name(url)
    assert error.value.status == 422


def test_parsers_track_real_imports_and_evidence():
    result = github_scan.analyze_sources("acme/app", COMMIT, {
        "src/service/main.py": b"from . import db\nfrom service import utils\n",
        "src/service/db.py": b"from service.utils import example\n",
        "src/service/utils.py": b"example = 1",
        "frontend/entry.tsx": (
            b"// import './not-used'\n"
            b"const example = \"import './not-used'\";\n"
            b"import {\n  Page,\n} from './page.js';\n"
            b"export * from './lib';\n"
            b"const late = import('./later');\n"
            b"const legacy = require('./legacy.cjs');\n"
            b"const unresolvable = import(name);\n"
        ),
        "frontend/page.tsx": b"export const Page = <div />;",
        "frontend/lib/index.ts": b"export const a = 1;",
        "frontend/later.ts": b"",
        "frontend/legacy.cts": b"export const a = 1;",
        "frontend/not-used.ts": b"",
        "bad.py": b"def",
    })
    assert [(edge.provider, edge.consumer, edge.line) for edge in result.dependencies] == [
        ("frontend/later.ts", "frontend/entry.tsx", 7),
        ("frontend/legacy.cts", "frontend/entry.tsx", 8),
        ("frontend/lib/index.ts", "frontend/entry.tsx", 6),
        ("frontend/page.tsx", "frontend/entry.tsx", 5),
        ("src/service/db.py", "src/service/main.py", 1),
        ("src/service/utils.py", "src/service/db.py", 1),
        ("src/service/utils.py", "src/service/main.py", 2),
    ]
    assert result.unreadable_paths == ["bad.py"]
    assert len(result.files) == 10


def archive(entries):
    buf = BytesIO()
    with ZipFile(buf, "w") as zipped:
        for path, content in entries:
            zipped.writestr(path, content)
    return buf.getvalue()


def test_archive_skips_generated_files_symlinks_and_unsafe_paths(monkeypatch):
    symlink = ZipInfo("root/link.py")
    symlink.external_attr = stat.S_IFLNK << 16
    payload = archive([
        ("root/app.py", b""),
        ("root/dist/bundle.js", b""),
        ("root/../unsafe.py", b""),
        (symlink, b"/some/file"),
    ])
    assert github_scan.archive_sources(payload) == {"app.py": b""}
    monkeypatch.setattr(github_scan, "MAX_FILE_BYTES", 4)
    with pytest.raises(github_scan.ScanError) as error:
        github_scan.archive_sources(archive([("root/main.py", b"12345")]))
    assert error.value.status == 413


def test_api_scans_pinned_commit_without_database(monkeypatch):
    urls = []

    def get(url, max_bytes):
        assert max_bytes > 0
        urls.append(url)
        if len(urls) == 1:
            return json.dumps([{"sha": COMMIT}]).encode()
        return archive([("root/main.py", b"import helper"), ("root/helper.py", b"")])

    monkeypatch.setattr(github_scan, "download", get)
    settings = Settings(_env_file=None, database_url=SecretStr(""))
    with TestClient(create_app(settings)) as client:
        invalid = client.post("/api/v1/github/scan", json={"url": "https://example.org/acme/app"})
        assert invalid.status_code == 422
        response = client.post("/api/v1/github/scan", json={"url": "https://github.com/acme/app.git/"})
    assert response.status_code == 200
    assert response.json()["commit"] == COMMIT
    assert response.json()["dependencies"] == [{"provider": "helper.py", "consumer": "main.py", "line": 1}]
    assert urls == [
        "https://api.github.com/repos/acme/app/commits?per_page=1",
        f"https://codeload.github.com/acme/app/zip/{COMMIT}",
    ]


def test_bad_commit_is_rejected_before_archive_request(monkeypatch):
    urls = []

    def get(url, max_bytes):
        urls.append(url)
        return b'[{"sha": "../../bad"}]'

    monkeypatch.setattr(github_scan, "download", get)
    with pytest.raises(github_scan.ScanError) as error:
        github_scan.scan_github("https://github.com/acme/app")
    assert error.value.status == 502
    assert len(urls) == 1
