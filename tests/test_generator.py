"""Tests de la lógica de generación (sin pasar por la línea de comandos)."""

from pathlib import Path
from string import Template

import pytest

from scaffold import generator


def test_python_template_is_available():
    assert "python" in generator.available_templates()


def test_build_variables_converts_dashes_to_underscores():
    variables = generator.build_variables("mi-api")

    assert variables["project_name"] == "mi-api"
    assert variables["package_name"] == "mi_api"
    assert variables["year"].isdigit()


def test_generate_creates_expected_files(tmp_path):
    destination = tmp_path / "mi-api"

    generator.generate("mi-api", "python", destination)

    assert (destination / "README.md").is_file()
    assert (destination / "pyproject.toml").is_file()
    assert (destination / ".gitignore").is_file()
    assert (destination / "src" / "mi_api" / "__init__.py").is_file()


def test_generate_substitutes_variables_in_content(tmp_path):
    destination = tmp_path / "mi-api"

    generator.generate("mi-api", "python", destination)

    assert "# mi-api" in (destination / "README.md").read_text(encoding="utf-8")
    assert 'name = "mi-api"' in (destination / "pyproject.toml").read_text(encoding="utf-8")


ALL_TEMPLATES = generator.available_templates()


def _template_files(template):
    """Recorre todos los archivos de una plantilla (dentro del paquete)."""
    pending = [generator.TEMPLATES / template]
    while pending:
        item = pending.pop()
        if item.is_dir():
            pending.extend(item.iterdir())
        else:
            yield item


@pytest.mark.parametrize("template", ALL_TEMPLATES)
def test_template_only_uses_known_variables(template):
    """Detecta variables mal escritas: substitute() (estricto) lanza KeyError.

    Un `$` literal en una plantilla debe escribirse como `$$`.
    """
    variables = generator.build_variables("mi-api")

    for item in _template_files(template):
        Template(item.name).substitute(variables)
        Template(item.read_text(encoding="utf-8")).substitute(variables)


@pytest.mark.parametrize("template", ALL_TEMPLATES)
def test_every_template_generates_readme_and_gitignore(tmp_path, template):
    destination = tmp_path / "mi-api"

    generator.generate("mi-api", template, destination)

    assert (destination / "README.md").is_file()
    assert (destination / ".gitignore").is_file()
    assert "# mi-api" in (destination / "README.md").read_text(encoding="utf-8")


def test_generate_fails_if_destination_exists(tmp_path):
    destination = tmp_path / "mi-api"
    destination.mkdir()

    with pytest.raises(FileExistsError):
        generator.generate("mi-api", "python", destination)


def test_generate_fails_with_unknown_template(tmp_path):
    destination = tmp_path / "mi-api"

    with pytest.raises(ValueError, match="no existe"):
        generator.generate("mi-api", "rust", destination)

    assert not destination.exists()


@pytest.mark.parametrize("template", ALL_TEMPLATES)
def test_every_template_has_metadata(template):
    info = generator.template_info(template)

    assert info.name == template
    assert info.description
    assert info.language


def test_list_templates_returns_all_sorted():
    names = [info.name for info in generator.list_templates()]

    assert names == sorted(names)
    assert "python" in names


def test_metadata_file_is_not_copied(tmp_path):
    destination = tmp_path / "mi-api"

    generator.generate("mi-api", "python", destination)

    assert not (destination / generator.METADATA_FILE).exists()


def test_plan_does_not_touch_disk(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    generator.plan("mi-api", "python")

    assert list(tmp_path.iterdir()) == []


def test_plan_returns_relative_paths_with_substituted_content():
    files = {f.path.as_posix(): f.content for f in generator.plan("mi-api", "python")}

    assert set(files) == {
        ".gitignore",
        "README.md",
        "pyproject.toml",
        "src/mi_api/__init__.py",
        "tests/test_version.py",
    }
    assert "# mi-api" in files["README.md"]


def test_write_fails_if_destination_exists(tmp_path):
    files = generator.plan("mi-api", "python")
    tmp_path.joinpath("mi-api").mkdir()

    with pytest.raises(FileExistsError):
        generator.write(files, tmp_path / "mi-api")


@pytest.mark.parametrize("name", ["mi-api", "MiApi", "api_2"])
def test_validate_name_accepts_valid_names(name):
    assert generator.validate_name(name) is None


@pytest.mark.parametrize("name", ["", "mi api", "2api", "-api", "api/x", "ñandú"])
def test_validate_name_rejects_invalid_names(name):
    assert generator.validate_name(name) is not None


def test_collect_skips_python_bytecode(tmp_path):
    # pip compila los .py de las plantillas al instalar: el bytecode no es UTF-8
    tmp_path.joinpath("main.py").write_text("x = 1\n", encoding="utf-8")
    cache = tmp_path / "__pycache__"
    cache.mkdir()
    cache.joinpath("main.cpython-314.pyc").write_bytes(b"\xf3\r\r\n\xe3\x00")
    tmp_path.joinpath("old.pyc").write_bytes(b"\xe3\x00")

    files = []
    generator._collect(tmp_path, Path(), {}, files)

    assert [f.path.as_posix() for f in files] == ["main.py"]
