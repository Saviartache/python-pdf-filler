# -*- coding: utf-8 -*-
"""
Form-filling orchestration service.
Wires together an ``IExcelReader``, ``IFieldMapper`` and ``IPdfFormWriter``
without depending on any concrete implementation (Dependency Inversion).
"""
from __future__ import annotations

import logging
from pathlib import Path

from src.domain.exceptions import PDFError, ValidationError
from src.domain.interfaces import IExcelReader, IFieldMapper, IPdfFormWriter

logger = logging.getLogger(__name__)


class FormFillingService:
    """
    Reads an Excel file, maps each row to PDF field data, fills a PDF
    template per row and writes the results to an output directory.
    """

    def __init__(
        self,
        excel_reader: IExcelReader,
        field_mapper: IFieldMapper,
        pdf_writer: IPdfFormWriter,
    ) -> None:
        self._reader = excel_reader
        self._mapper = field_mapper
        self._writer = pdf_writer

    def process(
        self,
        excel_path: Path,
        template_pdf_path: Path,
        output_dir: Path,
        output_prefix: str,
    ) -> int:
        """
        Run the full pipeline.

        Returns:
            Number of successfully created PDF files.

        Raises:
            ValidationError: missing file / columns.
            PDFError: PDF read/write failure.
        """
        # 1. Validate template
        if not template_pdf_path.is_file():
            raise ValidationError(
                f"PDF template not found: {template_pdf_path}"
            )

        # 2. Read source data
        rows = self._reader.read(excel_path)

        # 3. Validate required columns
        required = self._mapper.get_required_columns()
        if required and rows:
            columns = set(rows[0].keys())
            missing = [c for c in required if c not in columns]
            if missing:
                raise ValidationError(
                    f"Missing required columns: {missing}. "
                    f"Found: {sorted(columns)}"
                )

        # 4. Map + write
        created = 0
        for i, row in enumerate(rows, start=1):
            form_data = self._mapper.map_row(row)
            out_path = output_dir / f"{output_prefix}{i}.pdf"

            try:
                self._writer.fill_and_save(
                    template_pdf_path, out_path, form_data
                )
            except PDFError:
                raise
            except Exception as e:
                raise PDFError(
                    f"Error creating {out_path} (row {i})"
                ) from e

            created += 1
            logger.info("Saved: %s", out_path)
            print(f"Сохранено: {out_path}")

        return created
