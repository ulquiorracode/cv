#!/usr/bin/env python3
"""Single-source SFedU / GOST Combined CV builder and validator (pure Python 3.12+ stdlib).

Reads `data/cv.toml` and deterministically generates:
- `README.md` (GitHub showcase matching the combined university rubric)
- `site/index.html` (Static GitHub Pages CV with Styled / Plain GOST toggle and 35/15/15/10mm print CSS)
- `site/photo.jpg` (Portrait copied from `assets/photo.jpg`)
- `site/Bobrovskikh_Egor_CV_Styled.pdf` & `site/Bobrovskikh_Egor_CV_GOST_Plain.pdf` (Typst PDFs)
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cv.toml"
TEMPLATE_PATH = ROOT / "templates" / "cv.typ"
README_PATH = ROOT / "README.md"
SITE_DIR = ROOT / "site"

REQUIRED_META_KEYS = (
    "resume_type",
    "full_name",
    "specialization",
    "work_preferences",
    "email",
    "telegram",
    "telegram_url",
    "github",
    "github_url",
    "site_url",
    "repo_url",
    "photo_path",
    "pdf_styled",
    "pdf_plain",
)
REQUIRED_SECTIONS = ("skills", "experience", "portfolio", "education", "additional")


def load_and_validate(path: Path = DATA_PATH) -> dict[str, Any]:
    """Load `cv.toml` and enforce strict structural invariants."""
    data = tomllib.loads(path.read_bytes().decode("utf-8"))

    meta = data.get("meta")
    if not isinstance(meta, dict):
        raise TypeError("Missing [meta] table in cv.toml")
    for key in REQUIRED_META_KEYS:
        val = meta.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Missing or empty meta.{key}")

    photo_file = ROOT / meta["photo_path"]
    if not photo_file.is_file():
        raise FileNotFoundError(f"Portrait photo not found: {photo_file}")

    for section in REQUIRED_SECTIONS:
        items = data.get(section)
        if not isinstance(items, list) or not items:
            raise ValueError(f"Missing or empty [[{section}]] section in cv.toml")

    for proj in data["portfolio"]:
        if not str(proj.get("url", "")).startswith("https://"):
            raise ValueError(f"Portfolio URL must start with https://: {proj}")

    return data


def _md_safe(text: str) -> str:
    """Wrap angle-bracket Rust generics in backticks to satisfy markdownlint MD033."""
    return re.sub(r"([A-Za-z0-9_:]+<[^>`]+>)", r"`\1`", text)


def _esc(val: str) -> str:
    return html.escape(val, quote=True)


def render_markdown(data: dict[str, Any]) -> str:
    """Render clean, markdownlint-compliant Combined CV showcase for README.md."""
    meta = data["meta"]
    pdf_styled_url = f"{meta['site_url']}{meta['pdf_styled']}"
    pdf_plain_url = f"{meta['site_url']}{meta['pdf_plain']}"

    lines: list[str] = [
        f"# {meta['full_name']}",
        "",
        f"> **{meta['resume_type']}** · {meta['specialization']}",
        "",
        (
            f"[![Web CV](https://img.shields.io/badge/Web_CV-GitHub_Pages-0d5c8c?logo=github)]"
            f"({meta['site_url']}) "
            f"[![PDF Styled](https://img.shields.io/badge/PDF-Styled_(ЮФУ)-0a3d5c?logo=adobeacrobatreader)]"
            f"({pdf_styled_url}) "
            f"[![PDF GOST Plain](https://img.shields.io/badge/PDF-ГОСТ_Plain-334155?logo=adobeacrobatreader)]"
            f"({pdf_plain_url}) "
            f"[![CI]({meta['repo_url']}/actions/workflows/ci.yml/badge.svg)]"
            f"({meta['repo_url']}/actions/workflows/ci.yml)"
        ),
        "",
        f"- **Специализация:** {meta['specialization']}",
        f"- **Предпочтения по работе:** {meta['work_preferences']}",
        (
            f"- **Контакты:** Почта: [{meta['email']}](mailto:{meta['email']}) · "
            f"Telegram: [{meta['telegram']}]({meta['telegram_url']}) · "
            f"GitHub: [github.com/{meta['github']}]({meta['github_url']})"
        ),
        "",
        "## Ключевые компетенции",
        "",
    ]

    for s in data["skills"]:
        lines.append(f"- **{s['category']}:** {_md_safe(s['items'])}")
    lines.extend(["", "## Опыт работы", ""])

    for exp in data["experience"]:
        lines.extend(
            [
                f"- **{exp['period']} | {exp['organization']}** — {exp['role']}",
                f"  - *Стек:* `{exp['stack']}`",
                f"  - *Результат:* {_md_safe(exp['result'])}",
            ]
        )
    lines.extend(["", "## Портфолио", ""])

    for proj in data["portfolio"]:
        lines.extend(
            [
                f"- **{proj['name']}** — [код на GitHub]({proj['url']})",
                f"  - *Стек:* `{proj['stack']}`",
                f"  - *Описание:* {_md_safe(proj['description'])}",
            ]
        )
    lines.extend(["", "## Образование", ""])

    for edu in data["education"]:
        lines.append(f"- **{edu['period']}** | {edu['details']}")
    lines.extend(["", "## Дополнительно", ""])

    for add in data["additional"]:
        lines.append(f"- {add['text']}")
    lines.append("")

    return "\n".join(lines)


def render_html(data: dict[str, Any]) -> str:
    """Render static HTML5/CSS3 CV matching SFedU Styled & Plain GOST 1:1 with exact print margins."""
    meta = data["meta"]

    skills_li = "".join(f"<li><strong>{_esc(s['category'])}:</strong> {_esc(s['items'])}</li>" for s in data["skills"])
    exp_li = "".join(
        f"<li><strong>{_esc(e['period'])} | {_esc(e['organization'])}</strong> — {_esc(e['role'])}"
        f"<ul>"
        f"<li><em>Стек:</em> {_esc(e['stack'])}</li>"
        f"<li><em>Результат:</em> {_esc(e['result'])}</li>"
        f"</ul></li>"
        for e in data["experience"]
    )
    portfolio_li = "".join(
        f"<li><strong>{_esc(p['name'])}</strong> — "
        f'<a href="{_esc(p["url"])}" target="_blank" rel="noopener">код на GitHub</a>'
        f"<ul>"
        f"<li><em>Стек:</em> {_esc(p['stack'])}</li>"
        f"<li><em>Описание:</em> {_esc(p['description'])}</li>"
        f"</ul></li>"
        for p in data["portfolio"]
    )
    edu_li = "".join(f"<li><strong>{_esc(e['period'])}</strong> | {_esc(e['details'])}</li>" for e in data["education"])
    add_li = "".join(f"<li>{_esc(a['text'])}</li>" for a in data["additional"])

    return f"""<!DOCTYPE html>
<html lang="ru" data-mode="styled">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{_esc(meta["full_name"])} — {_esc(meta["resume_type"])}</title>
  <style>
    @page {{
      size: A4;
      margin: 15mm 15mm 10mm 35mm;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 18px 14px 40px;
      background: #edf2f7;
      font-family: "Segoe UI", system-ui, -apple-system, "Liberation Sans", sans-serif;
      font-size: 10.5pt;
      line-height: 1.42;
      color: #1c1c1c;
    }}
    .toolbar {{
      max-width: 210mm;
      margin: 0 auto 12px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }}
    .btn-group {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    button, .btn {{
      background: #ffffff;
      color: #0a3d5c;
      border: 1px solid #c5d9e8;
      border-radius: 6px;
      padding: 6px 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
    }}
    button:hover, .btn:hover {{ background: #e6f0f7; }}
    button.active {{ background: #0d5c8c; color: #ffffff; border-color: #0d5c8c; }}

    .sheet {{
      width: 210mm;
      min-height: 297mm;
      margin: 0 auto;
      background: #ffffff;
      padding: 15mm 15mm 10mm 35mm;
      box-shadow: 0 8px 28px rgba(10, 61, 92, 0.14);
    }}

    /* Styled Mode (SFedU blue template) */
    .doc-header {{
      display: flex;
      align-items: flex-start;
      gap: 6mm;
      padding: 0 0 4mm 2mm;
      margin-bottom: 3.5mm;
      border-bottom: 2px solid #0d5c8c;
    }}
    .photo-wrap {{
      flex-shrink: 0;
      width: 28mm;
      height: 28mm;
      border-radius: 50%;
      overflow: hidden;
      border: 2px solid #0d5c8c;
      box-shadow: 0 2px 8px rgba(13, 92, 140, 0.15);
    }}
    .photo {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 12%;
    }}
    .head-main {{ flex: 1; min-width: 0; }}
    .resume-type {{
      font-size: 8pt;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #5a7a8f;
      margin-bottom: 1mm;
    }}
    .name {{
      font-size: 15pt;
      font-weight: 700;
      color: #0a3d5c;
      line-height: 1.2;
      margin-bottom: 2mm;
    }}
    .field {{ margin: 0.16em 0; font-size: 9.8pt; }}
    .field .label {{ font-weight: 600; color: #0d5c8c; }}
    .contacts {{
      display: flex;
      flex-wrap: wrap;
      gap: 1.5mm 4.5mm;
      margin: 2.5mm 0 0;
      padding: 2mm 0 0;
      border-top: 1px solid #e2ecf3;
      font-size: 9.2pt;
      list-style: none;
    }}
    .contacts li::before {{ content: "•"; color: #0d5c8c; margin-right: 0.35em; }}
    .content {{ padding-left: 2mm; }}
    .content h3 {{
      font-size: 9.8pt;
      font-weight: 600;
      color: #0d5c8c;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin: 0.85em 0 0.35em;
      padding-bottom: 0.2em;
      border-bottom: 1px solid #c5d9e8;
    }}
    .content a, .contacts a {{ color: #0d5c8c; text-decoration: none; }}
    .content a:hover, .contacts a:hover {{ text-decoration: underline; }}
    .content strong {{ color: #0a3d5c; }}
    .content ul {{ margin: 0.3em 0 0.5em; padding-left: 1.3em; list-style-position: outside; }}
    .content ul ul {{ margin-top: 0.15em; padding-left: 1.2em; }}
    .content li {{ margin: 0.18em 0; font-size: 9.5pt; }}
    .content li::marker {{ color: #0d5c8c; }}

    /* Plain GOST Mode (Times New Roman, B&W, 30x40mm top-right photo) */
    [data-mode="plain"] body {{
      font-family: "Times New Roman", "Liberation Serif", Times, serif;
      color: #000000;
    }}
    [data-mode="plain"] .doc-header {{
      flex-direction: row-reverse;
      border-bottom: none;
      padding-bottom: 1mm;
      margin-bottom: 2mm;
    }}
    [data-mode="plain"] .photo-wrap {{
      width: 26mm;
      height: 35mm;
      border-radius: 0;
      border: 1px solid #000000;
      box-shadow: none;
    }}
    [data-mode="plain"] .resume-type {{ display: none; }}
    [data-mode="plain"] .name {{ font-size: 14pt; color: #000000; }}
    [data-mode="plain"] .field .label,
    [data-mode="plain"] .content strong,
    [data-mode="plain"] .content a,
    [data-mode="plain"] .contacts a,
    [data-mode="plain"] .content li::marker,
    [data-mode="plain"] .contacts li::before {{ color: #000000; }}
    [data-mode="plain"] .contacts {{ border-top: none; padding-top: 0; }}
    [data-mode="plain"] .content h3 {{
      color: #000000;
      font-size: 11pt;
      font-weight: 700;
      border-bottom: none;
      letter-spacing: 0.02em;
    }}
    [data-mode="plain"] .content li {{ text-align: justify; }}

    @media (max-width: 820px) {{
      .sheet {{ width: 100%; min-height: auto; padding: 18px; }}
      .doc-header {{ flex-direction: column; }}
    }}
    @media print {{
      body {{ background: #ffffff; padding: 0; }}
      .toolbar {{ display: none !important; }}
      .sheet {{ width: auto; min-height: auto; margin: 0; padding: 0; box-shadow: none; }}
    }}
  </style>
</head>
<body>
  <nav class="toolbar" aria-label="Управление резюме">
    <div class="btn-group">
      <button type="button" id="btn-styled" class="active" onclick="setMode('styled')">Styled (ЮФУ)</button>
      <button type="button" id="btn-plain" onclick="setMode('plain')">ГОСТ (Plain ч/б)</button>
    </div>
    <div class="btn-group">
      <a class="btn" href="./{_esc(meta["pdf_styled"])}" download>PDF (Styled)</a>
      <a class="btn" href="./{_esc(meta["pdf_plain"])}" download>PDF (ГОСТ Plain)</a>
      <button type="button" onclick="window.print()">Печать</button>
      <a class="btn" href="{_esc(meta["repo_url"])}" target="_blank" rel="noopener">GitHub Repo</a>
    </div>
  </nav>

  <div class="sheet">
    <header class="doc-header">
      <div class="photo-wrap">
        <img class="photo" src="./photo.jpg" alt="{_esc(meta["full_name"])}">
      </div>
      <div class="head-main">
        <div class="resume-type">{_esc(meta["resume_type"])}</div>
        <div class="name">{_esc(meta["full_name"])}</div>
        <div class="field"><span class="label">Специализация:</span> {_esc(meta["specialization"])}</div>
        <div class="field"><span class="label">Предпочтения по работе:</span> {_esc(meta["work_preferences"])}</div>
        <ul class="contacts">
          <li>Почта: <a href="mailto:{_esc(meta["email"])}">{_esc(meta["email"])}</a></li>
          <li>Telegram: <a href="{_esc(meta["telegram_url"])}"
            target="_blank" rel="noopener">{_esc(meta["telegram"])}</a></li>
          <li>GitHub: <a href="{_esc(meta["github_url"])}"
            target="_blank" rel="noopener">github.com/{_esc(meta["github"])}</a></li>
        </ul>
      </div>
    </header>

    <main class="content">
      <h3>Ключевые компетенции</h3>
      <ul>{skills_li}</ul>

      <h3>Опыт работы</h3>
      <ul>{exp_li}</ul>

      <h3>Портфолио</h3>
      <ul>{portfolio_li}</ul>

      <h3>Образование</h3>
      <ul>{edu_li}</ul>

      <h3>Дополнительно</h3>
      <ul>{add_li}</ul>
    </main>
  </div>

  <script>
    function setMode(mode) {{
      document.documentElement.dataset.mode = mode;
      document.getElementById('btn-styled').classList.toggle('active', mode === 'styled');
      document.getElementById('btn-plain').classList.toggle('active', mode === 'plain');
    }}
  </script>
</body>
</html>
"""


def compile_pdfs(data: dict[str, Any], typst_bin: str | None) -> None:
    """Compile Styled and Plain GOST PDFs into `site/` using Typst."""
    resolved = typst_bin or shutil.which("typst")
    if not resolved:
        raise FileNotFoundError("Typst binary not found in PATH (pass --typst-bin or --skip-pdf)")
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    for style_name, out_key in (("styled", "pdf_styled"), ("plain", "pdf_plain")):
        out_path = SITE_DIR / data["meta"][out_key]
        subprocess.run(
            [
                resolved,
                "compile",
                str(TEMPLATE_PATH),
                str(out_path),
                "--root",
                str(ROOT),
                "--input",
                f"style={style_name}",
            ],
            check=True,
        )


def run_self_tests() -> None:
    """Minimal runnable invariant checks for schema, Markdown, and HTML generation."""
    data = load_and_validate()
    md = render_markdown(data)
    web_html = render_html(data)

    assert "Бобровских Егор Дмитриевич" in md
    assert "Военная служба: не служил" in md
    assert "Медицинская страховка: полис ОМС" in md
    assert "МБОУ лицей №4" in md
    assert "InterSim" in md and "IPAtlas" in md
    assert data["meta"]["pdf_styled"] in web_html
    assert data["meta"]["pdf_plain"] in web_html
    assert "margin: 15mm 15mm 10mm 35mm;" in web_html


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and validate SFedU / GOST CV artifacts.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify README.md matches data/cv.toml without modifying files.",
    )
    parser.add_argument("--test", action="store_true", help="Run schema and rendering self-tests.")
    parser.add_argument("--skip-pdf", action="store_true", help="Skip Typst PDF compilation.")
    parser.add_argument("--typst-bin", default=None, help="Explicit path to typst executable.")
    args = parser.parse_args()

    if args.test:
        run_self_tests()
        print("PASS: cv.toml schema, Markdown, and HTML self-tests succeeded.")
        return 0

    data = load_and_validate()
    md = render_markdown(data)

    if args.check:
        current = README_PATH.read_text(encoding="utf-8") if README_PATH.exists() else ""
        if current != md:
            print("FAIL: README.md is out of sync with data/cv.toml.", file=sys.stderr)
            return 1
        print("PASS: README.md is in sync with data/cv.toml.")
        return 0

    README_PATH.write_text(md, encoding="utf-8", newline="\n")
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / data["meta"]["photo_path"], SITE_DIR / "photo.jpg")
    (SITE_DIR / "index.html").write_text(render_html(data), encoding="utf-8", newline="\n")

    if not args.skip_pdf:
        compile_pdfs(data, args.typst_bin)

    print("Built README.md, site/index.html, site/photo.jpg" + ("" if args.skip_pdf else ", and PDFs."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
