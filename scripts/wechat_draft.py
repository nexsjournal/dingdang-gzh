#!/usr/bin/env python3
"""微信草稿的本地检查、新建及读取；没有公开发表能力。"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

from validate_gzh_html import INLINE_WORD_HEIGHT, INLINE_WORD_WIDTHS, report, validate, wechat_image_url

API_BASE = "https://api.weixin.qq.com"


class ContentSummary(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.text: list[str] = []
        self.images: list[str] = []
        self.svgs = 0
        self.svg_depth = 0
        self.svg_animations: list[tuple[str, tuple[str | None, ...]]] = []
        self.inline_words: list[tuple[tuple[str | None, ...], list[str]]] = []
        self.inline_glyphs: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if tag == "img":
            self.images.append(data.get("src") or data.get("data-src") or "")
        elif tag == "svg":
            self.svgs += 1
            self.svg_depth += 1
            if (self.svg_depth == 1 and data.get("height") == INLINE_WORD_HEIGHT
                    and data.get("width") in {str(width) for width in INLINE_WORD_WIDTHS.values()}):
                self.inline_glyphs = []
                keys = ("aria-label", "role", "width", "height", "viewbox")
                self.inline_words.append((tuple(data.get(key) for key in keys), self.inline_glyphs))
        elif self.inline_glyphs is not None and tag == "path" and data.get("fill") == "currentColor":
            self.inline_glyphs.append(data.get("d") or "")
        elif self.svg_depth and tag in {"animate", "animatetransform", "animatemotion", "set"}:
            keys = ("attributename", "type", "values", "keytimes", "dur", "repeatcount", "begin", "calcmode", "keysplines")
            self.svg_animations.append((tag, tuple(data.get(key) for key in keys)))

    def handle_endtag(self, tag: str) -> None:
        if tag == "svg" and self.svg_depth:
            self.svg_depth -= 1
            if not self.svg_depth:
                self.inline_glyphs = None

    def handle_data(self, data: str) -> None:
        self.text.append(data)

    def normalized_text(self) -> str:
        return re.sub(r"\s+", "", "".join(self.text))


def summary(content: str) -> ContentSummary:
    item = ContentSummary()
    item.feed(content)
    return item


def post_draft(path: str, token: str, body: dict) -> dict:
    if path not in {"/cgi-bin/draft/add", "/cgi-bin/draft/get"}:
        raise ValueError("仅允许新建和读取草稿")
    url = API_BASE + path + "?" + urllib.parse.urlencode({"access_token": token})
    request = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                                     headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"微信接口 HTTP {exc.code}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"微信接口请求未完成（{type(exc).__name__}）") from None
    except (UnicodeError, json.JSONDecodeError):
        raise RuntimeError("微信接口返回了无法解析的内容") from None
    if not isinstance(result, dict):
        raise RuntimeError("微信接口响应格式异常")
    if result.get("errcode") not in (None, 0):
        message = str(result.get("errmsg", "未知错误")).replace(token, "[已隐藏]")
        raise RuntimeError(f"微信接口错误 {result.get('errcode')}：{message}")
    return result


def compare_readback(sent: str, got: str) -> list[str]:
    before, after = summary(sent), summary(got)
    problems = []
    if before.normalized_text() != after.normalized_text():
        problems.append("读取后的正文文字与提交内容不同")
    if len(before.images) != len(after.images):
        problems.append(f"图片数量由 {len(before.images)} 变为 {len(after.images)}")
    if any(not wechat_image_url(src) for src in after.images):
        problems.append("读取后的图片含非微信地址或空地址")
    if before.svgs != after.svgs:
        problems.append("读取后的原生 SVG 数量发生变化")
    if before.svg_animations != after.svg_animations:
        problems.append("读取后的 SVG 动画节点或关键参数发生变化")
    if before.inline_words != after.inline_words:
        problems.append("读取后的行内 SVG 原词、词盒或字形路径发生变化")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--thumb-media-id", required=True)
    parser.add_argument("--author", default="人造人十号")
    parser.add_argument("--digest", default="")
    parser.add_argument("--source-url", default="")
    parser.add_argument("--gutter", type=int, default=8)
    parser.add_argument(
        "--require-process-motion",
        action="store_true",
        help="文章含过程展示时，按正文长度要求 1/2/3 个过程型 SVG 大图动画",
    )
    parser.add_argument("--create", action="store_true", help="新建草稿；不指定时只做本地检查")
    args = parser.parse_args()
    if not args.title.strip() or not args.thumb_media_id.strip():
        parser.error("标题和封面素材 ID 不能为空")
    if not 0 <= args.gutter <= 40:
        parser.error("--gutter 必须在 0–40 之间")
    try:
        content = args.html.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(str(exc))
    content = re.sub(r"^\s*<meta\s+charset\s*=\s*['\"]?utf-8['\"]?\s*/?>", "", content, count=1, flags=re.I).strip()
    result = validate(
        content,
        args.html.resolve().parent,
        stage="api",
        gutter=args.gutter,
        require_emphasis=True,
        require_process_motion=args.require_process_motion,
    )
    report(result)
    if result.errors:
        sys.exit(1)
    if not args.create:
        print("仅完成本地检查；未请求微信，也未创建草稿。")
        return
    token = os.environ.get("WECHAT_ACCESS_TOKEN", "").strip()
    if not token:
        print("缺少环境变量 WECHAT_ACCESS_TOKEN；未请求微信。", file=sys.stderr)
        sys.exit(1)
    article = {"title": args.title, "author": args.author, "digest": args.digest,
               "content": content, "thumb_media_id": args.thumb_media_id, "article_type": "news"}
    if args.source_url:
        article["content_source_url"] = args.source_url
    try:
        created = post_draft("/cgi-bin/draft/add", token, {"articles": [article]})
    except RuntimeError as exc:
        print(f"创建草稿未获明确成功：{exc}。请先检查草稿箱，勿盲目重试。", file=sys.stderr)
        sys.exit(1)
    media_id = created.get("media_id")
    if not isinstance(media_id, str) or not media_id:
        print("创建请求返回但未取得草稿 ID；请检查草稿箱，勿盲目重试。", file=sys.stderr)
        sys.exit(1)
    print(f"已取得草稿 ID：{media_id}")
    try:
        readback = post_draft("/cgi-bin/draft/get", token, {"media_id": media_id})
    except RuntimeError as exc:
        print(f"草稿已创建，但读取核验失败：{exc}。请在后台检查同一草稿。", file=sys.stderr)
        sys.exit(1)
    items = readback.get("news_item") or []
    if not isinstance(items, list) or not items or not isinstance(items[0], dict):
        print("草稿已创建，但读取内容格式异常；请在后台检查同一草稿。", file=sys.stderr)
        sys.exit(1)
    returned = items[0]
    problems = compare_readback(content, str(returned.get("content") or ""))
    if returned.get("title") != args.title:
        problems.append("读取后的标题与提交内容不同")
    if problems:
        for problem in problems:
            print(f"需检查：{problem}")
        print("草稿已创建；请在后台打开并核对，勿重复创建。")
        sys.exit(1)
    print("已读取并核对标题、文字、图片数量及 SVG 动画结构；仍需在微信草稿中检查封面、边距和动画。")
    print("未发表；最终确认和发表由用户本人操作。")


if __name__ == "__main__":
    main()
