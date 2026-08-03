---
name: gongwen-template-generator
description: 一键生成中文公文，可输出 HTML 和 Word（.docx）产物。融合公文写作、GB/T 9704-2012 格式检查、15类公文结构、图片/文档素材提取流程；当用户要根据图片里的公文要求生成模板、根据内容生成通知/请示/报告/函/纪要等公文、润色或审核公文、从 docx/pdf 提取图片素材用于模板复刻时使用。默认仅使用 assets/default-official-notice-template.html 作为红头公文 HTML 模板。
---

# Gongwen Template Generator

Use this skill to turn user-provided text, screenshots, Word/PDF references, or rough notes into Chinese official-document style output. Output artifacts are optional unless the user asks for files, but the skill must be able to produce both downloadable HTML and Word `.docx` artifacts.

## Artifact Contract

- Supported file artifacts must include HTML (`.html`) and Word (`.docx`).
- If the user asks for "产物", "文件", "下载", or a reusable template without naming a format, produce HTML and Word by default.
- If the user names only one format, produce that format and mention that the other supported format can also be generated from the same structured input.
- Do not claim support for PDF, images, Excel, or other artifact formats unless you actually generate them through available tools in the current turn.
- Keep the same normalized document fields across HTML and Word outputs so their contents match.

## Core Workflow

1. Identify the task:
   - Generate a new official document.
   - Convert a screenshot/reference into a template.
   - Fill the default HTML template.
   - Review or rewrite a draft.
   - Extract images from `.docx` or `.pdf` source material.
2. Determine document type: 通知, 请示, 报告, 批复, 函, 纪要, 决定, 通报, 意见, 公告, 通告, 命令/令, 议案, 公报, or 决议.
3. Normalize fields:
   - title
   - issuer / 发文机关
   - document_number / 发文字号
   - signer / 签发人
   - recipient / 主送机关
   - body paragraphs and hierarchy
   - closing phrase
   - signature_org
   - date
4. Apply GB/T 9704-2012 style:
   - A4 page, typical margins: top 37mm, left 28mm, right 26mm, bottom 35mm.
   - Title: 2号宋体/小标宋 style, centered.
   - Body: 3号仿宋 style, fixed 28pt line height.
   - 一级标题: `一、` with 黑体 3号.
   - 二级标题: `（一）` with 楷体 3号.
   - 发文字号 uses `〔2026〕1号` style brackets, not `[2026]1号`.
   - Dates use `2026年8月3日`, not `2026-08-03`.
5. Produce the requested artifact. HTML and Word must be available outputs. For HTML, use the bundled default template unless the user provides another style.
6. Check the final document for missing fields, wrong hierarchy numbering, inconsistent dates, and obvious layout problems.

## Default HTML Template

The default template is bundled at:

`assets/default-official-notice-template.html`

This is the only bundled local default template. Treat it as a concrete local asset, not as a model-invented style. Do not hallucinate additional local templates, hidden Word templates, government seals, logos, watermarks, or organization-specific assets. If the user needs those, ask for source material or create them explicitly as new artifacts.

When the user asks for a downloadable HTML 公文 template, copy or adapt this asset. It already includes:

- A4 printable page.
- Red header divider.
- 发文字号 and 签发人 row.
- Centered title.
- 主送机关.
- GB-style body hierarchy.
- Signature/date block.
- Page number.
- Browser buttons for printing/saving PDF and downloading HTML.

## Deterministic HTML Generation

For structured input, prefer the script:

```bash
python3 scripts/generate_official_html.py input.json output.html
```

Input JSON shape:

```json
{
  "title": "有关8月2日放假的通知",
  "issuer": "红头公文生成器",
  "document_number": "红头公文生成器〔2026〕1号",
  "signer": "王丹",
  "recipient": "综合管理部",
  "intro": "为统筹公司生产经营与员工休息权益，经公司研究决定，现就2026年8月2日放假相关事项通知如下：",
  "sections": [
    {"level": 1, "text": "一、放假时间安排"},
    {"level": 0, "text": "2026年8月2日（星期日）全体员工放假1天。"},
    {"level": 1, "text": "二、有关工作要求"},
    {"level": 2, "text": "（一）做好节前工作部署。"},
    {"level": 0, "text": "各部门要在放假前梳理完成当期重点工作。"}
  ],
  "closing": "特此通知。",
  "signature_org": "红头公文生成器",
  "date": "2026年7月30日",
  "download_filename": "有关8月2日放假的通知.html"
}
```

Use level `1` for 一级标题, level `2` for 二级标题, and level `0` for body paragraphs.

## Deterministic Word Generation

For structured input, use the script:

```bash
python3 scripts/generate_official_docx.py input.json output.docx
```

It accepts the same JSON shape as the HTML generator and uses only Python standard library modules. The generated Word document applies A4 page size, GB-style margins, Chinese official-document fonts where available, red document-number header text, centered title, body hierarchy, closing phrase, signature organization, and date.

## Image And Document Extraction

If the user provides a `.docx` or `.pdf` and asks to extract images or reuse embedded reference images, use the bundled script:

```bash
python3 scripts/extract_images.py <document> -o <output_dir>
```

This skill bundles the extraction flow so it can be shared publicly without machine-specific paths. If dependencies are missing, install `python-docx`, `pymupdf`, and `pillow`. For a plain screenshot already attached in chat, inspect the image directly and reproduce the visible layout.

## Writing And Review Rules

- For notices: state basis/purpose, clear notified matters, executable requirements, and end with `特此通知。`
- For requests: one matter per document, clear basis and requested approval, end with `妥否，请批示。`
- For reports: report facts and progress; do not include request-for-approval language.
- For letters: use appropriate equal-level tone and clear consultation/reply language.
- Avoid AI-flavored filler. Prefer concise, specific, responsible-unit oriented sentences.
- Keep official style sober: accurate, concise, complete, and enforceable.

## Quality Checklist

Before final delivery, verify:

- Document type matches purpose.
- Title uses `关于/有关 + 事由 + 文种` where appropriate.
- 发文字号 uses Chinese six-angle brackets `〔〕`.
- Hierarchy numbering follows `一、`, `（一）`, `1.`, `（1）`.
- Dates use `YYYY年M月D日`.
- HTML output is saved in the requested destination, preferably `outputs/` for user-facing files.
- Default template remains self-contained unless the user asks for separate assets.
