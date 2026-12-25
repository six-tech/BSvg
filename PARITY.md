# BSvg — Parity & Provenance Ledger

Pure-Blood (`caps: []`, zero `unsafe`, zero FFI) replacement for legacy `resvg` (`usvg` + `tiny-skia` + `fontdb` + `harfrust`) and `simplecss`.

## Pinned Dependencies & Reference Parity Targets

| Component | Source / Reference | Version / Pin | License | Role in `BSvg` |
| --- | --- | --- | --- | --- |
| `bfont` | Sibling `six-tech/BFont` (`pkg/bfont`) | `0.1.0` (workspace pre-publish; `.Git v0.1.0` post-publish) | MIT / Apache-2.0 | `<text>`/`<tspan>` shaping (`bfont_shape`), `FontDatabase`, vector `PathOp` outlines |
| `xml`, `color`, `image` | `anomalyco/blood` (`.Blood` deps) | Blood `0.0.22` | Apache-2.0 / MIT | Bounded XML 1.0 scanning, color science, inline `data:image/*` probing/decoding & `image.diff` |
| `resvg` CLI (offline oracle) | `https://github.com/linebender/resvg` | `0.49.0` | Apache-2.0 / MIT | Offline reference PNG generation (`tools/gen_resvg_refs.py`, ±1 LSB parity oracle) |

## Explicit Permanent Exclusions (Prohibited Dependencies)

- **`adonm/blood-web` (`pkg/css`)** — Excluded (coupled to HTML DOM; replaced by lean ~600–900 LOC pure-Blood SVG CSS parser & Selectors L3/L4 matcher).
- **`OneNoted/blood-galley` & `adonm/blood-font-raster`** — Excluded.
- **Zero `Tinto` dependency** — `BSvg` emits standalone `VectorScene` / `VectorOp` IR; `Tinto: pkg/tinto_media` maps to `tinto.core.canvas.Drawing`.

## Curated Fixture Provenance & License Ledger (`pkg/bsvg/tests/fixtures/`)

| Fixture Set | Count | Coverage | Provenance & License |
| --- | --- | --- | --- |
| `legacy_{half_alpha,icon,logo,text}.svg` | 4 | Legacy SVG sniff, DOCTYPE, viewBox, half-alpha, `<text>` (`legacy_text.svg` uses `"SVG"` text for clean zero-legacy-identifier hygiene) | Adapted from internal legacy SVG testdata (MIT / Apache-2.0) |
| `01_*.svg` .. `08_*.svg` | 8 | Rounded rects, circles/ellipses, polygons/polylines/lines, cubic/quad/arc paths, nested transforms, `preserveAspectRatio`, `evenodd` | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `09_*.svg` .. `15_*.svg` | 7 | `<style>` element/class/id selectors, specificity cascade, combinators/attr, inline override, `hsl()`/`hsla()`/`currentColor`, `url(#id) fallback`, quirks & `inherit` | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `16_*.svg` .. `22_*.svg` | 7 | `<linearGradient>` & `<radialGradient>` (`fx`/`fy`/`fr`, `spreadMethod`, `gradientTransform`, `href` inheritance) | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `23_*.svg` .. `27_*.svg` | 5 | `stroke-dasharray`, `stroke-dashoffset`, `butt`/`round`/`square` caps, `miter`/`round`/`bevel` joins, stroke opacity | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `28_*.svg` .. `31_*.svg` | 4 | `<clipPath>` basic, nested, `evenodd`, `objectBoundingBox` | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `32_*.svg` .. `36_*.svg` | 5 | Luminance & alpha `<mask>`, checker & rotated `<pattern>`, nested `<defs>`/`<use>` | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `37_*.svg` .. `44_*.svg` | 8 | All 8 `<filter>` primitives (`feGaussianBlur`, `feDropShadow`, `feOffset`, `feColorMatrix`, `feBlend`, `feComposite`, `feFlood`, `feMerge`) | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `45_*.svg` .. `48_*.svg` | 4 | All 15 CSS `mix-blend-mode`s | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `49_*.svg` .. `50_*.svg` | 2 | Inline `data:image/png;base64,...` (unclipped & clipped/scaled) | Authored for `BSvg` via `tools/gen_resvg_refs.py` (MIT / Apache-2.0) |
| `51_*.svg` .. `54_*.svg` | 4 | `<text>` & `<tspan>` (`dx`/`dy`, `text-anchor`, Inter & JetBrains Mono) | Authored for `BSvg` using SIL OFL 1.1 fonts (`Inter`, `JetBrains Mono`) |
| `55_compressed_icon.svgz` | 1 | Gzipped `.svgz` sniffing & rendering | Deterministic gzip of `legacy_icon.svg` |
| `dos/*.svg` | 6 | `<use>` bomb, huge filter budget bomb, `> 64 KiB` text bomb, disallowed `data:image/svg+xml`, external `<image>`, `<animate>`/`@keyframes`/`<foreignObject>` warnings | Authored for `BSvg` DoS & diagnostic gates (MIT / Apache-2.0) |
| `refs/*.png` | 59 | Deterministic `resvg 0.49.0` reference PNGs (`--skip-system-fonts --use-fonts-dir ../BFont/pkg/bfont/tests/fixtures`) | Generated offline by `tools/gen_resvg_refs.py` |

## Wave Parity Checklist

- [x] **Wave 0 (`REQ-01`, `REQ-02`, `REQ-04`):** Repo scaffold, frozen `types.blood`, 59 curated SVG/SVGZ fixtures + 6 DoS fixtures + 59 `resvg 0.49.0` reference PNGs.
- [x] **Wave 1B (`REQ-10`):** `.svg`/`.svgz` sniff (`SNIFF_INFLATED = 4096`, UTF-8 BOM, XML decl, comments, `<!DOCTYPE [...]>`), `svg_browser_only` static diagnostics, lean pure-Blood SVG CSS parser & Selectors L3/L4 matcher (`simplecss` quirks, `hsl()`/`hsla()`, `url(#id) fallback`, `inherit`, zero `blood-web`).
- [x] **Wave 1B (`REQ-11`):** Flat-slab retained DOM (`Vec<SvgNode>`, `NodeId`), dual `std.SecureMap.with_key` ID tables (first-id-wins & last-id-wins), `<defs>`/`<use>`/`<tref>` cycle/depth guards, intrinsic `size()` & `reported_size()`, exact pre-render `check_text` & `estimate_layer_pixels` DoS gates.
- [x] **Wave 1B (`REQ-12`):** Full 9-capability analytic AA scanline rasterizer (exact `tiny-skia 0.12.0` fixed-point `SkEdge` + `EdgeClipper` + `walk_edges`/`SuperBlitter` + `lowp`/`highp` blitting, exact `f32` `tiny-skia-path 0.12.0` `PathDasher` + `PathStroker`, exact `resvg 0.49.0` 5-step Kovesi `box_blur` + 4-step `iir_blur` + `sRGB`/`linearRGB` filters, 15 `mix-blend-mode`s, inline `data:image/*`, `<text>`/`<tspan>` via `BFont`), passing **59 / 59** fixtures under strict `image.diff(..., DiffOptions.within(1))` (`0` waivers, `0` tolerance weakening).
- [x] **Wave 1B (`REQ-13`):** `to_drawing()` / `to_drawing_with_fit()` standalone `VectorScene` IR (zero `Tinto` dependency, `MAX_VECTOR_OPS = 1_048_576`) + `@budget(max_heap_allocs: 0)` reusable `SvgContext` icon proof in `--release`.
- [x] **Wave 1B (`REQ-14`):** `benches/bsvg_benches_tests.blood`, `wasm32-unknown-unknown --emit cdylib` (`2,813 B` probe), `tools/check_core_size.py`, and full Blood `0.0.22` finish gate (`blood check`, `blood lint --json` = `0` findings, dev & `--release` `blood test --all-reaching` = `0` failed/`0` skipped/`0` refused).
