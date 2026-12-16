# Egor Bobrovskikh

> **Systems & Low-Level Rust Engineer · Backend & Infrastructure**

[![Web CV](https://img.shields.io/badge/Web_CV-GitHub_Pages-0f172a?logo=github)](https://ulquiorracode.github.io/cv/) [![PDF EN](https://img.shields.io/badge/PDF-English_CV-1d4ed8?logo=adobeacrobatreader)](https://ulquiorracode.github.io/cv/Egor_Bobrovskikh_CV_EN.pdf) [![PDF RU](https://img.shields.io/badge/PDF-Русское_Резюме-2563eb?logo=adobeacrobatreader)](https://ulquiorracode.github.io/cv/Egor_Bobrovskikh_CV_RU.pdf) [![CI](https://github.com/ulquiorracode/cv/actions/workflows/ci.yml/badge.svg)](https://github.com/ulquiorracode/cv/actions/workflows/ci.yml)

**Language:** English | [Русская версия (CV_RU.md)](CV_RU.md)

- **Location:** Russia (UTC+3 / MSK) · Remote
- **Contacts:** [bobrovskihegor6@yandex.ru](mailto:bobrovskihegor6@yandex.ru) · [Telegram (@awpusssy)](https://t.me/awpusssy) · [github.com/ulquiorracode](https://github.com/ulquiorracode)

Systems software engineer focused on mechanical sympathy, zero-copy binary formats, zero-allocation hot paths, lock-free concurrency, and deterministic runtime engines in safe Rust, backed by commercial .NET 10 backend and DevOps engineering experience. Creator and maintainer of open-source systems ecosystems (IPAtlas, Stitch SMA, GoldSrc.rs / GoldSrcHub, FlatFormats).

## Technical Skills

- **Languages:** Rust (2021/2024, no_std, unsafe/C-ABI FFI, SIMD), C# (.NET 10 LTS), C/C++ (ABI interop), Python, SQL, WGSL, Bash
- **Systems & Performance:** Zero-copy mmap, SoA & 64B cache-line alignment, monomorphic pipelines, lock-free SPSC rings, Wasmtime (WASM), Criterion, dhat, cargo-llvm-lines
- **Backend & Storage:** ASP.NET Core Web API, Clean Architecture, EF Core, PostgreSQL 16, Redis 7, Axum / Tower, FastAPI async integration, OpenAPI 3.1
- **DevOps & Infrastructure:** Docker Compose, Nginx (TLS/HSTS/CSP), GitHub Actions CI/CD, Testcontainers, Linux administration, automated DB backup/recovery, ChatOps

## Experience

### Software Engineer Intern — Backend & DevOps (Full-Time) — Platform Technologies (IT_ONE / IT_1)

*Oct 2026 – Present · Remote (MSK)* | **Stack:** `.NET 10 LTS, ASP.NET Core, EF Core, PostgreSQL 16, Redis 7, FastAPI, Docker Compose, Nginx, GitHub Actions`

- Engineered core .NET 10 backend modules for InterSim (an AI technical interview simulation platform) under Clean Architecture, delivering Argon2id + JWT auth, optimistic concurrency control (HTTP 409), idempotent session turn handling, and OpenAPI 3.1 contracts.
- Built an Anti-Corruption Layer integrating the .NET 10 core with an asynchronous Python/FastAPI LLM evaluation service, featuring exponential backoff retries, timeout isolation, and full PostgreSQL audit logging of LLM invocations.
- Owned unified multi-container infrastructure (6 isolated Docker Compose services behind an Nginx TLS/HSTS/CSP reverse proxy), zero-downtime rollout scripts, 14-day rotated PostgreSQL backup/restore automation, Testcontainers CI suites, and a whitelisted Telegram ChatOps operations bot.

## Open-Source & Systems R&D

### [IPAtlas — Zero-Copy GeoIP & Proxy/VPN Threat Engine](https://github.com/ulquiorracode/ipatlas)

**Stack:** `Rust, mmap, C-ABI, Axum, Python/Go FFI`

- Designed a flat memory-mapped binary search database fusing IP2Location/MaxMind geolocation with IP2Proxy threat feeds, achieving 68 ns (0.07 µs) single-query lookup latency with zero heap allocations.
- Shipped zero-alloc C-ABI bindings (C/C++/Nginx/Envoy), pure-ctypes Python and cgo Go SDKs, a drop-in maxminddb compatibility crate, Axum/Actix middleware, and a Prometheus-instrumented sidecar server.

### [Stitch Ecosystem — Monomorphic U-Cycle Pipeline Architecture (SMA)](https://github.com/stitch-rs)

**Stack:** `Rust, no_std, Lock-Free IPC, Columnar Layouts`

- Authored a zero-cost systems framework (stitch, stitch-data, stitch-channel, stitch-wire) replacing dynamic trait-object vtables (`Box<dyn>`) with monomorphic U-cycle composition, 64-byte cache-aligned columnar tables, and lock-free shared-memory SPSC ring transport.

### [GoldSrc.rs, GoldSrcHub & FlatFormats — Clean-Room Engine & Binary Formats](https://github.com/goldhub-rs)

**Stack:** `Rust, Bevy ECS, Wasmtime, WGSL, BLAKE3, mmap`

- Architected a modular Half-Life 1 / Counter-Strike 1.6 engine, 128 Hz deterministic physics kernel, and hot-reload WASM/C-ABI plugin platform: 2.35 ns SMA frame dispatch (0 B hot-loop heap allocations verified via dhat) and -40.8% LLVM IR reduction via monomorphization.
- Implemented 11.44 µs CPU Frustum + BSP PVS visibility culling, 19.88 µs 512-slot SoA decal batching, and BLAKE3-keyed memmap2 zero-copy asset pipelines (.ghbsp/.ghmdl/.ghwav) yielding 13x–66x warm load speedups.

### [Low-Level Rust Systems Crates, Crash Analyzer & Cast Language R&D](https://github.com/ulquiorracode)

**Stack:** `Rust, PE/ELF/Minidump, SIMD, Compilers`

- Published focused mechanical-sympathy crates: statefs-rs (transactional in-memory VFS with snapshots), silicon-kit-rs (CPU cache/SIMD topology & CRC32-C), abi-barrier & proc-safety-rs (FFI fault barriers), wire-ring-rs, narrow-ptr-rs (16/32-bit relative pointers), odd-int-rs (sub-byte bit-packed integers), and modtree-rs.
- Built crash-analyzer (Windows Minidump, Linux ELF core, and calling-convention ABI inspector) and Cast (an experimental 14-keyword systems programming language with algebraic effects and Rust ownership transpiling to Rust/LLVM).

## Education

- **Southern Federal University (SFedU), IHTP (IVTiPT)** — B.Sc. in Applied Informatics (09.03.03) · 2nd-Year Undergraduate (*2025 – 2029 (Expected)*)

## Languages

- Russian — Native · English — B2 (Upper-Intermediate, technical documentation & engineering communication)
