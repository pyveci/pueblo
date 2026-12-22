import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def github_api_authentication(monkeypatch):
    """
    Authenticate requests to the GitHub API, to avoid rate limiting.

    When `GITHUB_TOKEN` or `GH_TOKEN` is defined, propagate it as a bearer token
    for requests issued by fsspec's GitHub filesystem.
    """
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        return

    try:
        import fsspec.implementations.github as github
    except ImportError:
        return

    requests = github.requests

    class AuthenticatedRequests:
        @staticmethod
        def get(url, **kwargs):
            if url.startswith("https://api.github.com/"):
                headers = dict(kwargs.get("headers") or {})
                headers.setdefault("Authorization", f"Bearer {token}")
                kwargs["headers"] = headers
            return requests.get(url, **kwargs)

    monkeypatch.setattr(github, "requests", AuthenticatedRequests)


@pytest.fixture
def readme_file() -> Path:
    return Path(__file__).parent.parent / "README.md"


def get_readme_url(infix: str = "", scheme: str = "https:") -> str:
    return f"{scheme}//github.com/pyveci/pueblo/{infix}README.md"


@pytest.fixture
def readme_url_https_raw() -> str:
    return get_readme_url(infix="raw/main/")


@pytest.fixture
def readme_url_github_https_bare() -> str:
    return get_readme_url(scheme="github+https:")


@pytest.fixture
def readme_url_github_https_raw() -> str:
    return get_readme_url(infix="raw/main/", scheme="github+https:")


@pytest.fixture
def readme_url_github_https_blob() -> str:
    return get_readme_url(infix="blob/main/", scheme="github+https:")
