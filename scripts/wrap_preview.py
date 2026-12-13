#!/usr/bin/env python3
"""将公众号正文包成手机宽度预览；不清理或覆盖旧预览。"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path)
    args = parser.parse_args()
    content = args.article.read_text(encoding="utf-8").strip()
    content = re.sub(r"^\s*<meta\s+charset\s*=\s*['\"]?utf-8['\"]?\s*/?>", "", content, count=1, flags=re.I).strip()
    template = (ROOT / "assets" / "preview-template.html").read_text(encoding="utf-8")
    output = template.replace("{{TITLE}}", html.escape(args.article.stem)).replace("<!--GZH_CONTENT-->", content)
    digest = hashlib.sha256(output.encode("utf-8")).hexdigest()[:8]
    path = args.article.with_name(f"{args.article.stem}_预览_{digest}.html")
    if not path.exists():
        path.write_text(output, encoding="utf-8")
    print(f"预览：{path}")
    print("本地预览不等于微信草稿核验；请确认图片上传、动画和边距。")


if __name__ == "__main__":
    main()
