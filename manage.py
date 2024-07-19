# -*- coding: utf-8 -*-

import sys

import typer

from app.core.commands.load import app as load_commands

app = typer.Typer()

app.add_typer(load_commands, name='data')

if __name__ == '__main__':
    sys.exit(app())  # pragma: no cover
