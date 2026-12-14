#!/usr/bin/env python3
"""Turn a text-based PDF into a translation-ready CSV.

Translators often receive PDFs but work segment by segment. This tool
extracts the text page by page, splits it into sentence-like segments and
writes a CSV with an empty ``target_text`` column ready to fill in:

    page, segment_id, source_text, char_count, word_count, target_text

It also prints a small summary (pages, segments, words) that can be used
for a quick translation quote. Scanned/image-only PDFs contain no text
layer and need OCR first; the tool reports that instead of guessing.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

# Sentence enders for English/Polish-style text plus CJK punctuation.
_SEGMENT_RE = re.compile(r"[^.!?…。！？]+[.!?…。！？]+|[^.!?…。！？]+$")


def segment_text(text: str) -> list[str]:
    """Split extracted page text into trimmed sentence-like segments."""
    collapsed = re.sub(r"\s+", " ", text).strip()
    if not collapsed:
        return []
    return [match.strip() for match in _SEGMENT_RE.findall(collapsed) if match.strip()]


def count_words(text: str) -> int:
    """Count words; each CJK character counts as one word."""
    cjk = len(re.findall(r"[㐀-鿿぀-ヿ가-힯]", text))
    latin_words = len(re.findall(r"[A-Za-zÀ-ž0-9]+(?:['-][A-Za-zÀ-ž0-9]+)?", text))
    return cjk + latin_words


def extract_pages(pdf_path: Path) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "The 'pypdf' package is required. Install it with: pip install pypdf"
        ) from exc

    reader = PdfReader(str(pdf_path))
    return [(page.extract_text() or "") for page in reader.pages]


def build_rows(pages: list[str]) -> list[dict]:
    rows = []
    segment_id = 0
    for page_number, page_text in enumerate(pages, start=1):
        for segment in segment_text(page_text):
            segment_id += 1
            rows.append(
                {
                    "page": page_number,
                    "segment_id": segment_id,
                    "source_text": segment,
                    "char_count": len(segment),
                    "word_count": count_words(segment),
                    "target_text": "",
                }
            )
    return rows


def write_csv(rows: list[dict], output_path: Path) -> None:
    fields = ["page", "segment_id", "source_text", "char_count", "word_count", "target_text"]
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare a PDF for translation.")
    parser.add_argument("input", type=Path, help="input PDF file")
    parser.add_argument("output", type=Path, help="output CSV file")
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"Input file not found: {args.input}", file=sys.stderr)
        return 2

    try:
        pages = extract_pages(args.input)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    rows = build_rows(pages)
    if not rows:
        print(
            "No extractable text found. This PDF may be scanned images; "
            "run OCR first, then try again.",
            file=sys.stderr,
        )
        return 1

    write_csv(rows, args.output)
    total_words = sum(row["word_count"] for row in rows)
    print(f"Pages: {len(pages)}")
    print(f"Segments: {len(rows)}")
    print(f"Words (approx.): {total_words}")
    print(f"Wrote: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
