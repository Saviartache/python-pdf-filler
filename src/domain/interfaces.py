# -*- coding: utf-8 -*-
"""
Abstract interfaces (ports) for Dependency Inversion.
High-level services depend on these ABCs, not on concrete implementations.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from .models import FormFieldData


class IExcelReader(ABC):
    """Reads structured data from an Excel file."""

    @abstractmethod
    def read(self, path: Path) -> list[dict[str, Any]]:
        """Return a list of row-dictionaries (column -> value)."""
        ...


class IFieldMapper(ABC):
    """Maps a single Excel row to PDF form field data."""

    @abstractmethod
    def map_row(self, row: dict[str, Any]) -> FormFieldData:
        """Convert one row dict into a FormFieldData ready for PDF writing."""
        ...

    @abstractmethod
    def get_required_columns(self) -> tuple[str, ...]:
        """Return the column names that must be present in the source Excel."""
        ...


class IPdfFormWriter(ABC):
    """Fills a PDF template with field data and persists the result."""

    @abstractmethod
    def fill_and_save(
        self,
        template_path: Path,
        output_path: Path,
        form_data: FormFieldData,
    ) -> None:
        """Fill *template_path*, write result to *output_path*."""
        ...
