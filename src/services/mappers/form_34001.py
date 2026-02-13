# -*- coding: utf-8 -*-
"""
Field mapper for tax form 34001.
Translates an Excel row dict into PDF field names understood by 34001_.pdf.
"""
from __future__ import annotations

from typing import Any

from src.config.constants import (
    COL_34001_BIRTH_DATE,
    COL_34001_BIRTH_PLACE,
    COL_34001_DOC_DEPT_CODE,
    COL_34001_DOC_ISSUE_DATE,
    COL_34001_DOC_ISSUED_BY,
    COL_34001_DOC_SERIES_NUMBER,
    COL_34001_DOC_TYPE,
    COL_34001_REASON,
    COL_EMAIL,
    COL_FIRST_NAME,
    COL_INN_INDIVIDUAL,
    COL_INN_LEGAL,
    COL_LAST_NAME,
    COL_MIDDLE_NAME,
    COL_OGRN,
    COL_PHONE,
    REQUIRED_COLUMNS_34001,
    TEXT_FIELD_LINE_LENGTH,
)
from src.domain.interfaces import IFieldMapper
from src.domain.models import FormFieldData
from src.infrastructure.text_utils import clean_text_for_pdf, safe_slice


class Form34001Mapper(IFieldMapper):
    """Maps an Excel row to PDF form fields for form **34001**."""

    def get_required_columns(self) -> tuple[str, ...]:
        return REQUIRED_COLUMNS_34001

    def map_row(self, row: dict[str, Any]) -> FormFieldData:
        cell = self._cell
        limit = TEXT_FIELD_LINE_LENGTH
        f: dict[str, str] = {}

        f["Text3"] = cell(row, COL_OGRN)
        f["Text4"] = cell(row, COL_INN_LEGAL)
        f["Text1.0"] = cell(row, COL_34001_REASON)

        # Full name
        f["Text7.0"] = cell(row, COL_LAST_NAME)
        f["Text7.1"] = cell(row, COL_FIRST_NAME)
        f["Text7.2"] = cell(row, COL_MIDDLE_NAME)
        f["Text8"] = cell(row, COL_INN_INDIVIDUAL)

        # Birth date  (DD.MM.YYYY -> three fields)
        date_parts = cell(row, COL_34001_BIRTH_DATE).split(".")
        for idx, key in enumerate(("Text9.0.1.0", "Text9.1.1.0", "Text9.2.1.0")):
            f[key] = date_parts[idx] if idx < len(date_parts) else ""

        # Birth place (multi-line, 40 chars each)
        place = cell(row, COL_34001_BIRTH_PLACE)
        f["Text10.0"] = safe_slice(place, 0, limit)
        f["Text10.1"] = safe_slice(place, limit, limit * 2)

        # Document
        f["Text11"] = cell(row, COL_34001_DOC_TYPE)
        f["Text12"] = cell(row, COL_34001_DOC_SERIES_NUMBER)

        # Issue date
        issue_parts = cell(row, COL_34001_DOC_ISSUE_DATE).split(".")
        for idx, key in enumerate(("Text13.0", "Text13.1", "Text13.2")):
            f[key] = issue_parts[idx] if idx < len(issue_parts) else ""

        # Issued by (multi-line)
        issued_by = cell(row, COL_34001_DOC_ISSUED_BY)
        f["Text17.1"] = safe_slice(issued_by, 0, limit)
        f["Text17.2"] = safe_slice(issued_by, limit, limit * 2)
        f["Text17.3"] = safe_slice(issued_by, limit * 2, limit * 3)

        # Department code  (XXX-XXX)
        code_parts = cell(row, COL_34001_DOC_DEPT_CODE).split("-")
        f["Text18.0"] = code_parts[0] if code_parts else ""
        f["Text18.1"] = code_parts[1] if len(code_parts) > 1 else ""

        f["Text19"] = cell(row, COL_PHONE)
        f["Text20"] = cell(row, COL_EMAIL)

        return FormFieldData(fields=f)

    # -- helpers --------------------------------------------------------------

    @staticmethod
    def _cell(row: dict[str, Any], key: str) -> str:
        return clean_text_for_pdf(row.get(key, ""))
