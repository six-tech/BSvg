#!/usr/bin/env python3
"""Generates BSvg's curated 55-fixture SVG conformance suite + 6 DoS/diagnostic fixtures
and renders deterministic `resvg` reference PNGs (using open-licensed BFont fixtures with
`--skip-system-fonts`) into `pkg/bsvg/tests/fixtures/refs/`.
"""

from __future__ import annotations

import argparse
import base64
import gzip
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path


def make_tiny_png(width: int, height: int, rgba_fn) -> bytes:
    """Builds a minimal deterministic RGBA8 PNG without external dependencies."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0
        for x in range(width):
            raw.extend(rgba_fn(x, y))

    def chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def tiny_checker_png_b64() -> str:
    def px(x: int, y: int) -> tuple[int, int, int, int]:
        if ((x // 4) + (y // 4)) % 2 == 0:
            return (230, 57, 70, 255)
        return (69, 123, 157, 255)

    return base64.b64encode(make_tiny_png(16, 16, px)).decode("ascii")


def build_curated_fixtures() -> dict[str, str]:
    png_b64 = tiny_checker_png_b64()
    return {
        # --- Legacy testdata (4) ---
        "legacy_half_alpha.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">'
            '<rect width="10" height="10" fill="#ff0000" fill-opacity="0.5"/>'
            "</svg>\n"
        ),
        "legacy_icon.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" fill="#000"/>'
            "</svg>\n"
        ),
        "legacy_logo.svg": (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!-- A two-colour logo: a red square on the left, a blue one on the right. -->\n"
            '<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="24" viewBox="0 0 96 48">\n'
            '  <rect x="0" y="0" width="48" height="48" fill="#ff0000"/>\n'
            '  <rect x="48" y="0" width="48" height="48" fill="#0000ff"/>\n'
            "</svg>\n"
        ),
        "legacy_text.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="24">'
            '<text x="2" y="19" font-family="Inter" font-size="18" fill="#ff0000">SVG</text>'
            "</svg>\n"
        ),
        # --- Basic shapes, paths, transforms, viewBox, fill-rule (8) ---
        "01_rect_rounded.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="6" y="10" width="52" height="44" rx="10" ry="8" fill="#2563eb" stroke="#1e3a8a" stroke-width="3"/>\n'
            "</svg>\n"
        ),
        "02_circle_ellipse.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <circle cx="24" cy="24" r="16" fill="#10b981"/>\n'
            '  <ellipse cx="42" cy="40" rx="18" ry="11" fill="#f59e0b" fill-opacity="0.8"/>\n'
            "</svg>\n"
        ),
        "03_polygon_polyline_line.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <polygon points="32,4 58,24 48,56 16,56 6,24" fill="#8b5cf6" fill-opacity="0.5" stroke="#4c1d95" stroke-width="2"/>\n'
            '  <polyline points="8,44 22,20 38,38 56,12" fill="none" stroke="#ef4444" stroke-width="3"/>\n'
            '  <line x1="6" y1="58" x2="58" y2="58" stroke="#0f172a" stroke-width="2"/>\n'
            "</svg>\n"
        ),
        "04_path_cubic_quad.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <path d="M6 52 C14 8, 30 8, 36 32 S54 56, 58 14" fill="none" stroke="#0ea5e9" stroke-width="4"/>\n'
            '  <path d="M8 16 Q32 58, 56 16 T56 54" fill="none" stroke="#ec4899" stroke-width="2.5"/>\n'
            "</svg>\n"
        ),
        "05_path_arcs.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <path d="M12 32 A20 14 25 1 1 52 32 A20 14 25 0 0 12 32 Z" fill="#14b8a6" stroke="#115e59" stroke-width="2"/>\n'
            "</svg>\n"
        ),
        "06_transforms_nested.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <g transform="translate(32,32)">\n'
            '    <g transform="rotate(30) scale(1.1, 0.8)">\n'
            '      <rect x="-18" y="-14" width="36" height="28" fill="#6366f1"/>\n'
            '      <rect x="-10" y="-8" width="20" height="16" transform="skewX(15)" fill="#fbbf24"/>\n'
            "    </g>\n"
            "  </g>\n"
            "</svg>\n"
        ),
        "07_viewbox_aspect.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40" viewBox="0 0 40 40" preserveAspectRatio="xMidYMid meet">\n'
            '  <rect x="0" y="0" width="40" height="40" fill="#e2e8f0"/>\n'
            '  <circle cx="20" cy="20" r="15" fill="#dc2626"/>\n'
            "</svg>\n"
        ),
        "08_fill_rules_evenodd.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <path d="M32 4 L40 58 L6 22 L58 22 L24 58 Z" fill="#f97316" fill-rule="evenodd"/>\n'
            "</svg>\n"
        ),
        # --- Cap 1: <style> CSS & inline style (7) ---
        "09_css_element_class_id.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            "  <style>\n"
            "    rect { fill: #94a3b8; }\n"
            "    .accent { fill: #2563eb; }\n"
            "    #hero { fill: #dc2626; stroke: #111827; stroke-width: 2px; }\n"
            "  </style>\n"
            '  <rect x="4" y="4" width="16" height="56"/>\n'
            '  <rect class="accent" x="24" y="4" width="16" height="56"/>\n'
            '  <rect id="hero" class="accent" x="44" y="4" width="16" height="56"/>\n'
            "</svg>\n"
        ),
        "10_css_specificity_cascade.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            "  <style>\n"
            "    g rect.box { fill: #16a34a; }\n"
            "    .box { fill: #ef4444; }\n"
            "    g > .box.hi { fill: #7c3aed; }\n"
            "  </style>\n"
            '  <g><rect class="box" x="6" y="6" width="24" height="52"/><rect class="box hi" x="34" y="6" width="24" height="52"/></g>\n'
            "</svg>\n"
        ),
        "11_css_combinators_attr.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            "  <style>\n"
            '    rect[data-kind="warn"] { fill: #f59e0b; }\n'
            "    rect + circle { fill: #06b6d4; }\n"
            "  </style>\n"
            '  <rect data-kind="warn" x="6" y="16" width="24" height="32"/>\n'
            '  <circle cx="46" cy="32" r="12" fill="#000"/>\n'
            "</svg>\n"
        ),
        "12_css_inline_override.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            "  <style>#a { fill: #ef4444; }</style>\n"
            '  <rect id="a" x="8" y="8" width="48" height="48" style="fill: #22c55e; stroke: #064e3b; stroke-width: 4;"/>\n'
            "</svg>\n"
        ),
        "13_css_hsl_hsla_currentcolor.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" color="#1d4ed8">\n'
            '  <rect x="4" y="4" width="26" height="56" fill="currentColor"/>\n'
            '  <rect x="34" y="4" width="26" height="26" fill="hsl(120, 70%, 40%)"/>\n'
            '  <rect x="34" y="34" width="26" height="26" fill="hsla(330, 80%, 50%, 0.65)"/>\n'
            "</svg>\n"
        ),
        "14_css_url_fallback.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="8" y="8" width="48" height="48" fill="url(#missing) #0d9488"/>\n'
            "</svg>\n"
        ),
        "15_css_quirks_inherit.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <g fill="#db2777" stroke="#831843" stroke-width="3">\n'
            '    <rect x="8" y="8" width="22" height="48" style="/**/fill: inherit;"/>\n'
            '    <circle cx="46" cy="32" r="14" fill="inherit" stroke="inherit"/>\n'
            "  </g>\n"
            "</svg>\n"
        ),
        # --- Cap 2: <linearGradient> & <radialGradient> (7) ---
        "16_linear_gradient_basic.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><linearGradient id="g1" x1="0%" y1="0%" x2="100%" y2="100%">'
            '<stop offset="0%" stop-color="#ef4444"/><stop offset="50%" stop-color="#facc15"/><stop offset="100%" stop-color="#3b82f6"/>'
            "</linearGradient></defs>\n"
            '  <rect x="4" y="4" width="56" height="56" rx="8" fill="url(#g1)"/>\n'
            "</svg>\n"
        ),
        "17_linear_gradient_spread_reflect.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><linearGradient id="g2" x1="25%" y1="0%" x2="55%" y2="0%" spreadMethod="reflect">'
            '<stop offset="0%" stop-color="#1e293b"/><stop offset="100%" stop-color="#38bdf8"/>'
            "</linearGradient></defs>\n"
            '  <rect x="0" y="0" width="64" height="64" fill="url(#g2)"/>\n'
            "</svg>\n"
        ),
        "18_linear_gradient_transform.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><linearGradient id="g3" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="64" y2="0" gradientTransform="rotate(45 32 32)">'
            '<stop offset="0%" stop-color="#10b981"/><stop offset="100%" stop-color="#6366f1"/>'
            "</linearGradient></defs>\n"
            '  <rect x="4" y="4" width="56" height="56" fill="url(#g3)"/>\n'
            "</svg>\n"
        ),
        "19_radial_gradient_basic.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><radialGradient id="r1" cx="50%" cy="50%" r="50%">'
            '<stop offset="0%" stop-color="#fef08a"/><stop offset="70%" stop-color="#f97316"/><stop offset="100%" stop-color="#9a3412"/>'
            "</radialGradient></defs>\n"
            '  <circle cx="32" cy="32" r="28" fill="url(#r1)"/>\n'
            "</svg>\n"
        ),
        "20_radial_gradient_focal_fx_fy.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><radialGradient id="r2" cx="50%" cy="50%" r="50%" fx="30%" fy="30%">'
            '<stop offset="0%" stop-color="#ffffff"/><stop offset="40%" stop-color="#60a5fa"/><stop offset="100%" stop-color="#1e3a8a"/>'
            "</radialGradient></defs>\n"
            '  <circle cx="32" cy="32" r="28" fill="url(#r2)"/>\n'
            "</svg>\n"
        ),
        "21_radial_gradient_fr_spread.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><radialGradient id="r3" cx="50%" cy="50%" r="30%" fx="50%" fy="50%" fr="10%" spreadMethod="repeat">'
            '<stop offset="0%" stop-color="#ec4899"/><stop offset="100%" stop-color="#312e81"/>'
            "</radialGradient></defs>\n"
            '  <rect x="4" y="4" width="56" height="56" fill="url(#r3)"/>\n'
            "</svg>\n"
        ),
        "22_gradient_href_inherit.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs>\n'
            '    <linearGradient id="base"><stop offset="0%" stop-color="#22c55e"/><stop offset="100%" stop-color="#0ea5e9"/></linearGradient>\n'
            '    <radialGradient id="derived" href="#base" cx="40%" cy="40%" r="60%"/>\n'
            "  </defs>\n"
            '  <rect x="4" y="4" width="56" height="56" fill="url(#derived)"/>\n'
            "</svg>\n"
        ),
        # --- Cap 3: Strokes (dasharray, dashoffset, caps, joins) (5) ---
        "23_stroke_dasharray_basic.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="8" y="8" width="48" height="48" fill="none" stroke="#1e293b" stroke-width="4" stroke-dasharray="8 4"/>\n'
            "</svg>\n"
        ),
        "24_stroke_dashoffset.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <circle cx="32" cy="32" r="22" fill="none" stroke="#e11d48" stroke-width="5" stroke-dasharray="10 5 3 5" stroke-dashoffset="7"/>\n'
            "</svg>\n"
        ),
        "25_stroke_caps_butt_round_square.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <line x1="12" y1="14" x2="52" y2="14" stroke="#0f172a" stroke-width="8" stroke-linecap="butt"/>\n'
            '  <line x1="12" y1="32" x2="52" y2="32" stroke="#2563eb" stroke-width="8" stroke-linecap="round"/>\n'
            '  <line x1="12" y1="50" x2="52" y2="50" stroke="#16a34a" stroke-width="8" stroke-linecap="square"/>\n'
            "</svg>\n"
        ),
        "26_stroke_joins_miter_round_bevel.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <polyline points="6,20 18,6 30,20" fill="none" stroke="#dc2626" stroke-width="6" stroke-linejoin="miter"/>\n'
            '  <polyline points="6,42 18,28 30,42" fill="none" stroke="#2563eb" stroke-width="6" stroke-linejoin="round"/>\n'
            '  <polyline points="34,42 46,28 58,42" fill="none" stroke="#16a34a" stroke-width="6" stroke-linejoin="bevel"/>\n'
            "</svg>\n"
        ),
        "27_stroke_opacity_width.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <circle cx="32" cy="32" r="20" fill="#fde047" fill-opacity="0.7" stroke="#7e22ce" stroke-width="8" stroke-opacity="0.5"/>\n'
            "</svg>\n"
        ),
        # --- Cap 4: <clipPath> (4) ---
        "28_clip_path_circle.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><clipPath id="c1"><circle cx="32" cy="32" r="22"/></clipPath></defs>\n'
            '  <rect x="4" y="4" width="56" height="56" fill="#3b82f6" clip-path="url(#c1)"/>\n'
            "</svg>\n"
        ),
        "29_clip_path_nested.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs>\n'
            '    <clipPath id="outer"><circle cx="26" cy="32" r="22"/></clipPath>\n'
            '    <clipPath id="inner" clip-path="url(#outer)"><circle cx="38" cy="32" r="22"/></clipPath>\n'
            "  </defs>\n"
            '  <rect x="0" y="0" width="64" height="64" fill="#10b981" clip-path="url(#inner)"/>\n'
            "</svg>\n"
        ),
        "30_clip_path_evenodd.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><clipPath id="ce"><path clip-rule="evenodd" d="M6 6 H58 V58 H6 Z M20 20 H44 V44 H20 Z"/></clipPath></defs>\n'
            '  <rect x="0" y="0" width="64" height="64" fill="#f43f5e" clip-path="url(#ce)"/>\n'
            "</svg>\n"
        ),
        "31_clip_path_object_bbox.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><clipPath id="cb" clipPathUnits="objectBoundingBox"><circle cx="0.5" cy="0.5" r="0.45"/></clipPath></defs>\n'
            '  <rect x="8" y="12" width="48" height="40" fill="#8b5cf6" clip-path="url(#cb)"/>\n'
            "</svg>\n"
        ),
        # --- Cap 5: <mask>, <pattern>, <defs>/<use> (5) ---
        "32_mask_luminance.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><mask id="m1"><rect x="0" y="0" width="64" height="64" fill="#ffffff"/><circle cx="32" cy="32" r="16" fill="#000000"/></mask></defs>\n'
            '  <rect x="4" y="4" width="56" height="56" fill="#0284c7" mask="url(#m1)"/>\n'
            "</svg>\n"
        ),
        "33_mask_alpha.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><mask id="m2" style="mask-type:alpha"><circle cx="32" cy="32" r="24" fill="#000000" fill-opacity="0.6"/></mask></defs>\n'
            '  <rect x="4" y="4" width="56" height="56" fill="#dc2626" mask="url(#m2)"/>\n'
            "</svg>\n"
        ),
        "34_pattern_checker.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><pattern id="p1" width="16" height="16" patternUnits="userSpaceOnUse">'
            '<rect width="8" height="8" fill="#1e293b"/><rect x="8" y="8" width="8" height="8" fill="#1e293b"/>'
            '<rect x="8" width="8" height="8" fill="#cbd5e1"/><rect y="8" width="8" height="8" fill="#cbd5e1"/>'
            "</pattern></defs>\n"
            '  <rect x="4" y="4" width="56" height="56" fill="url(#p1)"/>\n'
            "</svg>\n"
        ),
        "35_pattern_stripes_transform.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><pattern id="p2" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="5" height="10" fill="#f59e0b"/><rect x="5" width="5" height="10" fill="#78350f"/>'
            "</pattern></defs>\n"
            '  <circle cx="32" cy="32" r="26" fill="url(#p2)"/>\n'
            "</svg>\n"
        ),
        "36_defs_use_nested.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><g id="dot"><circle cx="0" cy="0" r="8"/></g></defs>\n'
            '  <use href="#dot" x="16" y="16" fill="#ef4444"/>\n'
            '  <use href="#dot" x="48" y="16" fill="#22c55e"/>\n'
            '  <use href="#dot" x="32" y="46" fill="#3b82f6"/>\n'
            "</svg>\n"
        ),
        # --- Cap 6: <filter> (8 primitives) (8) ---
        "37_filter_gaussian_blur.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f1"><feGaussianBlur stdDeviation="3"/></filter></defs>\n'
            '  <circle cx="32" cy="32" r="18" fill="#2563eb" filter="url(#f1)"/>\n'
            "</svg>\n"
        ),
        "38_filter_drop_shadow.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f2"><feDropShadow dx="4" dy="4" stdDeviation="2" flood-color="#0f172a" flood-opacity="0.6"/></filter></defs>\n'
            '  <rect x="12" y="12" width="34" height="34" rx="6" fill="#10b981" filter="url(#f2)"/>\n'
            "</svg>\n"
        ),
        "39_filter_offset.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f3"><feOffset dx="8" dy="6"/></filter></defs>\n'
            '  <rect x="12" y="12" width="28" height="28" fill="#f97316" filter="url(#f3)"/>\n'
            "</svg>\n"
        ),
        "40_filter_color_matrix_grayscale.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f4"><feColorMatrix type="saturate" values="0"/></filter></defs>\n'
            '  <g filter="url(#f4)"><rect x="6" y="6" width="24" height="52" fill="#ef4444"/><rect x="34" y="6" width="24" height="52" fill="#3b82f6"/></g>\n'
            "</svg>\n"
        ),
        "41_filter_blend_multiply.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f5"><feFlood flood-color="#facc15" result="fl"/><feBlend in="SourceGraphic" in2="fl" mode="multiply"/></filter></defs>\n'
            '  <circle cx="32" cy="32" r="22" fill="#38bdf8" filter="url(#f5)"/>\n'
            "</svg>\n"
        ),
        "42_filter_composite_in_out.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f6"><feFlood flood-color="#a855f7" result="fl"/><feComposite in="fl" in2="SourceAlpha" operator="in"/></filter></defs>\n'
            '  <circle cx="32" cy="32" r="20" fill="#000000" filter="url(#f6)"/>\n'
            "</svg>\n"
        ),
        "43_filter_flood_merge.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f7">'
            '<feOffset in="SourceAlpha" dx="5" dy="5" result="off"/>'
            '<feFlood flood-color="#1e293b" flood-opacity="0.5" result="fl"/>'
            '<feComposite in="fl" in2="off" operator="in" result="sh"/>'
            '<feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge>'
            "</filter></defs>\n"
            '  <rect x="12" y="12" width="32" height="32" fill="#ec4899" filter="url(#f7)"/>\n'
            "</svg>\n"
        ),
        "44_filter_chain_shadow_blur.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><filter id="f8">'
            '<feGaussianBlur in="SourceAlpha" stdDeviation="2.5" result="b"/>'
            '<feOffset in="b" dx="3" dy="4" result="o"/>'
            '<feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge>'
            "</filter></defs>\n"
            '  <polygon points="32,10 52,50 12,50" fill="#14b8a6" filter="url(#f8)"/>\n'
            "</svg>\n"
        ),
        # --- Cap 7: mix-blend-mode (15 modes) (4) ---
        "45_blend_multiply_screen_overlay.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="0" y="0" width="64" height="64" fill="#cbd5e1"/>\n'
            '  <circle cx="20" cy="20" r="14" fill="#ef4444" style="mix-blend-mode:multiply"/>\n'
            '  <circle cx="42" cy="20" r="14" fill="#3b82f6" style="mix-blend-mode:screen"/>\n'
            '  <circle cx="32" cy="42" r="14" fill="#22c55e" style="mix-blend-mode:overlay"/>\n'
            "</svg>\n"
        ),
        "46_blend_darken_lighten_dodge_burn.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="0" y="0" width="64" height="64" fill="#94a3b8"/>\n'
            '  <rect x="4" y="4" width="26" height="26" fill="#dc2626" style="mix-blend-mode:darken"/>\n'
            '  <rect x="34" y="4" width="26" height="26" fill="#facc15" style="mix-blend-mode:lighten"/>\n'
            '  <rect x="4" y="34" width="26" height="26" fill="#38bdf8" style="mix-blend-mode:color-dodge"/>\n'
            '  <rect x="34" y="34" width="26" height="26" fill="#a855f7" style="mix-blend-mode:color-burn"/>\n'
            "</svg>\n"
        ),
        "47_blend_hard_soft_diff_excl.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="0" y="0" width="64" height="64" fill="#64748b"/>\n'
            '  <rect x="4" y="4" width="26" height="26" fill="#f97316" style="mix-blend-mode:hard-light"/>\n'
            '  <rect x="34" y="4" width="26" height="26" fill="#10b981" style="mix-blend-mode:soft-light"/>\n'
            '  <rect x="4" y="34" width="26" height="26" fill="#f43f5e" style="mix-blend-mode:difference"/>\n'
            '  <rect x="34" y="34" width="26" height="26" fill="#60a5fa" style="mix-blend-mode:exclusion"/>\n'
            "</svg>\n"
        ),
        "48_blend_hsl_hue_sat_color_lum.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <rect x="0" y="0" width="64" height="64" fill="#d97706"/>\n'
            '  <rect x="4" y="4" width="26" height="26" fill="#2563eb" style="mix-blend-mode:hue"/>\n'
            '  <rect x="34" y="4" width="26" height="26" fill="#ec4899" style="mix-blend-mode:saturation"/>\n'
            '  <rect x="4" y="34" width="26" height="26" fill="#14b8a6" style="mix-blend-mode:color"/>\n'
            '  <rect x="34" y="34" width="26" height="26" fill="#f8fafc" style="mix-blend-mode:luminosity"/>\n'
            "</svg>\n"
        ),
        # --- Cap 8: Inline data:image/* (2) ---
        "49_inline_image_png.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            f'  <image x="8" y="8" width="48" height="48" href="data:image/png;base64,{png_b64}"/>\n'
            "</svg>\n"
        ),
        "50_inline_image_scaled_clipped.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
            '  <defs><clipPath id="ic"><circle cx="32" cy="32" r="24"/></clipPath></defs>\n'
            f'  <image x="4" y="4" width="56" height="56" clip-path="url(#ic)" href="data:image/png;base64,{png_b64}"/>\n'
            "</svg>\n"
        ),
        # --- Cap 9: <text> & <tspan> using bundled Inter & JetBrains Mono (4) ---
        "51_text_basic_inter.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="32" viewBox="0 0 96 32">\n'
            '  <text x="6" y="24" font-family="Inter" font-size="20" fill="#0f172a">Tinto</text>\n'
            "</svg>\n"
        ),
        "52_text_tspan_dx_dy_color.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="110" height="36" viewBox="0 0 110 36">\n'
            '  <text x="4" y="24" font-family="Inter" font-size="16" fill="#1e293b">'
            'Hi <tspan dx="4" dy="-4" fill="#dc2626">SVG</tspan><tspan dx="3" dy="6" fill="#2563eb">2</tspan>'
            "</text>\n"
            "</svg>\n"
        ),
        "53_text_anchor_middle_end.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="48" viewBox="0 0 96 48">\n'
            '  <text x="48" y="18" font-family="Inter" font-size="14" text-anchor="middle" fill="#111827">Mid</text>\n'
            '  <text x="90" y="38" font-family="Inter" font-size="14" text-anchor="end" fill="#0d9488">End</text>\n'
            "</svg>\n"
        ),
        "54_text_mono_jetbrains.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="112" height="32" viewBox="0 0 112 32">\n'
            '  <text x="6" y="22" font-family="JetBrains Mono" font-size="16" fill="#334155">fn()->u8</text>\n'
            "</svg>\n"
        ),
    }


def build_dos_fixtures() -> dict[str, str]:
    # 1. Exponential <use> bomb (billion laughs style)
    use_levels = ['<g id="u0"><rect width="1" height="1"/></g>']
    for lvl in range(1, 12):
        refs = "".join(f'<use href="#u{lvl - 1}"/>' for _ in range(4))
        use_levels.append(f'<g id="u{lvl}">{refs}</g>')
    use_bomb = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">\n'
        "  <defs>\n    " + "\n    ".join(use_levels) + "\n  </defs>\n"
        '  <use href="#u11"/>\n'
        "</svg>\n"
    )
    # 2. Excessive text (> 64 KiB text payload)
    big_text = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><text>'
        + ("A" * 70_000)
        + "</text></svg>\n"
    )
    return {
        "dos_billion_laughs_use.svg": use_bomb,
        "dos_huge_filter_budget.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="16000" height="16000">\n'
            '  <defs><filter id="fb"><feGaussianBlur stdDeviation="20"/><feDropShadow dx="10" dy="10" stdDeviation="20"/></filter></defs>\n'
            '  <rect width="16000" height="16000" fill="#ff0000" filter="url(#fb)"/>\n'
            "</svg>\n"
        ),
        "dos_excessive_text.svg": big_text,
        "dos_svg_data_uri_image.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32">\n'
            '  <image width="32" height="32" href="data:image/svg+xml;base64,PHN2Zy8+"/>\n'
            "</svg>\n"
        ),
        "dos_external_image.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32">\n'
            '  <image width="32" height="32" href="https://example.com/pixel.png"/>\n'
            "</svg>\n"
        ),
        "browser_only_animate_foreign.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48">\n'
            "  <style>@keyframes spin { from { opacity: 0; } to { opacity: 1; } } rect { animation: spin 1s linear; }</style>\n"
            '  <rect width="24" height="24" fill="#2563eb"><animate attributeName="x" from="0" to="24" dur="1s"/></rect>\n'
            '  <foreignObject width="20" height="20"><div xmlns="http://www.w3.org/1999/xhtml">hi</div></foreignObject>\n'
            "</svg>\n"
        ),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate BSvg curated fixtures and resvg reference PNGs.")
    ap.add_argument("--fonts-dir", type=Path, default=None, help="Directory of open-licensed fonts for resvg")
    ap.add_argument("--skip-render", action="store_true", help="Only write SVG/SVGZ fixtures without running resvg")
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    fix_dir = repo_root / "pkg" / "bsvg" / "tests" / "fixtures"
    dos_dir = fix_dir / "dos"
    refs_dir = fix_dir / "refs"
    fix_dir.mkdir(parents=True, exist_ok=True)
    dos_dir.mkdir(parents=True, exist_ok=True)
    refs_dir.mkdir(parents=True, exist_ok=True)

    curated = build_curated_fixtures()
    for name, content in sorted(curated.items()):
        (fix_dir / name).write_text(content, encoding="utf-8", newline="\n")

    # Deterministic gzipped .svgz fixture (mtime=0)
    svgz_path = fix_dir / "55_compressed_icon.svgz"
    svgz_bytes = gzip.compress(curated["legacy_icon.svg"].encode("utf-8"), compresslevel=9, mtime=0)
    svgz_path.write_bytes(svgz_bytes)

    dos_cases = build_dos_fixtures()
    for name, content in sorted(dos_cases.items()):
        (dos_dir / name).write_text(content, encoding="utf-8", newline="\n")

    print(f"wrote {len(curated)} SVG + 1 SVGZ fixtures to pkg/bsvg/tests/fixtures/ and {len(dos_cases)} DoS/diagnostic fixtures to dos/")

    if args.skip_render:
        return 0

    resvg_bin = shutil.which("resvg")
    if not resvg_bin:
        print("WARNING: `resvg` CLI not found on PATH; skipping reference PNG rendering.", file=sys.stderr)
        return 0

    fonts_dir = args.fonts_dir or (repo_root.parent / "BFont" / "pkg" / "bfont" / "tests" / "fixtures")
    font_args = ["--skip-system-fonts"]
    if fonts_dir.is_dir():
        font_args.extend(["--use-fonts-dir", str(fonts_dir)])

    rendered = 0
    for svg_path in sorted(list(fix_dir.glob("*.svg")) + list(fix_dir.glob("*.svgz"))):
        out_png = refs_dir / f"{svg_path.stem}.png"
        cmd = [resvg_bin, *font_args, str(svg_path), str(out_png)]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"resvg failed on {svg_path.name}: {proc.stderr}")
        rendered += 1

    print(f"rendered {rendered} deterministic resvg reference PNG(s) into pkg/bsvg/tests/fixtures/refs/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
