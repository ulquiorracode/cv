#!/usr/bin/env python3
"""Single-source CV builder and validator (pure Python 3.11+ stdlib).

Reads `data/cv.toml` and deterministically generates:
- `README.md` (English showcase with live Web & PDF badges)
- `CV_RU.md` (Russian Markdown version)
- `site/index.html` (Bilingual EN/RU static web CV with theme toggle and print CSS)
- `site/Egor_Bobrovskikh_CV_EN.pdf` & `site/Egor_Bobrovskikh_CV_RU.pdf` (when Typst is available)
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import tomllib

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cv.toml"
TEMPLATE_PATH = ROOT / "templates" / "cv.typ"
README_EN_PATH = ROOT / "README.md"
README_RU_PATH = ROOT / "CV_RU.md"
SITE_DIR = ROOT / "site"

REQUIRED_META_KEYS = (
    "github",
    "github_url",
    "email",
    "telegram",
    "telegram_url",
    "site_url",
    "repo_url",
    "pdf_en",
    "pdf_ru",
)
REQUIRED_LANG_KEYS = (
    "lang_code",
    "name",
    "title",
    "location",
    "summary",
    "headings",
    "skills",
    "experience",
    "projects",
    "education",
    "languages_inline",
)


def load_and_validate(path: Path = DATA_PATH) -> dict[str, Any]:
    """Load `cv.toml` and enforce strict structural invariants."""
    raw = path.read_bytes()
    data = tomllib.loads(raw.decode("utf-8"))

    meta = data.get("meta")
    if not isinstance(meta, dict):
        raise TypeError("Missing [meta] table in cv.toml")
    for key in REQUIRED_META_KEYS:
        val = meta.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Missing or empty meta.{key}")

    for lang in ("en", "ru"):
        sec = data.get(lang)
        if not isinstance(sec, dict):
            raise TypeError(f"Missing [{lang}] table in cv.toml")
        for key in REQUIRED_LANG_KEYS:
            if key not in sec or not sec[key]:
                raise ValueError(f"Missing or empty {lang}.{key}")
        for proj in sec["projects"]:
            if not str(proj.get("url", "")).startswith("https://"):
                raise ValueError(
                    f"Project URL must start with https:// in {lang}: {proj}"
                )

    return data


def render_markdown(data: dict[str, Any], lang: str) -> str:
    """Render clean, markdownlint-compliant CV document for `lang`."""
    meta = data["meta"]
    cv = data[lang]
    h = cv["headings"]

    pdf_en_url = f"{meta['site_url']}{meta['pdf_en']}"
    pdf_ru_url = f"{meta['site_url']}{meta['pdf_ru']}"

    lines: list[str] = [
        f"# {cv['name']}",
        "",
        f"> **{cv['title']}**",
        "",
        (
            f"[![Web CV](https://img.shields.io/badge/Web_CV-GitHub_Pages-0f172a?logo=github)]"
            f"({meta['site_url']}) "
            f"[![PDF EN](https://img.shields.io/badge/PDF-English_CV-1d4ed8?logo=adobeacrobatreader)]"
            f"({pdf_en_url}) "
            f"[![PDF RU](https://img.shields.io/badge/PDF-Русское_Резюме-2563eb?logo=adobeacrobatreader)]"
            f"({pdf_ru_url}) "
            f"[![CI]({meta['repo_url']}/actions/workflows/ci.yml/badge.svg)]"
            f"({meta['repo_url']}/actions/workflows/ci.yml)"
        ),
        "",
    ]

    switch_line = (
        "**Language:** English | [Русская версия (CV_RU.md)](CV_RU.md)"
        if lang == "en"
        else "**Язык:** [English version (README.md)](README.md) | Русский"
    )
    lines.extend(
        [
            switch_line,
            "",
            (
                f"- **Location:** {cv['location']}\n"
                f"- **Contacts:** [{meta['email']}](mailto:{meta['email']}) · "
                f"[Telegram ({meta['telegram']})]({meta['telegram_url']}) · "
                f"[github.com/{meta['github']}]({meta['github_url']})"
            ),
            "",
            cv["summary"],
            "",
            f"## {h['skills']}",
            "",
        ]
    )

    for s in cv["skills"]:
        lines.append(f"- **{s['category']}:** {s['items']}")
    lines.append("")

    lines.extend([f"## {h['experience']}", ""])
    for exp in cv["experience"]:
        lines.extend(
            [
                f"### {exp['role']} — {exp['company']}",
                "",
                f"*{exp['period']} · {exp['location']}* | **Stack:** `{exp['stack']}`",
                "",
            ]
        )
        for bullet in exp["bullets"]:
            lines.append(f"- {_md_safe(bullet)}")
        lines.append("")

    lines.extend([f"## {h['projects']}", ""])
    for proj in cv["projects"]:
        lines.extend(
            [
                f"### [{proj['name']}]({proj['url']})",
                "",
                f"**Stack:** `{proj['stack']}`",
                "",
            ]
        )
        for bullet in proj["bullets"]:
            lines.append(f"- {_md_safe(bullet)}")
        lines.append("")

    lines.extend([f"## {h['education']}", ""])
    for edu in cv["education"]:
        lines.append(
            f"- **{edu['institution']}** — {edu['degree']} (*{edu['period']}*)"
        )
    lines.append("")

    lines.extend(
        [
            f"## {h['languages']}",
            "",
            f"- {cv['languages_inline']['text']}",
            "",
        ]
    )

    return "\n".join(lines)


def _md_safe(text: str) -> str:
    """Wrap angle-bracket Rust generic expressions in backticks to avoid MD033 inline-HTML."""
    return re.sub(r"([A-Za-z0-9_:]+<[^>`]+>)", r"`\1`", text)


def _esc(val: str) -> str:
    return html.escape(val, quote=True)


def _render_lang_html_pane(data: dict[str, Any], lang: str) -> str:
    meta = data["meta"]
    cv = data[lang]
    h = cv["headings"]
    active_cls = "lang-pane active" if lang == "en" else "lang-pane"

    skills_html = "".join(
        f'<div class="skill-row"><span class="skill-cat">{_esc(s["category"])}:</span> '
        f"<span>{_esc(s['items'])}</span></div>"
        for s in cv["skills"]
    )

    exp_blocks: list[str] = []
    for exp in cv["experience"]:
        bullets = "".join(f"<li>{_esc(b)}</li>" for b in exp["bullets"])
        exp_blocks.append(
            f'<article class="entry">'
            f'<div class="entry-head">'
            f'<div><h3>{_esc(exp["role"])} <span class="at">— {_esc(exp["company"])}</span></h3></div>'
            f'<div class="meta">{_esc(exp["period"])} · {_esc(exp["location"])}</div>'
            f"</div>"
            f'<div class="stack">Stack: {_esc(exp["stack"])}</div>'
            f"<ul>{bullets}</ul>"
            f"</article>"
        )

    proj_blocks: list[str] = []
    for proj in cv["projects"]:
        bullets = "".join(f"<li>{_esc(b)}</li>" for b in proj["bullets"])
        short_url = proj["url"].replace("https://", "")
        proj_blocks.append(
            f'<article class="entry">'
            f'<div class="entry-head">'
            f'<div><h3><a href="{_esc(proj["url"])}" target="_blank" rel="noopener">'
            f'{_esc(proj["name"])}</a> <span class="url-hint">({_esc(short_url)})</span></h3></div>'
            f'<div class="meta">{_esc(proj["stack"])}</div>'
            f"</div>"
            f"<ul>{bullets}</ul>"
            f"</article>"
        )

    edu_blocks = "".join(
        f'<div class="entry-head edu-row">'
        f"<div><strong>{_esc(edu['institution'])}</strong> — {_esc(edu['degree'])}</div>"
        f'<div class="meta">{_esc(edu["period"])}</div>'
        f"</div>"
        for edu in cv["education"]
    )

    return f"""
    <main class="{active_cls}" id="pane-{lang}" lang="{_esc(cv["lang_code"])}">
      <header class="cv-header">
        <div>
          <h1>{_esc(cv["name"])}</h1>
          <p class="subtitle">{_esc(cv["title"])}</p>
        </div>
        <div class="contacts">
          <div>{_esc(cv["location"])}</div>
          <div>
            <a href="mailto:{_esc(meta["email"])}">{_esc(meta["email"])}</a> ·
            <a href="{_esc(meta["telegram_url"])}" target="_blank" rel="noopener">t.me/awpusssy</a>
          </div>
          <div>
            <a href="{_esc(meta["github_url"])}" target="_blank" rel="noopener">github.com/{_esc(meta["github"])}</a> ·
            <a href="{_esc(meta["repo_url"])}" target="_blank" rel="noopener">github.com/{_esc(meta["github"])}/cv</a>
          </div>
        </div>
      </header>

      <p class="summary">{_esc(cv["summary"])}</p>

      <section>
        <h2>{_esc(h["skills"])}</h2>
        <div class="skills-grid">{skills_html}</div>
      </section>

      <section>
        <h2>{_esc(h["experience"])}</h2>
        {"".join(exp_blocks)}
      </section>

      <section>
        <h2>{_esc(h["projects"])}</h2>
        {"".join(proj_blocks)}
      </section>

      <section>
        <h2>{_esc(h["education"])}</h2>
        {edu_blocks}
      </section>

      <section>
        <h2>{_esc(h["languages"])}</h2>
        <p class="langs">{_esc(cv["languages_inline"]["text"])}</p>
      </section>
    </main>
    """


def render_html(data: dict[str, Any]) -> str:
    """Render zero-dependency static HTML5/CSS3 CV page with EN/RU, theme, and @media print."""
    meta = data["meta"]
    pane_en = _render_lang_html_pane(data, "en")
    pane_ru = _render_lang_html_pane(data, "ru")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Egor Bobrovskikh — Systems &amp; Low-Level Rust Engineer CV</title>
  <meta name="description" content="{_esc(data["en"]["summary"])}">
  <style>
    :root {{
      --bg: #0b0f19;
      --card: #111827;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --border: #1e293b;
      --accent: #60a5fa;
      --btn-bg: #1e293b;
      --btn-hover: #334155;
    }}
    [data-theme="light"] {{
      --bg: #f8fafc;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #475569;
      --border: #cbd5e1;
      --accent: #1d4ed8;
      --btn-bg: #e2e8f0;
      --btn-hover: #cbd5e1;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Liberation Sans", sans-serif;
      line-height: 1.5;
      padding: 1.5rem 1rem 3rem;
      font-size: 14.5px;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .toolbar {{
      max-width: 900px;
      margin: 0 auto 1rem;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
    }}
    .btn-group {{ display: flex; flex-wrap: wrap; gap: 0.45rem; }}
    button, .btn {{
      background: var(--btn-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0.38rem 0.75rem;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      text-decoration: none;
    }}
    button:hover, .btn:hover {{ background: var(--btn-hover); text-decoration: none; }}
    button.active {{ border-color: var(--accent); color: var(--accent); }}
    .sheet {{
      max-width: 900px;
      margin: 0 auto;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 2.1rem 2.3rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22);
    }}
    .lang-pane {{ display: none; }}
    .lang-pane.active {{ display: block; }}
    .cv-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 1rem;
      flex-wrap: wrap;
      margin-bottom: 0.75rem;
    }}
    h1 {{ font-size: 1.75rem; letter-spacing: -0.02em; line-height: 1.2; }}
    .subtitle {{ color: var(--muted); font-weight: 600; font-size: 0.98rem; margin-top: 0.2rem; }}
    .contacts {{ text-align: right; font-size: 0.86rem; color: var(--muted); line-height: 1.45; }}
    .summary {{ margin: 0.65rem 0 1.1rem; color: var(--text); font-size: 0.94rem; }}
    section {{ margin-top: 1.05rem; }}
    h2 {{
      font-size: 0.85rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--accent);
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.22rem;
      margin-bottom: 0.55rem;
    }}
    .skills-grid {{ display: grid; gap: 0.28rem; font-size: 0.91rem; }}
    .skill-cat {{ font-weight: 600; }}
    .entry {{ margin-bottom: 0.8rem; }}
    .entry:last-child {{ margin-bottom: 0; }}
    .entry-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.75rem;
      flex-wrap: wrap;
    }}
    h3 {{ font-size: 0.96rem; font-weight: 600; }}
    .at, .url-hint {{ font-weight: 400; color: var(--muted); font-size: 0.86rem; }}
    .meta {{ font-size: 0.83rem; color: var(--muted); white-space: nowrap; }}
    .stack {{ font-size: 0.83rem; color: var(--muted); font-style: italic; margin: 0.12rem 0 0.28rem; }}
    ul {{ padding-left: 1.15rem; margin-top: 0.22rem; display: grid; gap: 0.22rem; font-size: 0.91rem; }}
    .edu-row {{ font-size: 0.92rem; }}
    .langs {{ font-size: 0.92rem; }}
    @media (max-width: 640px) {{
      .sheet {{ padding: 1.25rem; }}
      .contacts {{ text-align: left; }}
      .meta {{ white-space: normal; }}
    }}
    @media print {{
      :root, [data-theme="dark"], [data-theme="light"] {{
        --bg: #ffffff;
        --card: #ffffff;
        --text: #0f172a;
        --muted: #475569;
        --border: #cbd5e1;
        --accent: #1d4ed8;
      }}
      body {{ padding: 0; font-size: 11.5px; line-height: 1.38; }}
      .toolbar {{ display: none !important; }}
      .sheet {{ border: none; box-shadow: none; padding: 0; max-width: 100%; }}
      section {{ margin-top: 0.65rem; break-inside: avoid; }}
      .entry {{ margin-bottom: 0.5rem; break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <nav class="toolbar" aria-label="CV controls">
    <div class="btn-group">
      <button type="button" id="btn-en" class="active" onclick="setLang('en')">EN</button>
      <button type="button" id="btn-ru" onclick="setLang('ru')">RU</button>
      <button type="button" onclick="toggleTheme()" id="btn-theme">Light / Dark</button>
    </div>
    <div class="btn-group">
      <a class="btn" href="./{_esc(meta["pdf_en"])}" download>PDF (EN)</a>
      <a class="btn" href="./{_esc(meta["pdf_ru"])}" download>PDF (RU)</a>
      <button type="button" onclick="window.print()">Print</button>
      <a class="btn" href="{_esc(meta["repo_url"])}" target="_blank" rel="noopener">GitHub Repo</a>
    </div>
  </nav>

  <div class="sheet">
    {pane_en}
    {pane_ru}
  </div>

  <script>
    function setLang(lang) {{
      document.getElementById('pane-en').classList.toggle('active', lang === 'en');
      document.getElementById('pane-ru').classList.toggle('active', lang === 'ru');
      document.getElementById('btn-en').classList.toggle('active', lang === 'en');
      document.getElementById('btn-ru').classList.toggle('active', lang === 'ru');
      document.documentElement.lang = lang;
    }}
    function toggleTheme() {{
      const root = document.documentElement;
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    }}
  </script>
</body>
</html>
"""


def compile_pdfs(data: dict[str, Any], typst_bin: str | None) -> None:
    """Compile EN and RU ATS PDFs into `site/` using Typst."""
    resolved = typst_bin or shutil.which("typst")
    if not resolved:
        raise FileNotFoundError(
            "Typst binary not found in PATH (pass --typst-bin or --skip-pdf)"
        )
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    for lang, out_key in (("en", "pdf_en"), ("ru", "pdf_ru")):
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
                f"lang={lang}",
            ],
            check=True,
        )


def run_self_tests() -> None:
    """Minimal runnable invariant checks for schema, Markdown, and HTML generation."""
    data = load_and_validate()
    md_en = render_markdown(data, "en")
    md_ru = render_markdown(data, "ru")
    web_html = render_html(data)

    assert "Egor Bobrovskikh" in md_en
    assert "Егор Бобровских" in md_ru
    assert "68 ns" in md_en and "68 нс" in md_ru
    assert "InterSim" in md_en and "InterSim" in md_ru
    assert 'id="pane-en"' in web_html and 'id="pane-ru"' in web_html
    assert data["meta"]["pdf_en"] in web_html and data["meta"]["pdf_ru"] in web_html


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and validate CV artifacts.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify README.md and CV_RU.md match data/cv.toml without modifying files.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run built-in schema and rendering self-tests.",
    )
    parser.add_argument(
        "--skip-pdf",
        action="store_true",
        help="Skip Typst PDF compilation.",
    )
    parser.add_argument(
        "--typst-bin",
        default=None,
        help="Optional explicit path to the typst executable.",
    )
    args = parser.parse_args()

    if args.test:
        run_self_tests()
        print("PASS: cv.toml schema, Markdown, and HTML self-tests succeeded.")
        return 0

    data = load_and_validate()
    md_en = render_markdown(data, "en")
    md_ru = render_markdown(data, "ru")

    if args.check:
        current_en = (
            README_EN_PATH.read_text(encoding="utf-8")
            if README_EN_PATH.exists()
            else ""
        )
        current_ru = (
            README_RU_PATH.read_text(encoding="utf-8")
            if README_RU_PATH.exists()
            else ""
        )
        if current_en != md_en or current_ru != md_ru:
            print(
                "FAIL: README.md or CV_RU.md is out of sync with data/cv.toml. "
                "Run `python scripts/build.py`.",
                file=sys.stderr,
            )
            return 1
        print("PASS: README.md and CV_RU.md are in sync with data/cv.toml.")
        return 0

    README_EN_PATH.write_text(md_en, encoding="utf-8", newline="\n")
    README_RU_PATH.write_text(md_ru, encoding="utf-8", newline="\n")
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "index.html").write_text(
        render_html(data), encoding="utf-8", newline="\n"
    )

    if not args.skip_pdf:
        compile_pdfs(data, args.typst_bin)

    print(
        "Built README.md, CV_RU.md, site/index.html"
        + ("" if args.skip_pdf else ", and PDFs.")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
