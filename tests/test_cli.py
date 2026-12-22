"""Tests de la línea de comandos: llaman a main() con argumentos simulados."""

import pytest

from scaffold import __version__
from scaffold.cli import main


def test_version_prints_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])

    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_no_command_shows_help(capsys):
    assert main([]) == 0
    assert "usage: scaffold" in capsys.readouterr().out


def test_new_creates_project_in_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api"]) == 0
    assert (tmp_path / "mi-api" / "README.md").is_file()


def test_new_shows_summary_with_next_steps(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api"]) == 0

    output = capsys.readouterr().out
    assert "Siguientes pasos" in output
    assert "cd mi-api" in output


def test_new_returns_error_if_folder_exists(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mi-api").mkdir()

    assert main(["new", "mi-api"]) == 1
    assert "ya existe" in capsys.readouterr().err


def test_new_returns_error_with_unknown_template(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api", "-t", "rust"]) == 1
    assert "no existe" in capsys.readouterr().err


def test_list_shows_templates_with_description(capsys):
    assert main(["list"]) == 0

    output = capsys.readouterr().out
    assert "python-fastapi" in output
    assert "FastAPI" in output


def test_new_with_output_creates_project_there(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output = tmp_path / "proyectos" / "nuevos"

    assert main(["new", "mi-api", "-o", str(output)]) == 0
    assert (output / "mi-api" / "README.md").is_file()
    assert not (tmp_path / "mi-api").exists()


def test_new_with_output_pointing_to_file_fails(tmp_path, capsys):
    file = tmp_path / "archivo.txt"
    file.write_text("hola", encoding="utf-8")

    assert main(["new", "mi-api", "-o", str(file)]) == 1
    assert "es un archivo" in capsys.readouterr().err


def test_new_dry_run_lists_files_and_creates_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api", "--dry-run"]) == 0

    output = capsys.readouterr().out
    assert "[dry-run]" in output
    assert "mi_api/" in output  # carpeta en el árbol
    assert "__init__.py" in output
    assert list(tmp_path.iterdir()) == []


def test_new_dry_run_warns_if_folder_exists(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mi-api").mkdir()

    assert main(["new", "mi-api", "--dry-run"]) == 0
    assert "ya existe" in capsys.readouterr().err


def test_new_with_extras_creates_their_files(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api", "-t", "python-fastapi", "--with", "docker,ci"]) == 0

    project = tmp_path / "mi-api"
    assert (project / "Dockerfile").is_file()
    assert (project / ".github" / "workflows" / "ci.yml").is_file()
    assert "docker, ci" in capsys.readouterr().out


def test_with_can_be_repeated_and_ignores_duplicates(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    args = ["new", "mi-api", "-t", "node-express", "--with", "docker", "--with", "ci,docker"]
    assert main(args) == 0

    assert (tmp_path / "mi-api" / "Dockerfile").is_file()
    assert "docker, ci" in capsys.readouterr().out


def test_unsupported_extra_warns_and_creates_project_without_it(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api", "-t", "go", "--with", "docker"]) == 0

    assert "no admite el extra 'docker'" in capsys.readouterr().err
    assert (tmp_path / "mi-api" / "go.mod").is_file()
    assert not (tmp_path / "mi-api" / "Dockerfile").exists()


def test_unknown_extra_fails_and_creates_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api", "--with", "dokcer"]) == 1

    assert "el extra 'dokcer' no existe" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_dry_run_shows_extras_files(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "mi-api", "-t", "python-fastapi", "--with", "docker", "--dry-run"]) == 0

    output = capsys.readouterr().out
    assert "Extras: docker" in output
    assert "Dockerfile" in output
    assert list(tmp_path.iterdir()) == []


def test_list_shows_extras(capsys):
    assert main(["list"]) == 0

    output = capsys.readouterr().out
    assert "Extras (--with)" in output
    assert "docker" in output
