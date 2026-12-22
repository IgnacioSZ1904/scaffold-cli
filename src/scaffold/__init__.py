"""scaffold: genera el esqueleto de un proyecto a partir de plantillas."""

from importlib.metadata import PackageNotFoundError, version

try:
    # La versión vive en los metadatos del paquete instalado (la pone setuptools-scm).
    __version__ = version("scaffold-forge")
except PackageNotFoundError:  # ejecutado sin instalar (p. ej. desde el código fuente)
    __version__ = "0.0.0+desconocida"
