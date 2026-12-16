#!/usr/bin/env python3
"""Single-source strict GOST / SFedU Combined CV builder and validator (pure Python 3.12+ stdlib).

Reads `data/cv.toml` and deterministically generates:
- `README.md` (GitHub showcase matching the combined university rubric)
- `site/index.html` (Static GitHub Pages GOST CV with 35/15/15/10mm print CSS)
- `site/photo.jpg` (Portrait copied from `assets/photo.jpg`)
- `site/Bobrovskikh_Egor_CV_GOST.pdf` (Strict GOST Typst PDF)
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
    "pdf_gost",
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
    pdf_gost_url = f"{meta['site_url']}{meta['pdf_gost']}"

    lines: list[str] = [
        f"# {meta['full_name']}",
        "",
        f"> **{meta['resume_type']} (ГОСТ)** · {meta['specialization']}",
        "",
        (
            f"[![Web CV](https://img.shields.io/badge/Web_CV-GitHub_Pages-111827?logo=github)]"
            f"({meta['site_url']}) "
            f"[![PDF ГОСТ](https://img.shields.io/badge/PDF-ГОСТ_Р_7.0.97-334155?logo=adobeacrobatreader)]"
            f"({pdf_gost_url}) "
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
    """Render static HTML5/CSS3 strict GOST CV (Times New Roman, B&W, 35/15/15/10mm)."""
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
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{_esc(meta["full_name"])} — {_esc(meta["resume_type"])} (ГОСТ)</title>
  <style>
    @page {{
      size: A4;
      margin: 15mm 15mm 10mm 35mm;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 18px 14px 40px;
      background: #e5e7eb;
      font-family: "Times New Roman", "Liberation Serif", Times, serif;
      font-size: 11pt;
      line-height: 1.38;
      color: #000000;
    }}
    .toolbar {{
      max-width: 210mm;
      margin: 0 auto 12px;
      display: flex;
      flex-wrap: wrap;
      justify-content: flex-end;
      gap: 6px;
      font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
    }}
    button, .btn {{
      background: #ffffff;
      color: #111827;
      border: 1px solid #9ca3af;
      border-radius: 5px;
      padding: 6px 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
    }}
    button:hover, .btn:hover {{ background: #f3f4f6; }}
    .sheet {{
      width: 210mm;
      min-height: 297mm;
      margin: 0 auto;
      background: #ffffff;
      padding: 15mm 15mm 10mm 35mm;
      box-shadow: 0 6px 24px rgba(0, 0, 0, 0.14);
    }}
    .doc-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 6mm;
      margin-bottom: 3mm;
    }}
    .head-main {{ flex: 1; min-width: 0; }}
    .photo-wrap {{
      flex-shrink: 0;
      width: 26mm;
      height: 35mm;
      border: 1px solid #000000;
      overflow: hidden;
    }}
    .photo {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 12%;
    }}
    .name {{
      font-size: 14pt;
      font-weight: 700;
      line-height: 1.2;
      margin-bottom: 2mm;
    }}
    .field {{ margin: 0.16em 0; font-size: 10.5pt; }}
    .field .label {{ font-weight: 700; }}
    .contacts {{
      margin: 0.3em 0 0;
      padding-left: 1.35em;
      font-size: 10pt;
      list-style-position: outside;
    }}
    .contacts li {{ margin: 0.1em 0; }}
    .content {{ padding-left: 2mm; }}
    .content h3 {{
      font-size: 11pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.02em;
      margin: 0.85em 0 0.35em;
    }}
    .content a, .contacts a {{ color: #000000; text-decoration: none; }}
    .content a:hover, .contacts a:hover {{ text-decoration: underline; }}
    .content ul {{ margin: 0.3em 0 0.5em; padding-left: 1.35em; list-style-position: outside; }}
    .content ul ul {{ margin-top: 0.15em; padding-left: 1.2em; }}
    .content li {{ margin: 0.18em 0; font-size: 10pt; text-align: justify; }}
    @media (max-width: 820px) {{
      .sheet {{ width: 100%; min-height: auto; padding: 18px; }}
      .doc-header {{ flex-direction: column-reverse; }}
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
    <a class="btn" href="./{_esc(meta["pdf_gost"])}" download>Скачать PDF (ГОСТ)</a>
    <button type="button" onclick="window.print()">Печать</button>
    <a class="btn" href="{_esc(meta["repo_url"])}" target="_blank" rel="noopener">GitHub Repo</a>
  </nav>

  <div class="sheet">
    <header class="doc-header">
      <div class="head-main">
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
      <div class="photo-wrap">
        <img class="photo" src="./photo.jpg" alt="{_esc(meta["full_name"])}">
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
</body>
</html>
"""


def compile_pdf(data: dict[str, Any], typst_bin: str | None) -> None:
    """Compile strict GOST PDF into `site/` using Typst."""
    resolved = typst_bin or shutil.which("typst")
    if not resolved:
        raise FileNotFoundError("Typst binary not found in PATH (pass --typst-bin or --skip-pdf)")
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    out_path = SITE_DIR / data["meta"]["pdf_gost"]
    subprocess.run(
        [resolved, "compile", str(TEMPLATE_PATH), str(out_path), "--root", str(ROOT)],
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
    assert data["meta"]["pdf_gost"] in web_html
    assert "margin: 15mm 15mm 10mm 35mm;" in web_html


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and validate GOST CV artifacts.")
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
        compile_pdf(data, args.typst_bin)

    print("Built README.md, site/index.html, site/photo.jpg" + ("" if args.skip_pdf else ", and PDF."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
