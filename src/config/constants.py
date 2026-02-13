# -*- coding: utf-8 -*-
"""
Centralized constants for the entire project.
All column names, default values, PDF configuration and shared constants live here.
"""
from typing import Final


# ============================================================================
# Excel Column Names — Common
# ============================================================================

COL_OGRN: Final[str] = "ОГРН"
COL_INN_LEGAL: Final[str] = "ИНН_юрлица"
COL_LAST_NAME: Final[str] = "фамилия"
COL_FIRST_NAME: Final[str] = "имя"
COL_MIDDLE_NAME: Final[str] = "отчество"
COL_INN_INDIVIDUAL: Final[str] = "ИНН_физлица"
COL_PHONE: Final[str] = "телефон"
COL_EMAIL: Final[str] = "email"

# ============================================================================
# Excel Column Names — Form 34001 Specific
# ============================================================================

COL_34001_REASON: Final[str] = "причина_заявления"
COL_34001_BIRTH_DATE: Final[str] = "дата_рождения"
COL_34001_BIRTH_PLACE: Final[str] = "место_рождения"
COL_34001_DOC_TYPE: Final[str] = "вид_документа"
COL_34001_DOC_SERIES_NUMBER: Final[str] = "серия_номер_документа"
COL_34001_DOC_ISSUE_DATE: Final[str] = "дата_выдачи"
COL_34001_DOC_ISSUED_BY: Final[str] = "кем_выдан"
COL_34001_DOC_DEPT_CODE: Final[str] = "код_подразделения"

# ============================================================================
# Excel Column Names — Form 34002 Specific
# ============================================================================

COL_34002_REASON_ADDRESS: Final[str] = "причина_адрес"
COL_34002_REASON_FOUNDER: Final[str] = "причина_учредитель"
COL_34002_REASON_PERSON: Final[str] = "причина_лицо"
COL_34002_PARTICIPATION_FOUNDER: Final[str] = "вид_участия_учредитель"
COL_34002_PARTICIPATION_PERSON: Final[str] = "вид_участия_лицо"
COL_34002_CIRCUMSTANCES: Final[str] = "обстоятельства"
COL_34002_APPLICANT_TYPE: Final[str] = "тип_заявителя"
COL_34002_INTERESTED_OGRN: Final[str] = "ОГРН_заинтересованного"
COL_34002_INTERESTED_INN: Final[str] = "ИНН_заинтересованного"
COL_34002_FULL_NAME_ORG: Final[str] = "полное_наименование"
COL_34002_APPLICANT_LAST_NAME: Final[str] = "фамилия_заявителя"
COL_34002_APPLICANT_FIRST_NAME: Final[str] = "имя_заявителя"
COL_34002_APPLICANT_MIDDLE_NAME: Final[str] = "отчество_заявителя"
COL_34002_APPLICANT_INN: Final[str] = "ИНН_заявителя"
COL_34002_APPLICANT_BIRTH_DATE: Final[str] = "дата_рождения_заявителя"
COL_34002_APPLICANT_BIRTH_PLACE: Final[str] = "место_рождения_заявителя"
COL_34002_DOC_TYPE: Final[str] = "вид_документа"
COL_34002_DOC_CODE: Final[str] = "код_документа"
COL_34002_DOC_SERIES_NUMBER: Final[str] = "серия_номер_документа"
COL_34002_DOC_ISSUE_DATE: Final[str] = "дата_выдачи"
COL_34002_DOC_ISSUED_BY: Final[str] = "кем_выдан"
COL_34002_DOC_DEPT_CODE: Final[str] = "код_подразделения"
COL_34002_METHOD_EMAIL: Final[str] = "способ_email"
COL_34002_METHOD_POST: Final[str] = "способ_почта"

# ============================================================================
# Required Columns per Form
# ============================================================================

REQUIRED_COLUMNS_34001: Final[tuple[str, ...]] = (
    COL_OGRN,
    COL_INN_LEGAL,
    COL_34001_REASON,
    COL_LAST_NAME,
    COL_FIRST_NAME,
    COL_MIDDLE_NAME,
    COL_INN_INDIVIDUAL,
    COL_34001_BIRTH_DATE,
    COL_34001_BIRTH_PLACE,
    COL_34001_DOC_TYPE,
    COL_34001_DOC_SERIES_NUMBER,
    COL_34001_DOC_ISSUE_DATE,
    COL_34001_DOC_ISSUED_BY,
    COL_34001_DOC_DEPT_CODE,
    COL_PHONE,
    COL_EMAIL,
)

REQUIRED_COLUMNS_34002: Final[tuple[str, ...]] = (
    COL_OGRN,
    COL_INN_LEGAL,
    COL_LAST_NAME,
    COL_FIRST_NAME,
    COL_MIDDLE_NAME,
    COL_INN_INDIVIDUAL,
)

# ============================================================================
# All Columns for Form 34002 (used in template generation)
# ============================================================================

ALL_COLUMNS_34002: Final[list[str]] = [
    COL_OGRN,
    COL_INN_LEGAL,
    COL_34002_REASON_ADDRESS,
    COL_34002_REASON_FOUNDER,
    COL_34002_REASON_PERSON,
    COL_LAST_NAME,
    COL_FIRST_NAME,
    COL_MIDDLE_NAME,
    COL_INN_INDIVIDUAL,
    COL_34002_PARTICIPATION_FOUNDER,
    COL_34002_PARTICIPATION_PERSON,
    COL_34002_CIRCUMSTANCES,
    COL_34002_APPLICANT_TYPE,
    COL_34002_INTERESTED_OGRN,
    COL_34002_INTERESTED_INN,
    COL_34002_FULL_NAME_ORG,
    COL_34002_APPLICANT_LAST_NAME,
    COL_34002_APPLICANT_FIRST_NAME,
    COL_34002_APPLICANT_MIDDLE_NAME,
    COL_34002_APPLICANT_INN,
    COL_34002_APPLICANT_BIRTH_DATE,
    COL_34002_APPLICANT_BIRTH_PLACE,
    COL_34002_DOC_TYPE,
    COL_34002_DOC_CODE,
    COL_34002_DOC_SERIES_NUMBER,
    COL_34002_DOC_ISSUE_DATE,
    COL_34002_DOC_ISSUED_BY,
    COL_34002_DOC_DEPT_CODE,
    COL_PHONE,
    COL_EMAIL,
    COL_34002_METHOD_EMAIL,
    COL_34002_METHOD_POST,
]

# ============================================================================
# PDF Configuration
# ============================================================================

# Pages to keep for form 34002 (0-based page indices)
PAGES_TO_KEEP_34002: Final[list[int]] = [0, 1, 6, 7, 8]

# Character limit for multi-line text fields
TEXT_FIELD_LINE_LENGTH: Final[int] = 40

# Values treated as "yes/selected" in checkbox-like columns
TRUTHY_VALUES: Final[frozenset[str]] = frozenset(
    {"1", "да", "yes", "true", "on", "\u2713", "v", "x"}
)

# ============================================================================
# Default File / Directory Names
# ============================================================================

DEFAULT_EXCEL_NAME: Final[str] = "шаблон.xlsx"
DEFAULT_PDF_TEMPLATE_34001: Final[str] = "34001_.pdf"
DEFAULT_PDF_TEMPLATE_34002: Final[str] = "34002_.pdf"
DEFAULT_OUTPUT_DIR: Final[str] = "filled_pdfs"
DEFAULT_OUTPUT_PREFIX_34001: Final[str] = "34001_"
DEFAULT_OUTPUT_PREFIX_34002: Final[str] = "34002_"
DEFAULT_DATA_DIR: Final[str] = "data"
DEFAULT_TEMPLATE_RECORDS_COUNT: Final[int] = 100
