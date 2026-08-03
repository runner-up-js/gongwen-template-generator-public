#!/usr/bin/env python3
"""
Document Image Extractor
Extract images from Word (.docx) and PDF (.pdf) documents.
Supports raster images (PNG, JPG, JPEG, GIF, BMP, TIFF) and vector graphics.
"""

import argparse
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def convert_emf_to_svg_and_png(emf_data, output_path, base_filename, dpi=150, keep_emf=False, convert_svg=False):
    import io

    scale = dpi / 96.0
    width, height = 100, 100
    png_data = None

    if keep_emf:
        emf_filepath = output_path / f"{base_filename}.emf"
        with open(emf_filepath, "wb") as f:
            f.write(emf_data)
        print(f"    Saved: {emf_filepath.name}")

    try:
        with Image.open(io.BytesIO(emf_data)) as img:
            orig_width, orig_height = img.size
            new_width = int(orig_width * scale)
            new_height = int(orig_height * scale)
            if scale > 1:
                img = img.resize((new_width, new_height), Image.LANCZOS)
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            width, height = img.size
            png_filepath = output_path / f"{base_filename}.png"
            png_buffer = io.BytesIO()
            img.save(png_buffer, "PNG", quality=95)
            png_data = png_buffer.getvalue()
            with open(png_filepath, "wb") as f:
                f.write(png_data)
            print(f"    Converted: {png_filepath.name} ({width}x{height} @ {dpi} DPI)")
    except Exception as e:
        print(f"    Warning: Could not convert EMF to PNG: {e}")

    if convert_svg and png_data:
        try:
            svg_content = convert_emf_to_svg(emf_data, png_data, width, height)
            if svg_content:
                svg_filepath = output_path / f"{base_filename}.svg"
                with open(svg_filepath, "w", encoding="utf-8") as f:
                    f.write(svg_content)
                print(f"    Converted: {svg_filepath.name}")
        except Exception as e:
            print(f"    Warning: Could not convert EMF to SVG: {e}")


def convert_emf_to_svg(emf_data, png_data, width, height):
    import base64
    import io

    w, h = width, height
    try:
        with Image.open(io.BytesIO(emf_data)) as img:
            w, h = img.size
    except Exception:
        pass
    png_b64 = base64.b64encode(png_data).decode("utf-8")
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <title>EMF Vector Image</title>
  <desc>EMF image rasterized as PNG and embedded in SVG</desc>
  <image width="{w}" height="{h}" image-rendering="pixelated" xlink:href="data:image/png;base64,{png_b64}"/>
</svg>'''


def extract_from_docx(docx_path, output_dir, dpi=150, keep_emf=False, convert_svg=False):
    try:
        from docx import Document
    except ImportError:
        print("Error: python-docx is required. Install with: pip install python-docx")
        return 0

    doc = Document(docx_path)
    image_count = 0
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for rel in doc.part.rels.values():
        if "image" in rel.target_ref:
            image_part = rel.target_part
            image_count += 1
            base_filename = f"image_{image_count:03d}"
            content_type = image_part.content_type
            is_vector = False

            if "png" in content_type:
                ext = ".png"
            elif "jpeg" in content_type or "jpg" in content_type:
                ext = ".jpg"
            elif "gif" in content_type:
                ext = ".gif"
            elif "bmp" in content_type:
                ext = ".bmp"
            elif "tiff" in content_type or "tif" in content_type:
                ext = ".tiff"
            elif "webp" in content_type:
                ext = ".webp"
            elif "svg" in content_type:
                ext = ".svg"
            elif "emf" in content_type or "x-emf" in content_type:
                ext = ".emf"
                is_vector = True
            elif "wmf" in content_type:
                ext = ".wmf"
                is_vector = True
            else:
                ext = ".png"

            if is_vector:
                print(f"  Extracting: {base_filename} (EMF/WMF vector)")
                convert_emf_to_svg_and_png(
                    image_part.blob, output_path, base_filename, dpi,
                    keep_emf=keep_emf, convert_svg=convert_svg
                )
            else:
                filename = f"{base_filename}{ext}"
                filepath = output_path / filename
                with open(filepath, "wb") as f:
                    f.write(image_part.blob)
                print(f"  Extracted: {filename}")

    return image_count


def extract_from_pdf(pdf_path, output_dir):
    try:
        import fitz
    except ImportError:
        print("Error: PyMuPDF is required. Install with: pip install pymupdf")
        return 0

    doc = fitz.open(pdf_path)
    image_count = 0
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for page_num, page in enumerate(doc, 1):
        image_list = page.get_images(full=True)
        for img in image_list:
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_count += 1
            ext = base_image["ext"]
            image_data = base_image["image"]
            filename = f"image_{image_count:03d}.{ext}"
            filepath = output_path / filename
            with open(filepath, "wb") as f:
                f.write(image_data)
            print(f"  Extracted: {filename} (page {page_num})")

    doc.close()
    return image_count


def main():
    parser = argparse.ArgumentParser(description="Extract images from Word (.docx) and PDF (.pdf) documents")
    parser.add_argument("input", help="Path to the document file (.docx or .pdf)")
    parser.add_argument("-o", "--output", help="Output directory (default: <input_file>_images)")
    parser.add_argument("--dpi", type=int, default=150, help="DPI for PNG conversion (default: 150)")
    parser.add_argument("--keep-emf", action="store_true", help="Keep original EMF/WMF files (Word only)")
    parser.add_argument("--convert-svg", action="store_true", help="Convert EMF/WMF to SVG (Word only)")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}")
        return 1

    output_dir = args.output or str(input_path.parent / f"{input_path.stem}_images")
    ext = input_path.suffix.lower()

    print(f"Extracting images from: {input_path.name}")
    print(f"Output directory: {output_dir}")

    if ext == ".docx":
        count = extract_from_docx(args.input, output_dir, args.dpi, args.keep_emf, args.convert_svg)
    elif ext == ".pdf":
        count = extract_from_pdf(args.input, output_dir)
    else:
        print(f"Error: Unsupported file type: {ext}")
        print("Supported formats: .docx, .pdf")
        return 1

    if count > 0:
        print(f"\nSuccess: Extracted {count} image(s)")
    else:
        print("\nNo images found")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
