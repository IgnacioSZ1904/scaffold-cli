"""Subcomando `list`: muestra las plantillas disponibles."""

import argparse

from scaffold import generator, ui


def register(subparsers: argparse._SubParsersAction) -> None:
    """Añade el subcomando `list` al parser principal."""
    parser = subparsers.add_parser("list", help="muestra las plantillas y extras disponibles")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Muestra una tabla con las plantillas y otra con los extras."""
    ui.show_templates(generator.list_templates())
    ui.console.print()
    ui.show_extras(generator.list_extras())
    return 0
