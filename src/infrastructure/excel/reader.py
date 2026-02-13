# -*- coding: utf-8 -*-
"""
Concrete Excel reader built on top of *pandas + openpyxl*.
Implements ``IExcelReader`` from the domain layer.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.domain.exceptions import ExcelError, ValidationError
from src.domain.interfaces import IExcelReader


class ExcelReader(IExcelReader):
    """Reads the first sheet of an ``.xlsx`` file into row dictionaries."""

    def read(self, path: Path) -> list[dict[str, Any]]:
        path = Path(path)

        if not path.exists():
            raise ValidationError(f"Excel file not found: {path}")
        if not path.is_file():
            raise ValidationError(f"Path is not a file: {path}")

        try:
            df = pd.read_excel(path, sheet_name=0, dtype=str, engine="openpyxl")
        except Exception as e:
            raise ExcelError(f"Failed to read Excel: {path}") from e

        if df.empty:
            raise ValidationError("Excel table is empty (no rows).")

        df = df.fillna("")
        return df.to_dict(orient="records")
