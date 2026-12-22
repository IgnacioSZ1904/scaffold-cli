"""Tests de los extras (--with): archivos que se añaden a una plantilla."""

from string import Template

import pytest

from scaffold import generator

ALL_EXTRAS = generator.available_extras()


def _paths(files):
    return {f.path.as_posix() for f in files}


def _extra_files(extra):
    """Recorre todos los archivos de un extra, para todas sus plantillas."""
    pending = [generator.EXTRAS / extra / t for t in generator.extra_info(extra).templates]
    while pending:
        item = pending.pop()
        if item.is_dir():
            pending.extend(item.iterdir())
        else:
            yield item


def test_available_extras():
    assert ALL_EXTRAS == ["ci", "docker"]


@pytest.mark.parametrize("extra", ALL_EXTRAS)
def test_every_extra_has_metadata_and_supported_templates(extra):
    info = generator.extra_info(extra)

    assert info.description
    assert info.templates
    assert set(info.templates) <= set(generator.available_templates())


@pytest.mark.parametrize("extra", ALL_EXTRAS)
def test_extra_only_uses_known_variables(extra):
    variables = generator.build_variables("mi-api")

    for item in _extra_files(extra):
        Template(item.name).substitute(variables)
        Template(item.read_text(encoding="utf-8")).substitute(variables)


def test_docker_adds_files_with_substituted_variables():
    planned = generator.plan("mi-api", "python-fastapi", ["docker"])
    files = {f.path.as_posix(): f.content for f in planned}

    assert {"Dockerfile", ".dockerignore"} <= set(files)
    assert "mi_api.main:app" in files["Dockerfile"]


def test_ci_adds_github_workflow():
    files = generator.plan("mi-api", "node-express", ["ci"])

    assert ".github/workflows/ci.yml" in _paths(files)


def test_extras_combine_and_keep_template_files():
    base = _paths(generator.plan("mi-api", "python-fastapi"))
    combined = _paths(generator.plan("mi-api", "python-fastapi", ["docker", "ci"]))

    assert base < combined
    assert combined - base == {"Dockerfile", ".dockerignore", ".github/workflows/ci.yml"}


def test_metadata_file_of_extra_is_not_copied():
    files = generator.plan("mi-api", "python-fastapi", ["docker"])

    assert generator.EXTRA_METADATA_FILE not in {f.path.name for f in files}


def test_unsupported_extra_is_skipped():
    assert not generator.supports("docker", "go")
    assert generator.plan("mi-api", "go", ["docker"]) == generator.plan("mi-api", "go")


def test_unknown_extra_raises():
    with pytest.raises(ValueError, match="no existe"):
        generator.plan("mi-api", "python", ["dokcer"])


def test_extra_cannot_overwrite_template_file(tmp_path, monkeypatch):
    # Extra falso que intenta crear un README.md, que ya trae la plantilla.
    folder = tmp_path / "malo" / "python"
    folder.mkdir(parents=True)
    (tmp_path / "malo" / generator.EXTRA_METADATA_FILE).write_text('description = "x"\n')
    (folder / "README.md").write_text("pisado\n", encoding="utf-8")
    monkeypatch.setattr(generator, "EXTRAS", tmp_path)

    with pytest.raises(ValueError, match="ya existe"):
        generator.plan("mi-api", "python", ["malo"])
