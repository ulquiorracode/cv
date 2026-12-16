// Strict GOST / SFedU Combined Resume Template (Times New Roman, B&W).
// Margins per SFedU / GOST R 7.0.97-2016: left 35mm, top 15mm, right 15mm, bottom 10mm.
// Usage:
//   typst compile templates/cv.typ site/Bobrovskikh_Egor_CV_GOST.pdf --root .

#let data = toml("/data/cv.toml")
#let meta = data.meta

#set document(
  title: meta.full_name + " — " + meta.resume_type + " (ГОСТ)",
  author: meta.full_name,
)

#set page(
  paper: "a4",
  margin: (left: 35mm, top: 15mm, right: 15mm, bottom: 10mm),
)

#set text(
  font: ("Times New Roman", "Liberation Serif", "DejaVu Serif"),
  size: 9.2pt,
  fill: black,
  lang: "ru",
)

#set par(
  justify: true,
  leading: 0.42em,
)

#show link: it => text(fill: black, it)

#let section_heading(title) = {
  v(5pt)
  text(size: 9.8pt, weight: "bold", fill: black, tracking: 0.2pt, upper(title))
  v(1.5pt)
}

// Header block with top-right rectangular portrait
#block(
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

#pad(left: 1.5mm)[
  #section_heading("Ключевые компетенции")
  #list(
    marker: [•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 2pt,
    ..data.skills.map(s => [*#s.category:* #s.items]),
  )

  #section_heading("Опыт работы")
  #for exp in data.experience [
    #list(
      marker: [•],
      tight: true,
      indent: 1pt,
      body-indent: 4pt,
      spacing: 1.6pt,
      [
        *#exp.period | #exp.organization* — #exp.role
        #list(
          marker: [◦],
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

  #section_heading("Портфолио")
  #list(
    marker: [•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 2.2pt,
    ..data.portfolio.map(p => [
      *#p.name* — #link(p.url)[код на GitHub]
      #list(
        marker: [◦],
        tight: true,
        indent: 3pt,
        body-indent: 4pt,
        spacing: 1.1pt,
        [_Стек:_ #p.stack],
        [_Описание:_ #p.description],
      )
    ]),
  )

  #section_heading("Образование")
  #list(
    marker: [•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 1.8pt,
    ..data.education.map(e => [*#e.period* | #e.details]),
  )

  #section_heading("Дополнительно")
  #list(
    marker: [•],
    tight: true,
    indent: 1pt,
    body-indent: 4pt,
    spacing: 1.6pt,
    ..data.additional.map(a => [#a.text]),
  )
]
