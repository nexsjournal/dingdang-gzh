#!/usr/bin/env python3
"""生成高密度、参考文章风格的公众号定制行内 SVG。"""

from build_rich_custom_inline_motion import main as build_rich
from build_keyword_inline_motion import main as build_keywords


def main() -> None:
    build_rich()
    build_keywords()


if __name__ == "__main__":
    main()
