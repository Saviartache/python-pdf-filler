# -*- coding: utf-8 -*-
"""
Low-level text helpers shared across the infrastructure layer.
Handles encoding quirks, NaN coercion, and safe slicing.
"""
from __future__ import annotations

import math
from typing import Any

import pandas as pd

from src.config.constants import TRUTHY_VALUES


def clean_text_for_pdf(value: Any) -> str:
    """
    Coerce *value* to a clean UTF-8 string suitable for a PDF field.
    NaN / None / pd.NA / empty -> empty string.
    """
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    try:
        if getattr(pd, "NA", None) is not None and value is pd.NA:
            return ""
    except (AttributeError, TypeError):
        pass

    if isinstance(value, bytes):
        for encoding in ("utf-8", "cp1251", "windows-1251", "latin1"):
            try:
                return value.decode(encoding, errors="replace").strip()
            except (UnicodeDecodeError, LookupError):
                continue
        return value.decode("utf-8", errors="replace").strip()

    s = str(value)
    try:
        s.encode("utf-8")
    except UnicodeEncodeError:
        s = s.encode("utf-8", errors="replace").decode("utf-8")
    return s.strip()


def safe_slice(s: str, start: int, end: int) -> str:
    """Return ``s[start:end]`` without raising on out-of-bounds."""
    if not s or start >= len(s):
        return ""
    return s[start:end]


def is_truthy(value: Any) -> bool:
    """Check whether an Excel cell value should be treated as *selected*."""
    val = clean_text_for_pdf(value).lower().strip()
    return val in TRUTHY_VALUES
