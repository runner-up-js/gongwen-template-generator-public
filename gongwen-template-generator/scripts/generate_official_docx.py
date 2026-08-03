#!/usr/bin/env python3
import html
import json
import sys
import zipfile
from pathlib import Path


def esc(value):
    return html.escape(str(value or ""), quote=True)


def run(text, *, font="仿宋", size=32, bold=False, color=None):
    bold_xml = "<w:b/>" if bold else ""
    color_xml = f'<w:color w:val="{color}"/>' if color else ""
    return (
        "<w:r><w:rPr>"
        f'<w:rFonts w:ascii="{font}" w:eastAsia="{font}" w:hAnsi="{font}"/>'
        f'<w:sz w:val="{size}"/>{bold_xml}{color_xml}'
        f"</w:rPr><w:t>{esc(text)}</w:t></w:r>"
    )


def tab():
    return "<w:r><w:tab/></w:r>"


def paragraph(
    text,
    *,
    align=None,
    indent_chars=0,
    font="仿宋",
    size=32,
    bold=False,
    color=None,
    before=0,
    after=0,
    line=560,
):
    jc = f'<w:jc w:val="{align}"/>' if align else ""
    indent = f'<w:ind w:firstLineChars="{indent_chars * 100}"/>' if indent_chars else ""
    return (
        f"<w:p><w:pPr>{jc}{indent}"
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="exact"/>'
        f"</w:pPr>{run(text, font=font, size=size, bold=bold, color=color)}</w:p>"
    )


def doc_head(document_number, signer):
    signer_xml = run(f"签发人：{signer}", font="楷体", size=32, bold=True) if signer else ""
    return (
        "<w:p><w:pPr>"
        '<w:tabs><w:tab w:val="right" w:pos="8504"/></w:tabs>'
        '<w:pBdr><w:bottom w:val="single" w:sz="18" w:space="12" w:color="D40000"/></w:pBdr>'
        '<w:spacing w:after="1644" w:line="560" w:lineRule="exact"/>'
        "</w:pPr>"
        f"{run(document_number, font='仿宋', size=32)}{tab()}{signer_xml}"
        "</w:p>"
    )


def section_paragraph(item):
    level = item.get("level", 0)
    text = item.get("text", "")
    if level == 1:
        return paragraph(text, font="黑体", bold=True)
    if level == 2:
        return paragraph(text, indent_chars=2, font="楷体", bold=True)
    return paragraph(text, indent_chars=2)


def footer_xml():
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p>
    <w:pPr><w:jc w:val="center"/></w:pPr>
    <w:r><w:rPr><w:rFonts w:ascii="FangSong" w:eastAsia="仿宋" w:hAnsi="FangSong"/><w:sz w:val="24"/><w:color w:val="888888"/></w:rPr><w:t>- </w:t></w:r>
    <w:r><w:fldChar w:fldCharType="begin"/></w:r>
    <w:r><w:instrText xml:space="preserve">PAGE</w:instrText></w:r>
    <w:r><w:fldChar w:fldCharType="end"/></w:r>
    <w:r><w:rPr><w:rFonts w:ascii="FangSong" w:eastAsia="仿宋" w:hAnsi="FangSong"/><w:sz w:val="24"/><w:color w:val="888888"/></w:rPr><w:t> -</w:t></w:r>
  </w:p>
</w:ftr>
"""


def render_document(data):
    title = data.get("title", "公文标题")
    issuer = data.get("issuer", data.get("signature_org", "发文机关"))
    document_number = data.get("document_number", f"{issuer}〔2026〕1号")
    signer = data.get("signer", "")
    recipient = data.get("recipient", "主送机关")
    intro = data.get("intro", "")
    closing = data.get("closing", "特此通知。")
    signature_org = data.get("signature_org", issuer)
    date = data.get("date", "2026年1月1日")

    parts = [
        doc_head(document_number, signer),
        paragraph(title, align="center", font="宋体", size=44, after=1247, line=680),
        paragraph(f"{recipient}：", after=454),
    ]
    if intro:
        parts.append(paragraph(intro, indent_chars=2))
    parts.extend(section_paragraph(item) for item in data.get("sections", []))
    parts.extend(
        [
            paragraph(closing, indent_chars=2, before=340),
            paragraph(signature_org, align="center", before=567, font="仿宋"),
            paragraph(date, align="center", font="仿宋"),
        ]
    )

    body = "\n".join(parts)
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {body}
    <w:sectPr>
      <w:footerReference w:type="default" r:id="rIdFooter1"/>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1021" w:right="1587" w:bottom="1134" w:left="1587" w:header="0" w:footer="794" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>
"""


CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>
"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>
"""

DOCUMENT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>
"""

STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr><w:spacing w:line="560" w:lineRule="exact"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="FangSong" w:eastAsia="仿宋" w:hAnsi="FangSong"/><w:sz w:val="32"/></w:rPr>
  </w:style>
</w:styles>
"""

APP_PROPS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">
  <Application>Gongwen Template Generator</Application>
</Properties>
"""


def core_props(title):
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <dc:title>{esc(title)}</dc:title>
  <dc:creator>Gongwen Template Generator</dc:creator>
</cp:coreProperties>
"""


def main():
    if len(sys.argv) != 3:
        print("Usage: generate_official_docx.py input.json output.docx", file=sys.stderr)
        return 2

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    data = json.loads(input_path.read_text(encoding="utf-8"))
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", CONTENT_TYPES)
        docx.writestr("_rels/.rels", ROOT_RELS)
        docx.writestr("word/_rels/document.xml.rels", DOCUMENT_RELS)
        docx.writestr("word/styles.xml", STYLES)
        docx.writestr("word/document.xml", render_document(data))
        docx.writestr("word/footer1.xml", footer_xml())
        docx.writestr("docProps/core.xml", core_props(data.get("title", "公文标题")))
        docx.writestr("docProps/app.xml", APP_PROPS)

    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
