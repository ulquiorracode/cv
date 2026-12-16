# Бобровских Егор Дмитриевич

> **Комбинированное резюме** · Инженер-программист (Rust / C# .NET 10, Backend & Systems)

[![Web CV](https://img.shields.io/badge/Web_CV-GitHub_Pages-0d5c8c?logo=github)](https://ulquiorracode.github.io/cv/) [![PDF Styled](https://img.shields.io/badge/PDF-Styled_(ЮФУ)-0a3d5c?logo=adobeacrobatreader)](https://ulquiorracode.github.io/cv/Bobrovskikh_Egor_CV_Styled.pdf) [![PDF GOST Plain](https://img.shields.io/badge/PDF-ГОСТ_Plain-334155?logo=adobeacrobatreader)](https://ulquiorracode.github.io/cv/Bobrovskikh_Egor_CV_GOST_Plain.pdf) [![CI](https://github.com/ulquiorracode/cv/actions/workflows/ci.yml/badge.svg)](https://github.com/ulquiorracode/cv/actions/workflows/ci.yml)

- **Специализация:** Инженер-программист (Rust / C# .NET 10, Backend & Systems)
- **Предпочтения по работе:** полная занятость; удалённо по РФ (МСК, UTC+3, предпочтительно) или гибрид / офис
- **Контакты:** Почта: [bobrovskihegor6@yandex.ru](mailto:bobrovskihegor6@yandex.ru) · Telegram: [t.me/awpusssy](https://t.me/awpusssy) · GitHub: [github.com/ulquiorracode](https://github.com/ulquiorracode)

## Ключевые компетенции

- **Языки программирования:** Rust (2021/2024, no_std, unsafe/C-ABI FFI, SIMD), C# (.NET 10 LTS), C/C++, Python, SQL, Bash
- **Системная разработка:** Zero-copy (mmap), SoA и выравнивание по кэш-линиям (64B), lock-free SPSC-буферы, WebAssembly (Wasmtime), профилирование (Criterion, dhat, cargo-llvm-lines)
- **Backend и СУБД:** ASP.NET Core Web API, Clean Architecture, EF Core, PostgreSQL 16, Redis 7, Axum / Tower, интеграция с FastAPI, OpenAPI 3.1
- **DevOps и инструменты:** Git, Docker Compose, Nginx (TLS/HSTS/CSP), GitHub Actions CI/CD, Testcontainers, Linux, автобэкапы и восстановление БД, ChatOps
- **Иностранные языки:** Английский — B2 (Upper-Intermediate, техническая документация и инженерная переписка); Русский — родной

## Опыт работы

- **Октябрь 2026 — н.в. | Платформа технологии (IT_ONE / IT_1)** — инженер-стажёр (Backend & DevOps, full-time), проект InterSim
  - *Стек:* `.NET 10 LTS, ASP.NET Core, EF Core, PostgreSQL 16, Redis 7, FastAPI, Docker Compose, Nginx, GitHub Actions`
  - *Результат:* разработка серверного ядра платформы AI-интервью по Clean Architecture (Argon2id + JWT, оптимистичные блокировки HTTP 409, OpenAPI 3.1), Anti-Corruption Layer для асинхронного FastAPI LLM-сервиса с аудит-логированием; настройка 6 контейнеров Docker Compose за Nginx (TLS/HSTS/CSP), zero-downtime деплой, 14-дневная ротация бэкапов PostgreSQL, Testcontainers CI и Telegram ChatOps-бот.

## Портфолио

- **IPAtlas — Zero-Copy GeoIP и детекция Proxy/VPN угроз** — [код на GitHub](https://github.com/ulquiorracode/ipatlas)
  - *Стек:* `Rust, mmap, C-ABI, Axum, Python (ctypes) / Go (cgo)`
  - *Описание:* плоская бинарная БД с memory-mapped поиском (68 нс на запрос, 0 аллокаций в куче), C-ABI для Nginx/Envoy, drop-in совместимость с maxminddb и sidecar-сервис с Prometheus.
- **Stitch Ecosystem (SMA) — мономорфный U-Cycle фреймворк** — [код на GitHub](https://github.com/stitch-rs)
  - *Стек:* `Rust, no_std, Lock-Free IPC, колоночные структуры`
  - *Описание:* zero-cost архитектура пайплайнов без динамической диспетчеризации (`Box<dyn>`), выравнивание по кэш-линиям 64 байта и lock-free SPSC кольцевой транспорт.
- **GoldSrc.rs, GoldSrcHub & FlatFormats — игровой движок и бинарные форматы** — [код на GitHub](https://github.com/goldhub-rs)
  - *Стек:* `Rust, Bevy ECS, Wasmtime, WGSL, BLAKE3, mmap`
  - *Описание:* clean-room движок HL1/CS 1.6 со 128 Гц физикой и hot-reload WASM-плагинами: 2.35 нс на кадр (0 B аллокаций по dhat), -40.8% LLVM IR, PVS-куллинг за 11.44 мкс и ускорение загрузки ресурсов в 13–66 раз.
- **Системные Rust-крейты, Crash Analyzer и компилятор Cast** — [код на GitHub](https://github.com/ulquiorracode)
  - *Стек:* `Rust, PE/ELF/Minidump, SIMD, C# (.NET 10)`
  - *Описание:* библиотеки statefs-rs, silicon-kit-rs, abi-barrier, proc-safety-rs, wire-ring-rs, narrow-ptr-rs, odd-int-rs; утилиты crash-analyzer (Windows Minidump / Linux ELF) и device-remover; экспериментальный системный язык Cast (транспиляция в Rust/LLVM).

## Образование

- **2025 — 2029** | Южный федеральный университет (ЮФУ), ИВТиПТ — 09.03.03 «Прикладная информатика», бакалавриат, очная форма (2 курс)
- **2014 — 2025** | МБОУ лицей №4 им. проф. Е.А. Котенко, г. Ейск — среднее общее образование

## Дополнительно

- Военная служба: не служил
- Медицинская страховка: полис ОМС
