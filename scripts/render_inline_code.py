#!/usr/bin/env python3
"""Render inline code or a keyboard-shortcut keycap group as WeChat-safe HTML."""

from __future__ import annotations

import html
import re
import sys

MODIFIER_KEYS = frozenset("⌃⌥⇧⌘")
SHORTCUT_RE = re.compile(r"[⌃⌥⇧⌘A-Za-z0-9]+")

KEYCAP_STYLE = (
    "display:inline-block;min-width:18px;box-sizing:border-box;"
    "padding:0 5px;border:1px solid #C9D4DF;border-bottom:2px solid #AFBECC;"
    "border-radius:4px;background:#F7FAFC;color:#334155;font-family:"
    "-apple-system,BlinkMacSystemFont,'PingFang SC',Menlo,monospace;"
    "font-size:12px;font-weight:600;line-height:1.7;text-align:center;"
)
KEYCAP_GROUP_STYLE = (
    "display:inline-block;white-space:nowrap;vertical-align:baseline;margin:0 1px;"
)
INLINE_CODE_STYLE = (
    "font-family:SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;"
    "background:#EEF3F8;color:#152641;border-radius:4px;padding:1px 5px;"
)


def is_shortcut(value: str) -> bool:
    return bool(
        SHORTCUT_RE.fullmatch(value)
        and any(key in MODIFIER_KEYS for key in value)
        and any(key.isascii() and key.isalnum() for key in value)
    )


def render_keycaps(shortcut: str) -> str:
    keys = list(shortcut)
    rendered = []
    for index, key in enumerate(keys):
        margin = "2px" if index < len(keys) - 1 else "0"
        rendered.append(
            f'<span style="{KEYCAP_STYLE}margin-right:{margin};">'
            f"{html.escape(key)}</span>"
        )
    return f'<span style="{KEYCAP_GROUP_STYLE}">{"".join(rendered)}</span>'


def render_inline_code(value: str) -> str:
    if is_shortcut(value):
        return render_keycaps(value)
    return f'<span style="{INLINE_CODE_STYLE}">{html.escape(value)}</span>'


def main() -> int:
    raw = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read().strip()
    if len(raw) > 2 and raw.startswith("`") and raw.endswith("`"):
        raw = raw[1:-1]
    print(render_inline_code(raw))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
