# gongwen-template-generator

A public Codex skill for generating Chinese official-document style output, including downloadable HTML and Word `.docx` artifacts based on screenshots, rough text, and GB/T 9704-2012 formatting rules.

## What it includes

- `gongwen-template-generator/SKILL.md`: trigger metadata and workflow instructions
- `gongwen-template-generator/agents/openai.yaml`: display metadata
- `gongwen-template-generator/assets/default-official-notice-template.html`: default red-header official notice template
- `gongwen-template-generator/scripts/generate_official_html.py`: deterministic HTML generator from structured JSON
- `gongwen-template-generator/scripts/generate_official_docx.py`: deterministic Word `.docx` generator from the same structured JSON
- `gongwen-template-generator/scripts/extract_images.py`: extract embedded images from `.docx` and `.pdf`

## Install

If this repository is published on GitHub, others can install it with:

```bash
npx skills add <owner>/<repo>@gongwen-template-generator -g -y
```

If they want to install directly from a local checkout:

```bash
cp -R gongwen-template-generator ~/.agents/skills/gongwen-template-generator
```

## Runtime dependencies

The HTML and Word generators use only Python standard library.

The image extraction script needs:

```bash
pip install pillow python-docx pymupdf
```

## Example

```bash
python3 gongwen-template-generator/scripts/generate_official_html.py input.json notice.html
python3 gongwen-template-generator/scripts/generate_official_docx.py input.json notice.docx
```

## Template boundary

The bundled local default template is only `gongwen-template-generator/assets/default-official-notice-template.html`. It should be treated as a concrete HTML asset, not as evidence of hidden Word templates, seals, logos, watermarks, or organization-specific materials.

## License

MIT
