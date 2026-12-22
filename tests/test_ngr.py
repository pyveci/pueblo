import sys
from functools import lru_cache
from pathlib import Path

import pytest
from click.testing import CliRunner

import pueblo.ngr.cli
from pueblo.ngr.core import NextGenerationRunner
from pueblo.ngr.model import ItemType
from pueblo.util.fs import list_directories, relative_to

PROGRAM_NAME = "ngr"

HERE = Path(__file__).parent


@pytest.mark.ngr
def test_ngr_version():
    """
    Invoke `ngr --version`.
    """
    runner = CliRunner()

    result = runner.invoke(
        pueblo.ngr.cli,  # ty: ignore[invalid-argument-type]
        args="--version",
        catch_exceptions=False,
        prog_name=PROGRAM_NAME,
    )
    assert result.exit_code == 0


@lru_cache
def list_target_samples(path: Path):
    """
    Enumerate all example test directories, each is a minimal `ngr test` target.
    """
    samples = relative_to(list_directories(path, "ngr/*"), path)
    return [sample for sample in samples if ".pytest_cache" not in str(sample)]


@pytest.mark.ngr
@pytest.mark.parametrize("sample", list_target_samples(HERE), ids=map(str, list_target_samples(HERE)))
@pytest.mark.skipif(sys.version_info < (3, 9), reason="requires Python 3.9 or higher")
def test_ngr_sample(sample: Path):
    """
    Invoke minimal `ngr test` target.
    """
    runner = CliRunner()

    result = runner.invoke(
        pueblo.ngr.cli,  # ty: ignore[invalid-argument-type]
        args=f"test tests/{sample}",
        catch_exceptions=False,
        prog_name=PROGRAM_NAME,
    )
    assert result.exit_code == 0


def test_ngr_make():
    """
    Invoke minimal `ngr test` target.
    """
    runner = CliRunner()

    result = runner.invoke(
        pueblo.ngr.cli,  # ty: ignore[invalid-argument-type]
        args="test tests/ngr/make",
        catch_exceptions=False,
        prog_name=PROGRAM_NAME,
    )
    assert result.exit_code == 0


@pytest.mark.ngr
def test_ngr_identify_plain_python_files(tmp_path):
    """
    Plain Python files alone must not classify a directory as a Python project.
    """
    (tmp_path / "client_dbapi.py").write_text("print('Hello, world.')\n")
    with pytest.raises(NotImplementedError, match="Unable to identify invocation target"):
        NextGenerationRunner(thing=tmp_path, options={"dotnet_version": "net8.0"})


@pytest.mark.ngr
def test_ngr_identify_prefers_shell_over_python(tmp_path):
    """
    A shell test runner takes precedence over plain Python files and requirements.
    """
    (tmp_path / "client_dbapi.py").write_text("print('Hello, world.')\n")
    (tmp_path / "requirements.txt").write_text("urllib3<3\n")
    (tmp_path / "test.sh").write_text("#!/bin/sh\nexit 0\n")

    ngr = NextGenerationRunner(thing=tmp_path, options={"dotnet_version": "net8.0"})
    assert ngr.type == ItemType.SHELL


@pytest.mark.ngr
def test_ngr_identify_prefers_make_over_python(tmp_path):
    """
    A Makefile takes precedence over plain Python files.
    """
    (tmp_path / "client_dbapi.py").write_text("print('Hello, world.')\n")
    (tmp_path / "Makefile").write_text("test:\n\t@true\n")

    ngr = NextGenerationRunner(thing=tmp_path, options={"dotnet_version": "net8.0"})
    assert ngr.type == ItemType.MAKE
