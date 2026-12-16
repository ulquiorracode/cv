// ATS-friendly, single-page high-density Systems Engineer CV template.
// Reads `../data/cv.toml` directly (`typst compile templates/cv.typ out.pdf --root . --input lang=en`).

#let data = toml("/data/cv.toml")
#let lang = sys.inputs.at("lang", default: "en")
#let cv = data.at(lang)
#let meta = data.meta

#let accent = rgb("#0f172a")
#let muted = rgb("#475569")
#let rule_color = rgb("#cbd5e1")
#let link_color = rgb("#1d4ed8")

#set document(
  title: cv.name + " — CV (" + upper(lang) + ")",
  author: cv.name,
)

#set page(
  paper: "a4",
  margin: (x: 1.12cm, y: 0.8cm),
)

#set text(
  font: ("Segoe UI", "Liberation Sans", "DejaVu Sans", "Libertinus Serif"),
  size: 8.35pt,
  fill: rgb("#111827"),
  lang: cv.lang_code,
)

#set par(
  justify: false,
  leading: 0.41em,
)

#show link: it => text(fill: link_color, it)

#let section_heading(title) = {
  v(3.4pt)
  text(weight: "bold", size: 9.1pt, fill: accent, tracking: 0.35pt, upper(title))
  v(-3.8pt)
  line(length: 100%, stroke: 0.55pt + rule_color)
  v(1.6pt)
}

// Header
#align(left)[
  #grid(
    columns: (1fr, auto),
    gutter: 8pt,
    [
      #text(size: 17pt, weight: "bold", fill: accent, cv.name) \
      #v(1pt)
      #text(size: 9.6pt, weight: "semibold", fill: muted, cv.title)
    ],
    align(right)[
      #text(size: 8.4pt, fill: muted)[
        #cv.location \
        #link("mailto:" + meta.email)[#meta.email] · #link(meta.telegram_url)[t.me/awpusssy] \
        #link(meta.github_url)[github.com/#meta.github] · #link(meta.site_url)[ulquiorracode.github.io/cv]
      ]
    ],
  )
]

#v(2pt)
#text(size: 8.25pt, fill: rgb("#1e293b"), cv.summary)

// Technical Skills
#section_heading(cv.headings.skills)
#for s in cv.skills [
  #par(hanging-indent: 0pt)[
    *#s.category:* #s.items
  ]
  #v(0.6pt)
]

// Commercial Experience
#section_heading(cv.headings.experience)
#for exp in cv.experience [
  #grid(
    columns: (1fr, auto),
    gutter: 8pt,
    [*#exp.role* — #exp.company],
    text(size: 8.0pt, fill: muted)[#exp.period · #exp.location],
  )
  #v(0.5pt)
  #text(size: 7.9pt, style: "italic", fill: muted)[Stack: #exp.stack]
  #v(1.0pt)
  #list(
    tight: true,
    indent: 3pt,
    body-indent: 4pt,
    spacing: 1.6pt,
    ..exp.bullets.map(b => text(size: 8.2pt, b)),
  )
]

// Open-Source & Systems R&D
#section_heading(cv.headings.projects)
#for proj in cv.projects [
  #grid(
    columns: (1fr, auto),
    gutter: 8pt,
    [*#proj.name* (#link(proj.url)[#proj.url.replace("https://", "")])],
    text(size: 7.85pt, fill: muted)[#proj.stack],
  )
  #v(0.8pt)
  #list(
    tight: true,
    indent: 3pt,
    body-indent: 4pt,
    spacing: 1.5pt,
    ..proj.bullets.map(b => text(size: 8.15pt, b)),
  )
  #v(1.6pt)
]

// Education & Languages
#section_heading(cv.headings.education)
#for edu in cv.education [
  #grid(
    columns: (1fr, auto),
    gutter: 8pt,
    [*#edu.institution* — #edu.degree],
    text(size: 8.0pt, fill: muted)[#edu.period],
  )
]

#section_heading(cv.headings.languages)
#text(size: 8.25pt, cv.languages_inline.text)
