# -*- coding: utf-8 -*-
"""
Application-wide exception hierarchy.
Every module raises one of these instead of bare Exception.
"""


class AppError(Exception):
    """Base exception for the entire application."""


class PDFError(AppError):
    """Raised on PDF read/write/fill failures."""


class ValidationError(AppError):
    """Raised when input data (files, columns, values) is invalid."""


class ExcelError(AppError):
    """Raised on Excel read/parse failures."""


class FormFillingError(AppError):
    """Raised when the form-filling orchestration fails."""
