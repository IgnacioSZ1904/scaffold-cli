FROM python:3.14-slim

WORKDIR /app

# Primero solo lo necesario para instalar: Docker reutiliza esta capa
# mientras no cambien las dependencias.
COPY pyproject.toml README.md ./
COPY src ./src
RUN python -m pip install --no-cache-dir .

# No ejecutar la aplicación como root dentro del contenedor.
RUN useradd --create-home app
USER app

EXPOSE 8000
CMD ["uvicorn", "$package_name.main:app", "--host", "0.0.0.0", "--port", "8000"]
