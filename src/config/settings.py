# -*- coding: utf-8 -*-
"""
Application settings loaded from environment variables via python-dotenv.
Provides a single Settings dataclass that centralizes all configurable parameters.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from .constants import (
    DEFAULT_DATA_DIR,
    DEFAULT_EXCEL_NAME,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_OUTPUT_PREFIX_34001,
    DEFAULT_OUTPUT_PREFIX_34002,
    DEFAULT_PDF_TEMPLATE_34001,
    DEFAULT_PDF_TEMPLATE_34002,
)


def _load_env() -> None:
    """Load .env file from the project root."""
    env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(env_path)


_load_env()


@dataclass(frozen=True)
class Settings:
    """Immutable application settings populated from environment or defaults."""

    base_dir: Path = field(
        default_factory=lambda: Path(
            os.getenv("BASE_DIR", str(Path.cwd()))
        ).resolve()
    )
    data_dir: str = field(
        default_factory=lambda: os.getenv("DATA_DIR", DEFAULT_DATA_DIR)
    )
    excel_name: str = field(
        default_factory=lambda: os.getenv("EXCEL_FILE_NAME", DEFAULT_EXCEL_NAME)
    )
    output_dir: str = field(
        default_factory=lambda: os.getenv("OUTPUT_DIR", DEFAULT_OUTPUT_DIR)
    )
    pdf_template_34001: str = field(
        default_factory=lambda: os.getenv(
            "PDF_TEMPLATE_34001", DEFAULT_PDF_TEMPLATE_34001
        )
    )
    pdf_template_34002: str = field(
        default_factory=lambda: os.getenv(
            "PDF_TEMPLATE_34002", DEFAULT_PDF_TEMPLATE_34002
        )
    )
    output_prefix_34001: str = field(
        default_factory=lambda: os.getenv(
            "OUTPUT_PREFIX_34001", DEFAULT_OUTPUT_PREFIX_34001
        )
    )
    output_prefix_34002: str = field(
        default_factory=lambda: os.getenv(
            "OUTPUT_PREFIX_34002", DEFAULT_OUTPUT_PREFIX_34002
        )
    )
    log_level: str = field(
        default_factory=lambda: os.getenv("LOG_LEVEL", "INFO")
    )

    # -- Derived paths (computed properties) ----------------------------------

    @property
    def data_path(self) -> Path:
        """Absolute path to the data directory."""
        return self.base_dir / self.data_dir

    @property
    def excel_path(self) -> Path:
        """Absolute path to the Excel source file."""
        return self.base_dir / self.excel_name

    @property
    def output_path(self) -> Path:
        """Absolute path to the output directory."""
        return self.base_dir / self.output_dir

    @property
    def template_34001_path(self) -> Path:
        """Absolute path to the 34001 PDF template."""
        return self.data_path / self.pdf_template_34001

    @property
    def template_34002_path(self) -> Path:
        """Absolute path to the 34002 PDF template."""
        return self.data_path / self.pdf_template_34002


def get_settings(**overrides: str) -> Settings:
    """Create a Settings instance with optional field overrides."""
    filtered = {k: v for k, v in overrides.items() if v is not None}
    return Settings(**filtered)
