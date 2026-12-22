"""Subcomando `new`: crea un proyecto nuevo a partir de una plantilla."""

import argparse
import sys
from pathlib import Path

from scaffold import generator, git, prompts, ui


def register(subparsers: argparse._SubParsersAction) -> None:
    """Añade el subcomando `new` y sus argumentos al parser principal."""
    parser = subparsers.add_parser("new", help="crea un proyecto nuevo")
    parser.add_argument(
        "name",
        nargs="?",
        help="nombre del proyecto; si no se indica, se pregunta (modo interactivo)",
    )
    parser.add_argument(
        "--template",
        "-t",
        help=f"plantilla a usar (por defecto: {generator.DEFAULT_TEMPLATE})",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        help="carpeta donde crear el proyecto (por defecto: la carpeta actual)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="muestra qué archivos se crearían, sin crear nada",
    )
    parser.add_argument(
        "--with",
        dest="extras",
        type=_parse_extras,
        action="extend",  # permite --with docker,ci y también --with docker --with ci
        metavar="EXTRAS",
        help="extras separados por comas, p. ej. docker,ci (ver `scaffold list`)",
    )
    parser.add_argument(
        "--git",
        action="store_true",
        help="inicializa un repositorio git y hace el primer commit",
    )
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Traduce los argumentos a una llamada al generador."""
    if args.name is None:
        if not sys.stdin.isatty():
            ui.error("falta el nombre del proyecto")
            return 2
        try:
            _ask_missing(args)
        except prompts.Cancelled:
            ui.warning("cancelado por el usuario")
            return 1

    error = generator.validate_name(args.name)
    if error:
        ui.error(error)
        return 1
    template = args.template or generator.DEFAULT_TEMPLATE
    output = args.output or Path(".")

    if output.is_file():
        ui.error(f"'{output}' es un archivo, no una carpeta")
        return 1

    destination = (output / args.name).resolve()
    # dict.fromkeys quita repetidos (--with docker,docker) sin perder el orden
    extras = list(dict.fromkeys(args.extras or []))
    try:
        files = generator.plan(args.name, template, extras)
        # plan() ya ha comprobado que los extras existen; aquí se avisa de los
        # que esta plantilla no admite (plan los omite).
        applied = []
        for extra in extras:
            if generator.supports(extra, template):
                applied.append(extra)
            else:
                ui.warning(f"la plantilla '{template}' no admite el extra '{extra}': se omite")
        if args.dry_run:
            ui.show_plan(files, destination, with_git=args.git, extras=applied)
            return 0
        generator.write(files, destination)
    except (FileExistsError, ValueError) as error:
        ui.error(str(error))
        return 1

    if args.git:
        try:
            git.init_repo(destination)
        except git.GitError as error:
            ui.success(f"Proyecto '{args.name}' creado en {destination}")
            ui.warning(f"el proyecto se creó, pero {error}")
            return 1

    ui.show_summary(args.name, template, destination, with_git=args.git, extras=applied)
    return 0


def _ask_missing(args: argparse.Namespace) -> None:
    """Modo interactivo: pregunta lo que no se pasó por la línea de comandos."""
    args.name = prompts.ask_name()
    if args.template is None:
        args.template = prompts.ask_template(
            generator.list_templates(), default=generator.DEFAULT_TEMPLATE
        )
    if args.extras is None:
        supported = [e for e in generator.list_extras() if args.template in e.templates]
        if supported:  # no se pregunta si la plantilla no admite ningún extra
            args.extras = prompts.ask_extras(supported)
    if args.output is None:
        args.output = prompts.ask_output()
    if not args.git:
        args.git = prompts.ask_git()


def _parse_extras(text: str) -> list[str]:
    """Convierte "docker, ci" en ["docker", "ci"] (argparse lo llama con cada --with)."""
    return [extra.strip() for extra in text.split(",") if extra.strip()]
