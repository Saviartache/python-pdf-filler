# -*- coding: utf-8 -*-
"""
PDF field analysis utilities.
Useful for inspecting form templates during development.

Usage (standalone):
    python -m src.infrastructure.pdf.analyzer data/34002_.pdf
    python -m src.infrastructure.pdf.analyzer --json data/34001_.pdf
    python -m src.infrastructure.pdf.analyzer --pages 1,2,7 data/34002_.pdf
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from pypdf import PdfReader


class PdfFieldAnalyzer:
    """Extracts and pretty-prints form field metadata from a PDF file."""

    def __init__(self, pdf_path: Path) -> None:
        self._path = Path(pdf_path)
        if not self._path.exists():
            raise FileNotFoundError(f"PDF file not found: {self._path}")
        if not self._path.is_file():
            raise ValueError(f"Path is not a file: {self._path}")
        self._reader = PdfReader(str(self._path))

    # -- Public API -----------------------------------------------------------

    def analyze(self) -> dict[str, Any]:
        """Return a dict with all field metadata grouped by page."""
        fields_by_page: dict[int, list[dict[str, Any]]] = {}

        for page_num, page in enumerate(self._reader.pages, start=1):
            if "/Annots" not in page:
                continue
            for annot in page["/Annots"]:
                annot_obj = annot.get_object()
                if annot_obj.get("/Subtype") != "/Widget":
                    continue
                info = self._extract_field(annot_obj, page_num)
                if info:
                    fields_by_page.setdefault(page_num, []).append(info)

        # Supplement via get_form_text_fields
        try:
            form_fields = self._reader.get_form_text_fields()
            if form_fields:
                for name, val in form_fields.items():
                    already = any(
                        name in [f["name"] for f in flds]
                        for flds in fields_by_page.values()
                    )
                    if not already:
                        fields_by_page.setdefault(1, []).append(
                            {"name": name, "type": "text", "value": str(val or ""), "page": 1}
                        )
        except Exception:
            pass

        flat = [f for flds in fields_by_page.values() for f in flds]
        return {
            "fields": flat,
            "fields_by_page": {
                str(k): v for k, v in fields_by_page.items()
            },
            "total_fields": len(flat),
            "total_pages": len(self._reader.pages),
            "pdf_path": str(self._path.resolve()),
        }

    # -- Presentation helpers -------------------------------------------------

    @staticmethod
    def print_table(data: dict[str, Any]) -> None:
        fields = data["fields"]
        if not fields:
            print("Fields not found.")
            return
        print(f"\nPDF: {data['pdf_path']}")
        print(f"Pages: {data['total_pages']}  |  Fields: {data['total_fields']}\n")
        print("=" * 100)
        print(f"{'#':<4} {'Field Name':<35} {'Type':<20} {'Page':<6}")
        print("-" * 100)
        for idx, f in enumerate(fields, 1):
            name = (f["name"][:33] + "..") if len(f["name"]) > 35 else f["name"]
            ftype = str(f.get("type", ""))
            page = str(f.get("page", "?"))
            print(f"{idx:<4} {name:<35} {ftype:<20} {page:<6}")
        print("=" * 100)

    @staticmethod
    def print_by_pages(
        data: dict[str, Any],
        target_pages: list[int] | None = None,
    ) -> None:
        fbp = data["fields_by_page"]
        print(f"\nPDF: {data['pdf_path']}")
        print(f"Total pages: {data['total_pages']}\n")
        pages = target_pages or sorted(int(k) for k in fbp)
        for pn in pages:
            fields = fbp.get(str(pn), [])
            print(f"\n{'=' * 80}")
            print(f"Page {pn}: {len(fields)} fields")
            print(f"{'-' * 80}")
            for i, f in enumerate(fields, 1):
                print(f"  {i:<4} {f['name']}")
            print(f"{'=' * 80}")

    @staticmethod
    def print_json(data: dict[str, Any], indent: int = 2) -> None:
        print(json.dumps(data, ensure_ascii=False, indent=indent))

    # -- Internal -------------------------------------------------------------

    @staticmethod
    def _extract_field(annot_obj: Any, page_num: int) -> dict[str, Any] | None:
        try:
            name = annot_obj.get("/T")
            if name is None:
                return None
            if isinstance(name, bytes):
                name = name.decode("utf-8", errors="replace")
            else:
                name = str(name)

            raw_type = str(annot_obj.get("/FT", "Unknown"))
            ftype = {"/Tx": "text", "/Btn": "button/checkbox", "/Ch": "choice", "/Sig": "signature"}.get(
                raw_type, raw_type
            )

            flags = annot_obj.get("/Ff", 0)
            return {
                "name": name,
                "type": ftype,
                "value": str(annot_obj.get("/V", "") or ""),
                "required": bool(flags & 0x2),
                "readonly": bool(flags & 0x1),
                "page": page_num,
            }
        except Exception:
            return None


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze PDF form fields")
    parser.add_argument("pdf_path", help="Path to PDF file")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--pages", type=str, help="Comma-separated page numbers")
    parser.add_argument("-o", "--output", type=str, help="Save JSON to file")
    args = parser.parse_args()

    try:
        analyzer = PdfFieldAnalyzer(Path(args.pdf_path).resolve())
        data = analyzer.analyze()

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"Saved to: {args.output}")
        elif args.json:
            analyzer.print_json(data)
        elif args.pages:
            pages = [int(p.strip()) for p in args.pages.split(",")]
            analyzer.print_by_pages(data, pages)
        else:
            analyzer.print_table(data)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
