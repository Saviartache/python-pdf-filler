# -*- coding: utf-8 -*-
"""
Concrete PDF form writer built on top of *pypdf*.
Implements ``IPdfFormWriter`` from the domain layer.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    BooleanObject,
    DictionaryObject,
    NameObject,
    NumberObject,
    TextStringObject,
)

from src.domain.exceptions import PDFError
from src.domain.interfaces import IPdfFormWriter
from src.domain.models import FormFieldData

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helpers (not part of the public API)
# ---------------------------------------------------------------------------

def _decode_field_name(value: Any) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def _full_field_name(annot_obj: Any) -> str:
    """Walk the ``/Parent`` chain to reconstruct the fully qualified name."""
    parts: list[str] = []
    current = annot_obj
    while current:
        name = current.get("/T")
        if name is not None:
            parts.append(_decode_field_name(name))
        current = current.get("/Parent")
    return ".".join(reversed(parts))


def _collect_page_field_names(page: Any) -> list[str]:
    """Return an ordered list of fully-qualified field names on *page*."""
    names: list[str] = []
    annots = page.get("/Annots") or []
    for annot in annots:
        annot_obj = annot.get_object()
        if annot_obj.get("/Subtype") != "/Widget":
            continue
        names.append(_full_field_name(annot_obj))
    return names


def _apply_fields_to_page(
    page: Any,
    page_fields: Dict[str, str],
    full_names: Optional[list[str]] = None,
) -> None:
    """Set ``/V`` on every matching widget annotation of *page*."""
    annots = page.get("/Annots") or []
    widget_idx = 0
    for annot in annots:
        annot_obj = annot.get_object()
        if annot_obj.get("/Subtype") != "/Widget":
            continue

        raw_name = annot_obj.get("/T")
        if raw_name is None:
            continue

        mapped_full = None
        if full_names and widget_idx < len(full_names):
            mapped_full = full_names[widget_idx]
        widget_idx += 1

        full_name = mapped_full or _full_field_name(annot_obj)
        raw_name_str = _decode_field_name(raw_name)

        if full_name in page_fields:
            value = page_fields[full_name]
        elif raw_name_str in page_fields:
            value = page_fields[raw_name_str]
        else:
            continue

        value_str = "" if value is None else str(value)
        annot_obj.update({NameObject("/V"): TextStringObject(value_str)})


def _flatten_page_fields(page: Any) -> None:
    """Mark all widget annotations on *page* as read-only (bit 1 of /Ff)."""
    if not page.get("/Annots"):
        return
    for annot in page["/Annots"]:
        annot_obj = annot.get_object()
        if annot_obj.get("/Subtype") != "/Widget":
            continue
        current_ff = annot_obj.get("/Ff", 0)
        if isinstance(current_ff, NumberObject):
            current_ff = int(current_ff)
        else:
            current_ff = 0
        annot_obj.update({NameObject("/Ff"): NumberObject(current_ff | 1)})


# ---------------------------------------------------------------------------
# Public class
# ---------------------------------------------------------------------------

class PdfFormWriter(IPdfFormWriter):
    """Fills a PDF form template and writes the result to disk."""

    def fill_and_save(
        self,
        template_path: Path,
        output_path: Path,
        form_data: FormFieldData,
    ) -> None:
        template_path = Path(template_path)
        output_path = Path(output_path)

        if not template_path.is_file():
            raise PDFError(f"PDF template is not a file: {template_path}")

        try:
            reader = PdfReader(str(template_path))
        except Exception as e:
            raise PDFError(f"Failed to read PDF: {template_path}") from e

        if len(reader.pages) == 0:
            raise PDFError(f"PDF has no pages: {template_path}")

        writer = PdfWriter()

        # Remember field names per input page before restructuring
        input_widget_names: dict[int, list[str]] = {}
        for idx, page in enumerate(reader.pages):
            input_widget_names[idx] = _collect_page_field_names(page)

        # Add requested pages (or all)
        if form_data.pages_to_keep is not None:
            for page_idx in form_data.pages_to_keep:
                if 0 <= page_idx < len(reader.pages):
                    writer.add_page(reader.pages[page_idx])
                else:
                    logger.warning(
                        "Page %d skipped (total %d)",
                        page_idx,
                        len(reader.pages),
                    )
        else:
            writer.append(reader)

        # Ensure AcroForm is present
        if "/AcroForm" not in writer.root_object:
            if "/AcroForm" in reader.root_object:
                writer.root_object[NameObject("/AcroForm")] = reader.root_object[
                    "/AcroForm"
                ]
            else:
                writer.root_object[NameObject("/AcroForm")] = DictionaryObject()

        # Build output-page -> input-page mapping
        output_to_input: dict[int, int] = {}
        if form_data.pages_to_keep is not None:
            for out_idx, in_idx in enumerate(form_data.pages_to_keep):
                output_to_input[out_idx] = in_idx
        else:
            for i in range(len(writer.pages)):
                output_to_input[i] = i

        # Fill + optionally flatten each page
        for out_idx, page in enumerate(writer.pages):
            input_idx = output_to_input.get(out_idx, -1)

            page_fields = form_data.fields.copy()
            if form_data.fields_by_page and input_idx in form_data.fields_by_page:
                page_fields.update(form_data.fields_by_page[input_idx])

            try:
                _apply_fields_to_page(
                    page,
                    page_fields,
                    full_names=input_widget_names.get(input_idx),
                )
            except Exception:
                pass

            if form_data.flatten_fields:
                _flatten_page_fields(page)

        # NeedAppearances flag
        try:
            acro_form = writer.root_object.get("/AcroForm")
            if acro_form is None:
                acro_form = DictionaryObject()
                writer.root_object[NameObject("/AcroForm")] = acro_form
            if isinstance(acro_form, DictionaryObject) or hasattr(
                acro_form, "update"
            ):
                acro_form.update(
                    {NameObject("/NeedAppearances"): BooleanObject(True)}
                )
        except Exception as e:
            logger.warning("Failed to set NeedAppearances: %s", e)

        # Write to disk
        output_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(output_path, "wb") as f:
                writer.write(f)
        except OSError as e:
            raise PDFError(f"Failed to write PDF: {output_path}") from e
