#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Entry point: launches the interactive CLI."""

from src.interfaces.cli import CLI


def main() -> None:
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
