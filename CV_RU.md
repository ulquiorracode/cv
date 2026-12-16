# Егор Бобровских

> **Systems & Low-Level Rust Engineer · Backend & Infrastructure**

[![Web CV](https://img.shields.io/badge/Web_CV-GitHub_Pages-0f172a?logo=github)](https://ulquiorracode.github.io/cv/) [![PDF EN](https://img.shields.io/badge/PDF-English_CV-1d4ed8?logo=adobeacrobatreader)](https://ulquiorracode.github.io/cv/Egor_Bobrovskikh_CV_EN.pdf) [![PDF RU](https://img.shields.io/badge/PDF-Русское_Резюме-2563eb?logo=adobeacrobatreader)](https://ulquiorracode.github.io/cv/Egor_Bobrovskikh_CV_RU.pdf) [![CI](https://github.com/ulquiorracode/cv/actions/workflows/ci.yml/badge.svg)](https://github.com/ulquiorracode/cv/actions/workflows/ci.yml)

**Язык:** [English version (README.md)](README.md) | Русский

- **Location:** Россия (МСК, UTC+3) · Удаленно (Remote)
- **Contacts:** [bobrovskihegor6@yandex.ru](mailto:bobrovskihegor6@yandex.ru) · [Telegram (@awpusssy)](https://t.me/awpusssy) · [github.com/ulquiorracode](https://github.com/ulquiorracode)

Системный инженер-разработчик с фокусом на mechanical sympathy, zero-copy бинарные форматы, zero-allocation горячие пути, lock-free конкурентность и детерминированные движки на безопасном Rust, а также с коммерческим опытом Backend и DevOps разработки на стеке .NET 10. Автор и мейнтейнер Open-Source экосистем (IPAtlas, Stitch SMA, GoldSrc.rs / GoldSrcHub, FlatFormats).

## Технический стек

- **Языки программирования:** Rust (2021/2024, no_std, unsafe/C-ABI FFI, SIMD), C# (.NET 10 LTS), C/C++ (ABI interop), Python, SQL, WGSL, Bash
- **Системное программирование:** Zero-copy mmap, SoA и выравнивание по кэш-линиям (64B), мономорфные пайплайны, lock-free SPSC буферы, Wasmtime (WASM), Criterion, dhat, cargo-llvm-lines
- **Backend и базы данных:** ASP.NET Core Web API, Clean Architecture, EF Core, PostgreSQL 16, Redis 7, Axum / Tower, асинхронная интеграция с FastAPI, OpenAPI 3.1
- **DevOps и инфраструктура:** Docker Compose, Nginx (TLS/HSTS/CSP), GitHub Actions CI/CD, Testcontainers, администрирование Linux, автобэкапы и восстановление БД, ChatOps

## Коммерческий опыт

### Инженер-стажер — Backend & DevOps (Full-Time) — Платформа технологии (IT_ONE / IT_1)

*Октябрь 2026 – н.в. · Удаленно (МСК)* | **Stack:** `.NET 10 LTS, ASP.NET Core, EF Core, PostgreSQL 16, Redis 7, FastAPI, Docker Compose, Nginx, GitHub Actions`

- Разработал ключевые модули ядра на .NET 10 для платформы симуляции технических AI-интервью InterSim по принципам Clean Architecture: аутентификация Argon2id + JWT, оптимистичные блокировки (HTTP 409), идемпотентная обработка ответов сессии и генерация контрактов OpenAPI 3.1.
- Реализовал Anti-Corruption Layer для интеграции .NET 10 API с асинхронным Python/FastAPI сервисом LLM-оценки с политиками экспоненциальных ретраев, изоляцией таймаутов и полным аудит-логированием вызовов LLM в PostgreSQL.
- Выстроил production-инфраструктуру из 6 изолированных контейнеров Docker Compose за Nginx reverse-proxy (TLS/HSTS/CSP), zero-downtime скрипты деплоя, ежедневные бэкапы PostgreSQL с 14-дневной ротацией и проверкой восстановления, интеграционные тесты на Testcontainers в CI и Telegram ChatOps-бота мониторинга.

## Open-Source и системные R&D проекты

### [IPAtlas — Zero-Copy GeoIP и движок детекции Proxy/VPN угроз](https://github.com/ulquiorracode/ipatlas)

**Stack:** `Rust, mmap, C-ABI, Axum, Python/Go FFI`

- Спроектировал плоскую бинарную БД с memory-mapped (mmap) поиском, объединяющую геолокацию (IP2Location/MaxMind) и фиды угроз (IP2Proxy) с задержкой одиночного запроса 68 нс (0.07 мкс) и нулем аллокаций в куче.
- Реализовал zero-alloc C-ABI биндинги (C/C++/Nginx/Envoy), SDK для Python (чистый ctypes) и Go (cgo), drop-in совместимость с крейтом maxminddb, middleware для Axum/Actix и sidecar-сервис с метриками Prometheus.

### [Stitch Ecosystem — Мономорфная U-Cycle архитектура пайплайнов (SMA)](https://github.com/stitch-rs)

**Stack:** `Rust, no_std, Lock-Free IPC, Columnar Layouts`

- Разработал zero-cost системный фреймворк (stitch, stitch-data, stitch-channel, stitch-wire), заменяющий динамическую диспетчеризацию (`Box<dyn>`) мономорфной U-cycle композицией на этапе компиляции, колоночными структурами с выравниванием 64 байта и lock-free SPSC кольцевым транспортом в разделяемой памяти.

### [GoldSrc.rs, GoldSrcHub & FlatFormats — Игровой движок и Zero-Copy форматы](https://github.com/goldhub-rs)

**Stack:** `Rust, Bevy ECS, Wasmtime, WGSL, BLAKE3, mmap`

- Спроектировал модульный clean-room движок Half-Life 1 / Counter-Strike 1.6 со 128 Гц детерминированной физикой и WASM/C-ABI платформой плагинов с горячей перезагрузкой: 2.35 нс на диспетчеризацию SMA-кадра (0 байт аллокаций в горячем цикле по dhat) и сокращение LLVM IR на 40.8% за счет мономорфизации.
- Реализовал CPU Frustum + BSP PVS отсечение видимости за 11.44 мкс, батчинг 512 декалей в SoA-массиве за 19.88 мкс и zero-copy конвейер ресурсов на BLAKE3 + memmap2 (.ghbsp/.ghmdl/.ghwav) с ускорением теплой загрузки в 13–66 раз.

### [Системные Rust-крейты, Crash Analyzer и компилятор языка Cast](https://github.com/ulquiorracode)

**Stack:** `Rust, PE/ELF/Minidump, SIMD, Compilers`

- Опубликовал семейство низкоуровневых библиотек: statefs-rs (транзакционная in-memory VFS со снапшотами), silicon-kit-rs (топология кэшей CPU, детекция SIMD и CRC32-C), abi-barrier и proc-safety-rs (изоляция сбоев на C-FFI границе), wire-ring-rs, narrow-ptr-rs (16/32-битные относительные указатели), odd-int-rs и modtree-rs.
- Разработал crash-analyzer (анализатор Windows Minidump, Linux ELF core-дампов и ABI соглашений о вызовах) и Cast (экспериментальный системный язык программирования из 14 ключевых слов с алгебраическими эффектами и моделью владения, транспилируемый в Rust/LLVM).

## Образование

- **Южный федеральный университет (ЮФУ), ИВТиПТ** — Бакалавриат, 09.03.03 «Прикладная информатика» · 2 курс (*2025 – 2029 (ожидается)*)

## Языки

- Русский — родной · Английский — B2 (Upper-Intermediate, техническая документация и инженерная коммуникация)
