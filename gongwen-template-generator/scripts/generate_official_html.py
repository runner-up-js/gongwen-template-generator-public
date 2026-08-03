#!/usr/bin/env python3
import html
import json
import sys
from pathlib import Path


def esc(value):
    return html.escape(str(value or ""), quote=True)


def paragraph(item):
    text = esc(item.get("text", ""))
    level = item.get("level", 0)
    if level == 1:
        return f'      <p class="section">{text}</p>'
    if level == 2:
        return f'      <p class="subsection">{text}</p>'
    return f"      <p>{text}</p>"


def render(data):
    title = esc(data.get("title", "公文标题"))
    issuer = esc(data.get("issuer", data.get("signature_org", "发文机关")))
    document_number = esc(data.get("document_number", f"{issuer}〔2026〕1号"))
    signer = esc(data.get("signer", ""))
    recipient = esc(data.get("recipient", "主送机关"))
    intro = esc(data.get("intro", ""))
    closing = esc(data.get("closing", "特此通知。"))
    signature_org = esc(data.get("signature_org", issuer))
    date = esc(data.get("date", "2026年1月1日"))
    download_filename = esc(data.get("download_filename", f"{title}.html"))
    signer_block = f'<span>签发人：<strong>{signer}</strong></span>' if signer else "<span></span>"
    body = []
    if intro:
        body.append(f"      <p>{intro}</p>")
    body.extend(paragraph(item) for item in data.get("sections", []))
    body_html = "\n".join(body)

    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    :root {{
      --paper-width: 210mm;
      --paper-height: 297mm;
      --text: #111;
      --red: #d40000;
      --page-bg: #edf5e8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--page-bg);
      color: var(--text);
      font-family: "FangSong", "FangSong_GB2312", "STFangsong", "SimSun", serif;
    }}
    .toolbar {{
      position: sticky;
      top: 0;
      z-index: 10;
      display: flex;
      justify-content: center;
      gap: 12px;
      padding: 12px;
      background: rgba(255, 255, 255, 0.92);
      border-bottom: 1px solid #ddd;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    .toolbar button {{
      height: 36px;
      padding: 0 14px;
      border: 1px solid #c8c8c8;
      background: #fff;
      color: #222;
      border-radius: 6px;
      cursor: pointer;
      font-size: 14px;
    }}
    .toolbar button.primary {{
      border-color: var(--red);
      background: var(--red);
      color: #fff;
    }}
    .page {{
      width: var(--paper-width);
      min-height: var(--paper-height);
      margin: 24px auto;
      padding: 18mm 28mm 20mm 28mm;
      background: #fff;
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.18);
      position: relative;
    }}
    .doc-head {{
      font-size: 16pt;
      line-height: 28pt;
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      white-space: nowrap;
      border-bottom: 2.5pt solid var(--red);
      padding-bottom: 3mm;
      margin-bottom: 29mm;
    }}
    .doc-head strong {{
      font-family: "KaiTi", "KaiTi_GB2312", "STKaiti", "SimKai", serif;
      font-weight: 700;
    }}
    .title {{
      margin: 0 0 22mm;
      text-align: center;
      font-family: "SimSun", "Songti SC", serif;
      font-size: 22pt;
      font-weight: 400;
      line-height: 34pt;
    }}
    .recipient, .body-text, .closing, .signature {{
      font-size: 16pt;
      line-height: 28pt;
    }}
    .recipient {{ margin: 0 0 8mm; }}
    .body-text p {{
      margin: 0;
      text-indent: 2em;
      text-align: justify;
    }}
    .body-text .section {{
      text-indent: 0;
      font-family: "SimHei", "Heiti SC", sans-serif;
      font-weight: 700;
    }}
    .body-text .subsection {{
      text-indent: 2em;
      font-family: "KaiTi", "KaiTi_GB2312", "STKaiti", "SimKai", serif;
      font-weight: 700;
    }}
    .closing {{
      margin-top: 6mm;
      text-indent: 2em;
    }}
    .signature {{
      width: 68mm;
      margin: 10mm 0 0 auto;
      text-align: center;
      line-height: 28pt;
    }}
    .page-number {{
      position: absolute;
      left: 0;
      right: 0;
      bottom: 14mm;
      text-align: center;
      color: #888;
      font-size: 12pt;
      font-family: "FangSong", "FangSong_GB2312", serif;
    }}
    .corner {{
      position: absolute;
      width: 8mm;
      height: 8mm;
      border-color: #d8d8d8;
      border-style: solid;
    }}
    .corner.left {{
      left: 28mm;
      bottom: 28mm;
      border-width: 1px 0 0 1px;
    }}
    .corner.right {{
      right: 28mm;
      bottom: 28mm;
      border-width: 1px 1px 0 0;
    }}
    @media print {{
      @page {{ size: A4; margin: 0; }}
      body {{ background: #fff; }}
      .toolbar {{ display: none; }}
      .page {{
        margin: 0;
        box-shadow: none;
        width: 210mm;
        min-height: 297mm;
        page-break-after: always;
      }}
    }}
  </style>
</head>
<body>
  <div class="toolbar">
    <button class="primary" onclick="window.print()">打印 / 另存为 PDF</button>
    <button onclick="downloadHtml()">下载 HTML</button>
  </div>
  <main class="page">
    <header class="doc-head">
      <span>{document_number}</span>
      {signer_block}
    </header>
    <h1 class="title">{title}</h1>
    <p class="recipient">{recipient}：</p>
    <section class="body-text">
{body_html}
    </section>
    <p class="closing">{closing}</p>
    <div class="signature">
      <div>{signature_org}</div>
      <div>{date}</div>
    </div>
    <div class="corner left"></div>
    <div class="corner right"></div>
    <div class="page-number">- 1 -</div>
  </main>
  <script>
    function downloadHtml() {{
      const html = "<!doctype html>\\\\n" + document.documentElement.outerHTML;
      const blob = new Blob([html], {{ type: "text/html;charset=utf-8" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "{download_filename}";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    }}
  </script>
</body>
</html>
'''


def main():
    if len(sys.argv) != 3:
        print("Usage: generate_official_html.py input.json output.html", file=sys.stderr)
        return 2
    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    data = json.loads(input_path.read_text(encoding="utf-8"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render(data), encoding="utf-8")
    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
