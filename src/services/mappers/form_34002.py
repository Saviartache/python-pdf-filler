# -*- coding: utf-8 -*-
"""
Field mapper for tax form 34002.
Translates an Excel row dict into PDF field names understood by 34002_.pdf.
Pages kept: 1, 2, 7, 8, 9  (indices 0, 1, 6, 7, 8).
"""
from __future__ import annotations

from typing import Any

from src.config.constants import (
    COL_34002_APPLICANT_BIRTH_DATE,
    COL_34002_APPLICANT_BIRTH_PLACE,
    COL_34002_APPLICANT_FIRST_NAME,
    COL_34002_APPLICANT_INN,
    COL_34002_APPLICANT_LAST_NAME,
    COL_34002_APPLICANT_MIDDLE_NAME,
    COL_34002_APPLICANT_TYPE,
    COL_34002_CIRCUMSTANCES,
    COL_34002_DOC_CODE,
    COL_34002_DOC_DEPT_CODE,
    COL_34002_DOC_ISSUE_DATE,
    COL_34002_DOC_ISSUED_BY,
    COL_34002_DOC_SERIES_NUMBER,
    COL_34002_DOC_TYPE,
    COL_34002_FULL_NAME_ORG,
    COL_34002_INTERESTED_INN,
    COL_34002_INTERESTED_OGRN,
    COL_34002_METHOD_EMAIL,
    COL_34002_METHOD_POST,
    COL_34002_PARTICIPATION_FOUNDER,
    COL_34002_PARTICIPATION_PERSON,
    COL_34002_REASON_ADDRESS,
    COL_34002_REASON_FOUNDER,
    COL_34002_REASON_PERSON,
    COL_EMAIL,
    COL_FIRST_NAME,
    COL_INN_INDIVIDUAL,
    COL_INN_LEGAL,
    COL_LAST_NAME,
    COL_MIDDLE_NAME,
    COL_OGRN,
    COL_PHONE,
    PAGES_TO_KEEP_34002,
    REQUIRED_COLUMNS_34002,
    TEXT_FIELD_LINE_LENGTH,
)
from src.domain.interfaces import IFieldMapper
from src.domain.models import FormFieldData
from src.infrastructure.text_utils import clean_text_for_pdf, is_truthy, safe_slice


class Form34002Mapper(IFieldMapper):
    """Maps an Excel row to PDF form fields for form **34002**."""

    def get_required_columns(self) -> tuple[str, ...]:
        return REQUIRED_COLUMNS_34002

    def map_row(self, row: dict[str, Any]) -> FormFieldData:
        cell = self._cell
        limit = TEXT_FIELD_LINE_LENGTH
        f: dict[str, str] = {}

        # Page numbering
        f["Text5"] = "002"
        f["Text29"] = "003"
        f["Text32"] = "004"
        f["Text40"] = "005"

        f["Text3"] = cell(row, COL_OGRN)
        f["Text4"] = cell(row, COL_INN_LEGAL)

        # Reason (mutually-exclusive flags -> digits 1/2/3)
        f["Text1.0"] = "1" if is_truthy(row.get(COL_34002_REASON_ADDRESS, "")) else ""
        f["Text1.1"] = "2" if is_truthy(row.get(COL_34002_REASON_FOUNDER, "")) else ""
        f["Text1.2"] = "3" if is_truthy(row.get(COL_34002_REASON_PERSON, "")) else ""

        # Individual full name (page 2)
        f["Text7.0"] = cell(row, COL_LAST_NAME)
        f["Text7.1"] = cell(row, COL_FIRST_NAME)
        f["Text7.2"] = cell(row, COL_MIDDLE_NAME)
        f["Text8"] = cell(row, COL_INN_INDIVIDUAL)

        # Participation type
        if is_truthy(row.get(COL_34002_PARTICIPATION_FOUNDER, "")):
            f["Text6"] = "1"
        elif is_truthy(row.get(COL_34002_PARTICIPATION_PERSON, "")):
            f["Text6"] = "2"
        else:
            f["Text6"] = ""

        f["Text31"] = cell(row, COL_34002_CIRCUMSTANCES)
        f["Text33"] = cell(row, COL_34002_APPLICANT_TYPE)
        f["Text34"] = cell(row, COL_34002_INTERESTED_OGRN)
        f["Text35"] = cell(row, COL_34002_INTERESTED_INN)

        # Organization full name (page 8, multi-line)
        full_name = cell(row, COL_34002_FULL_NAME_ORG)
        for i in range(6):
            f[f"Text36.{i}"] = safe_slice(full_name, i * limit, (i + 1) * limit)

        # Applicant personal data (page 9)
        f["Text44.0"] = cell(row, COL_34002_APPLICANT_LAST_NAME)
        f["Text44.1"] = cell(row, COL_34002_APPLICANT_FIRST_NAME)
        f["Text44.2"] = cell(row, COL_34002_APPLICANT_MIDDLE_NAME)
        f["Text45"] = cell(row, COL_34002_APPLICANT_INN)

        # Applicant birth date
        birth_parts = cell(row, COL_34002_APPLICANT_BIRTH_DATE).split(".")
        f["Text49.0.1.0"] = birth_parts[0] if len(birth_parts) > 0 else ""
        f["Text49.1.1.0"] = birth_parts[1] if len(birth_parts) > 1 else ""
        f["Text49.2.1.0"] = birth_parts[2] if len(birth_parts) > 2 else ""

        # Applicant birth place
        place = cell(row, COL_34002_APPLICANT_BIRTH_PLACE)
        f["Text46.0"] = safe_slice(place, 0, limit)
        f["Text46.1"] = safe_slice(place, limit, limit * 2)

        # Identity document
        doc_code = cell(row, COL_34002_DOC_CODE)
        if not doc_code:
            doc_type = cell(row, COL_34002_DOC_TYPE)
            doc_code = doc_type[:2] if len(doc_type) >= 2 else doc_type
        f["Text41"] = doc_code[:2]
        f["Text42"] = cell(row, COL_34002_DOC_SERIES_NUMBER)

        issue_parts = cell(row, COL_34002_DOC_ISSUE_DATE).split(".")
        f["Text43.0"] = issue_parts[0] if len(issue_parts) > 0 else ""
        f["Text43.1"] = issue_parts[1] if len(issue_parts) > 1 else ""
        f["Text43.2"] = issue_parts[2] if len(issue_parts) > 2 else ""

        issued_by = cell(row, COL_34002_DOC_ISSUED_BY)
        f["Text47.1"] = safe_slice(issued_by, 0, limit)
        f["Text47.2"] = safe_slice(issued_by, limit, limit * 2)
        f["Text47.3"] = safe_slice(issued_by, limit * 2, limit * 3)

        code_parts = cell(row, COL_34002_DOC_DEPT_CODE).split("-")
        f["Text48.0"] = code_parts[0] if code_parts else ""
        f["Text48.1"] = code_parts[1] if len(code_parts) > 1 else ""

        f["Text50"] = cell(row, COL_PHONE)
        f["Text51"] = cell(row, COL_EMAIL)

        # Notification method
        if row.get(COL_34002_METHOD_EMAIL, ""):
            f["Text52"] = "1"
        elif row.get(COL_34002_METHOD_POST, ""):
            f["Text52"] = "2"
        else:
            f["Text52"] = ""

        return FormFieldData(
            fields=f,
            fields_by_page={},
            pages_to_keep=list(PAGES_TO_KEEP_34002),
            flatten_fields=True,
        )

    # -- helpers --------------------------------------------------------------

    @staticmethod
    def _cell(row: dict[str, Any], key: str) -> str:
        return clean_text_for_pdf(row.get(key, ""))
