// SFedU / GOST Combined Resume Template (1:1 Styled + Strict Plain GOST).
// Margins per SFedU / GOST R 7.0.97-2016: left 35mm, top 15mm, right 15mm, bottom 10mm.
// Usage:
//   typst compile templates/cv.typ site/Bobrovskikh_Egor_CV_Styled.pdf --root . --input style=styled
//   typst compile templates/cv.typ site/Bobrovskikh_Egor_CV_GOST_Plain.pdf --root . --input style=plain

#let data = toml("/data/cv.toml")
#let meta = data.meta
#let style_mode = sys.inputs.at("style", default: "styled")
#let is_styled = style_mode == "styled"

#let primary = if is_styled { rgb("#0d5c8c") } else { black }
#let dark_accent = if is_styled { rgb("#0a3d5c") } else { black }
#let muted = if is_styled { rgb("#5a7a8f") } else { black }
#let rule_light = if is_styled { rgb("#c5d9e8") } else { rgb("#999999") }
#let rule_faint = if is_styled { rgb("#e2ecf3") } else { rgb("#cccccc") }
#let body_color = if is_styled { rgb("#1c1c1c") } else { black }

#set document(
  title: meta.full_name + " — " + meta.resume_type + if is_styled { " (Styled)" } else { " (ГОСТ Plain)" },
  author: meta.full_name,
)

#set page(
  paper: "a4",
  margin: (left: 35mm, top: 15mm, right: 15mm, bottom: 10mm),
)

#set text(
  font: if is_styled {
    ("Segoe UI", "Liberation Sans", "DejaVu Sans")
  } else {
    ("Times New Roman", "Liberation Serif", "DejaVu Serif")
  },
  size: if is_styled { 8.55pt } else { 9.2pt },
  fill: body_color,
  lang: "ru",
)

#set par(
  justify: not is_styled,
  leading: if is_styled { 0.44em } else { 0.42em },
)

#show link: it => if is_styled {
  text(fill: primary, it)
} else {
  text(fill: black, it)
}

#let section_heading(title) = {
  if is_styled {
    v(4.5pt)
    text(size: 8.9pt, weight: "semibold", fill: primary, tracking: 0.4pt, upper(title))
    v(-3.6pt)
    line(length: 100%, stroke: 0.75pt + rule_light)
    v(1.8pt)
  } else {
    v(5pt)
    text(size: 9.8pt, weight: "bold", fill: black, tracking: 0.2pt, upper(title))
    v(1.5pt)
  }
}

// Header block
#if is_styled {
  block(
    width: 100%,
    below: 3.5mm,
    inset: (bottom: 3.2mm),
    stroke: (bottom: 1.5pt + primary),
    grid(
      columns: (auto, 1fr),
      gutter: 5.5mm,
      align: (top, top),
      box(
        width: 26mm,
        height: 26mm,
        radius: 50%,
        clip: true,
        stroke: 1.6pt + primary,
        image("/" + meta.photo_path, width: 100%, height: 100%, fit: "cover"),
      ),
      [
        #text(size: 7.4pt, fill: muted, tracking: 0.6pt, upper(meta.resume_type)) \
        #v(0.8pt)
        #text(size: 13.5pt, weight: "bold", fill: dark_accent, meta.full_name) \
        #v(2pt)
        #text(size: 8.6pt)[
          #text(weight: "semibold", fill: primary)[Специализация:] #meta.specialization \
          #text(weight: "semibold", fill: primary)[Предпочтения по работе:] #meta.work_preferences
        ]
        #v(1.8pt)
        #line(length: 100%, stroke: 0.6pt + rule_faint)
        #v(1.6pt)
        #text(size: 8.3pt)[
          #text(fill: primary)[•] Почта: #link("mailto:" + meta.email)[#meta.email]
          #h(6pt)
          #text(fill: primary)[•] Telegram: #link(meta.telegram_url)[#meta.telegram]
          #h(6pt)
          #text(fill: primary)[•] GitHub: #link(meta.github_url)[github.com/#meta.github]
        ]
      ],
    ),
  )
} else {
  block(
    width: 100%,
    below: 3mm,
    grid(
      columns: (1fr, auto),
      gutter: 5mm,
      align: (top, top),
      [
        #text(size: 12.5pt, weight: "bold", meta.full_name) \
        #v(2pt)
        #text(size: 9.4pt)[
          *Специализация:* #meta.specialization \
          *Предпочтения по работе:* #meta.work_preferences \
          *Контакты:* Почта: #link("mailto:" + meta.email)[#meta.email]; Telegram: #link(meta.telegram_url)[#meta.telegram]; GitHub: #link(meta.github_url)[github.com/#meta.github]
        ]
      ],
      box(
        width: 24mm,
        height: 32mm,
        clip: true,
        stroke: 0.4pt + black,
        image("/" + meta.photo_path, width: 100%, height: 100%, fit: "cover"),
      ),
    ),
  )
}

#pad(left: 1.5mm)[
  // 1. Key Competencies
  #section_heading("Ключевые компетенции")
  #list(
    marker: text(fill: primary)[•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 2pt,
    ..data.skills.map(s => [#text(weight: "bold", fill: dark_accent)[#s.category:] #s.items]),
  )

  // 2. Commercial Experience
  #section_heading("Опыт работы")
  #for exp in data.experience [
    #list(
      marker: text(fill: primary)[•],
      tight: true,
      indent: 1pt,
      body-indent: 4pt,
      spacing: 1.6pt,
      [
        #text(weight: "bold", fill: dark_accent)[#exp.period | #exp.organization] — #exp.role
        #list(
          marker: text(fill: primary)[◦],
          tight: true,
          indent: 3pt,
          body-indent: 4pt,
          spacing: 1.3pt,
          [_Стек:_ #exp.stack],
          [_Результат:_ #exp.result],
        )
      ],
    )
  ]

  // 3. Portfolio
  #section_heading("Портфолио")
  #list(
    marker: text(fill: primary)[•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 2.2pt,
    ..data.portfolio.map(p => [
      #text(weight: "bold", fill: dark_accent)[#p.name] — #link(p.url)[код на GitHub]
      #list(
        marker: text(fill: primary)[◦],
        tight: true,
        indent: 3pt,
        body-indent: 4pt,
        spacing: 1.1pt,
        [_Стек:_ #p.stack],
        [_Описание:_ #p.description],
      )
    ]),
  )

  // 4. Education
  #section_heading("Образование")
  #list(
    marker: text(fill: primary)[•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 1.8pt,
    ..data.education.map(e => [#text(weight: "bold", fill: dark_accent)[#e.period] | #e.details]),
  )

  // 5. Additional Information (SFedU / GOST rubric)
  #section_heading("Дополнительно")
  #list(
    marker: text(fill: primary)[•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 1.6pt,
    ..data.additional.map(a => [#a.text]),
  )
]
