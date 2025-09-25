# /C:/Users/LenOvo/Desktop/script-remove-header/remove_pdf_header.py
import argparse
from pathlib import Path
import sys

try:
    import fitz  # PyMuPDF
except ImportError:
    print("Missing dependency: PyMuPDF. Install with: pip install pymupdf", file=sys.stderr)
    sys.exit(1)

PT_PER_IN = 72.0
MM_PER_IN = 25.4

def mm_to_pt(mm: float) -> float:
    return (mm / MM_PER_IN) * PT_PER_IN

def add_header_redaction_band(page, band_y0, band_y1, margin_pt=2.0):
    r = page.rect
    y0 = max(r.y0, band_y0 - margin_pt)
    y1 = min(r.y1, band_y1 + margin_pt)
    band = fitz.Rect(r.x0, y0, r.x1, y1)
    if band.height > 0:
        page.add_redact_annot(band, fill=(1, 1, 1))

def remove_header_auto(page, top_percent=0.12, margin_pt=2.0):
    # Detect text blocks near top and redact a full-width band covering them
    r = page.rect
    threshold = r.y0 + r.height * float(top_percent)
    blocks = page.get_text("blocks")
    header_blocks = []
    for b in blocks:
        # b = (x0, y0, x1, y1, text, block_no, block_type)
        if len(b) < 7:
            continue
        x0, y0, x1, y1, text, _, btype = b
        if y0 <= threshold and btype == 0 and text and text.strip():
            header_blocks.append((x0, y0, x1, y1))
    if not header_blocks:
        return False
    band_y0 = min(b[1] for b in header_blocks)
    band_y1 = max(b[3] for b in header_blocks)
    add_header_redaction_band(page, band_y0, band_y1, margin_pt)
    return True

def remove_header_fixed_band(page, header_pt=54.0, margin_pt=2.0):
    r = page.rect
    add_header_redaction_band(page, r.y0, r.y0 + float(header_pt), margin_pt)
    return True

def crop_header_fixed(page, header_pt=54.0):
    r = page.rect
    new_rect = fitz.Rect(r.x0, r.y0 + float(header_pt), r.x1, r.y1)
    # Ensure we don't invert the rectangle on very small pages
    if new_rect.height <= 0:
        return False
    page.set_cropbox(new_rect)
    return True

def process(input_pdf: Path, output_pdf: Path, mode: str, top_percent: float, header_pt: float, margin_pt: float):
    doc = fitz.open(input_pdf)
    any_changed = False
    for page in doc:
        if mode == "auto":
            changed = remove_header_auto(page, top_percent=top_percent, margin_pt=margin_pt)
            if changed:
                any_changed = True
        elif mode == "band":
            changed = remove_header_fixed_band(page, header_pt=header_pt, margin_pt=margin_pt)
            if changed:
                any_changed = True
        elif mode == "crop":
            changed = crop_header_fixed(page, header_pt=header_pt)
            if changed:
                any_changed = True

    # Apply redactions if any
    if mode in ("auto", "band"):
        for page in doc:
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

    # Save with cleanup
    doc.save(output_pdf, deflate=True, garbage=3, clean=True)
    doc.close()
    return any_changed

def parse_args():
    p = argparse.ArgumentParser(description="Remove PDF headers by detection, fixed band, or cropping.")
    p.add_argument("input", help="Input PDF path")
    p.add_argument("output", help="Output PDF path")
    p.add_argument("--mode", choices=["auto", "band", "crop"], default="auto",
                   help="auto: detect header near top; band: redact fixed-height band; crop: crop fixed-height from top")
    p.add_argument("--top-percent", type=float, default=0.12,
                   help="For mode=auto, fraction of page height considered top region (default: 0.12)")
    size = p.add_mutually_exclusive_group()
    size.add_argument("--header-pt", type=float, default=None, help="Header height in points (72pt = 1in)")
    size.add_argument("--header-mm", type=float, default=None, help="Header height in millimeters")
    p.add_argument("--margin-pt", type=float, default=2.0, help="Extra margin (points) around detected header (default: 2)")
    return p.parse_args()

def main():
    args = parse_args()
    in_path = Path(args.input)
    out_path = Path(args.output)

    if not in_path.exists():
        print(f"Input not found: {in_path}", file=sys.stderr)
        sys.exit(2)

    header_pt = None
    if args.header_pt is not None:
        header_pt = float(args.header_pt)
    elif args.header_mm is not None:
        header_pt = mm_to_pt(float(args.header_mm))
    else:
        # Sensible default ~0.75 inch
        header_pt = 54.0

    try:
        changed = process(
            input_pdf=in_path,
            output_pdf=out_path,
            mode=args.mode,
            top_percent=float(args.top_percent),
            header_pt=float(header_pt),
            margin_pt=float(args.margin_pt),
        )
    except Exception as e:
        print(f"Failed: {e}", file=sys.stderr)
        sys.exit(1)

    if not changed and args.mode != "crop":
        # File still saved; warn user no header detected
        print("No header detected; output saved unchanged region-wise.", file=sys.stderr)

if __name__ == "__main__":
    main()