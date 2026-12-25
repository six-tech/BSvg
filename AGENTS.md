# BSvg — Agent Rules & Architecture

Pure-Blood (`caps: []`, zero `unsafe`, zero FFI) retained SVG 1.1/2 parser, lean SVG CSS selector & cascade engine, pre-render DoS layer-pixel estimator, analytic anti-aliased RGBA8 scanline rasterizer (gradients, dashes, clips, masks, patterns, 8 filter primitives, 15 blend modes, inline images, and `<text>`/`<tspan>` via `BFont`), and standalone vector `VectorScene` IR (`to_drawing`).

## Mandatory Blood Skill Rule

**ALWAYS load and follow the Blood and BloodPort skills before writing, editing, or debugging ANY `.blood` or `package.blood` file:**
- Load the installed `blood` skill (`blood/SKILL.md` + `references/{language,errors,traps}.md`) and `bloodport` skill (`bloodport/SKILL.md` + `references/{rust-to-blood-patterns,blood-performance-architecture,blood-0022-traps-and-targets}.md`).
- Use the native `blood` CLI:
  - `blood guide <topic>` (`std`, `language`, `ownership`, `effects`, `packages`, `traps`, `perf`)
  - `blood map --sig pkg/bsvg/src/` / `blood show --docs <sym>`
  - Inner loop: `blood --db .blood/worker-<name> test -k '<pat>' <file>` (always pass `--db` per parallel worker; omit `--db` on `blood pkg *`; use default `.blood/store` for final verification)
  - Finish gate: `blood check`, `blood lint --json pkg/` (**0 findings**), `blood test --all-reaching` and `blood test --release --all-reaching` (**0 failed, 0 skipped, 0 refused**).

## Blood Language Rules (Never Violate)

- **Visibility:** Always write explicit `pub` on exported items/fields and `priv` on internal items/fields. Never leave new definitions bare.
- **Idiomatic Blood:**
  - `let i: u64 = 0; i += 1` (never `let mut`).
  - `@derive(Copy, std.Eq)` on plain `<= 64`-byte value structs/enums (never `copy struct`).
  - `f(mut x)` / `f(move x)` explicit at call sites (dot-call `mut` is automatic).
  - Trailing `needs { ... } fails { ... }` AFTER `-> ReturnType`.
  - `.Some(x)`, `.None`, `.Ok(x)`, `.Err(e)` (never `Option.Some { value: x }`).
  - `//` and `///` comments ONLY (`/* */` is a syntax error).
  - No `as` casts — use `.to_u64()`, `.to_i64()`, `.to_u32()`, `.to_u8()`, `.to_f32()`, `.to_f64()`.
  - Zero `unsafe`, zero C/Rust FFI (`allow_ffi: false`), zero `Tinto` dependency.
  - Never call `str.clear()` in pure code/tests (use `""` or `std.bytes.Bytes.clear()`).
  - Use `std.SecureMap.with_key(SipKey)` for all untrusted SVG ID tables and CSS maps (never unseeded `std.Map`).
  - Keep `pkg/bsvg/package.blood` strictly `caps: []` with NO `batches:` and NO `main`.
  - Name benchmark files `benches/*_benches_tests.blood` and place `@budget(max_heap_allocs: 0)` only on private test wrapper functions.

## Blood-Native Performance & Security Principles

- **Pre-Allocation DoS Gate Law:** Always run `check_text` (`MAX_BYTES = 16 MiB`, `MAX_TEXT_CHARS = 64 KiB`, `MAX_DEPTH = 1024`, `MAX_VISITS = 1M`) and `estimate_layer_pixels` BEFORE allocating raster buffers.
- **Zero-Alloc Icon Path:** Reuse scratch `SvgContext` buffers across repeated icon rasterizations and lock with `@budget(max_heap_allocs: 0)` in private test wrappers.
- **Never weaken visual diff tolerances:** Keep `pkg/image` `image.diff` parity at `<= ±1 LSB` (`DiffOptions.within(1)`) against `resvg` reference PNGs.

## Workspace & Module Map

- `pkg/bsvg` (`namespace bsvg`, `caps: []`, `deps: [bfont, xml, color, image]`):
  - `src/types.blood` — Frozen shared contract types (`SvgError`, `SvgSize`, `Raster`, `Transform2D`, `BlendMode`, `VectorPaint`, `VectorStroke`, `VectorOp`, `VectorScene`).
  - `src/sniff.blood` — `.svg` and gzip `.svgz` sniffing + `svg_browser_only` diagnostics.
  - `src/css.blood` — Lean pure-Blood SVG CSS parser & Selectors L3/L4 matcher (zero `blood-web` dep).
  - `src/dom.blood` & `src/parse.blood` — Flat-slab `Vec<SvgNode>` DOM, dual ID tables, `<defs>`/`<use>`/`<tref>` expansion, intrinsic `size()`.
  - `src/dos.blood` — `check_text` & `estimate_layer_pixels` pre-render budgets.
  - `src/path.blood` & `src/stroke.blood` — SVG path `d`, shapes, `stroke-dasharray`/`stroke-dashoffset`, joins/caps.
  - `src/paint.blood` & `src/text.blood` — Linear/radial gradients, `<pattern>`, and `<text>`/`<tspan>` via `BFont`.
  - `src/filter.blood`, `src/blend.blood`, `src/raster.blood` — 8 filter primitives, 15 blend modes, clips, masks, inline images, analytic AA scanline rasterizer, reusable `SvgContext`.
  - `src/vector.blood` — Standalone `to_drawing(source) -> VectorScene`.

## Verification Standard

- Gate: `blood check`, `blood lint --json pkg/` (`0` findings), `blood test --all-reaching`, `blood test --release --all-reaching`, `blood build --target wasm32-unknown-unknown --emit cdylib pkg/bsvg`, and `python tools/check_core_size.py`.
- Prohibited dependencies: NEVER depend on `adonm/blood-web`, `OneNoted/blood-galley`, `adonm/blood-font-raster`, or `Tinto`.

## Releases (BloodyRelease)

Configured by `bloody-release.toml` (`version_group = "bsvg"`, tag `vX.Y.Z` owned by `bsvg`). Use Conventional Commits (`feat:`, `fix:`, `perf:`, `feat!:`).
