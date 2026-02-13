# -*- coding: utf-8 -*-
"""
Domain value objects / data-transfer objects.
These are plain data containers with no business logic.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FormFieldData:
    """
    Carries the data required to fill a single PDF form.

    Attributes:
        fields:          Global field mapping  {pdf_field_name: value}.
        fields_by_page:  Optional per-page overrides  {page_index: {field: value}}.
        pages_to_keep:   If set, only these 0-based page indices are written.
        flatten_fields:  If True, fields are marked read-only after filling.
    """

    fields: dict[str, str] = field(default_factory=dict)
    fields_by_page: dict[int, dict[str, str]] | None = None
    pages_to_keep: list[int] | None = None
    flatten_fields: bool = False
