#!/usr/bin/env python3
"""把 LaTeX 风格的数学公式渲染成 PNG，供公众号 HTML 内联/引用。

公众号编辑器会剥掉所有 JS，MathJax/KaTeX 实时渲染失效，所以公式必须先
渲染成图片再嵌入。本脚本支持 matplotlib mathtext 或本地 KaTeX，均无需系统 LaTeX。

用法:
    render_math.py "$E=mc^2$"                  # 输出 math_<hash>.png 并打印路径
    render_math.py "a^2+b^2=c^2" --b64         # 打印 base64（用于 <img src> 内联）
    render_math.py "\\frac{-b\\pm\\sqrt{b^2-4ac}}{2a}" -o frac.png --dpi 240

说明:
    - 表达式可用 $ 包裹，也可裸写（脚本自动补 $）。
    - 缺 matplotlib 时提示安装，不自动修改环境。
    - 透明背景、深墨字 #231F2E，贴合公众号主题。
"""
import argparse
import hashlib
import sys


def ensure_matplotlib():
    try:
        import matplotlib  # noqa: F401
    except ImportError:
        sys.exit("需要 matplotlib：python3 -m pip install matplotlib")


def render(expr, out_path, dpi=200, katex_js=None):
    if katex_js:
        from playwright.sync_api import sync_playwright
        from render_svg_gif import chromium_path
        import os
        tex = expr.strip()
        if tex.startswith("$") and tex.endswith("$"):
            tex = tex[1:-1]
        with sync_playwright() as playwright:
            path = chromium_path(None)
            browser = playwright.chromium.launch(headless=True, **({"executable_path": path} if path else {}))
            try:
                page = browser.new_page(viewport={"width": 1200, "height": 600}, device_scale_factor=2)
                page.set_content('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:white;color:#152641}#formula{display:inline-block;padding:8px 16px;font-size:32px}</style><div id="formula"></div>')
                page.add_script_tag(path=os.path.abspath(katex_js))
                page.evaluate("tex => katex.render(tex,document.querySelector('#formula'),{displayMode:true,output:'mathml',throwOnError:true})", tex)
                page.locator("#formula").screenshot(path=out_path)
            finally:
                browser.close()
        return
    ensure_matplotlib()
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import mathtext

    tex = expr.strip()
    if not (tex.startswith("$") and tex.endswith("$")):
        tex = "$" + tex + "$"

    mathtext.math_to_image(tex, out_path, dpi=dpi, color="#231F2E")


def main():
    ap = argparse.ArgumentParser(description="渲染数学公式为 PNG")
    ap.add_argument("expr", help="LaTeX 风格公式，如 $E=mc^2$ 或 E=mc^2")
    ap.add_argument("-o", "--out", help="输出 PNG 路径（默认 math_<hash>.png）")
    ap.add_argument("--dpi", type=int, default=200, help="渲染分辨率，默认 200")
    ap.add_argument("--b64", action="store_true", help="直接打印 base64（用于内联 src）")
    ap.add_argument("--katex-js", help="本地 katex.min.js 路径，用 Playwright 渲染")
    args = ap.parse_args()

    import base64
    import os

    out = args.out or ("math_" + hashlib.md5(args.expr.encode()).hexdigest()[:8] + ".png")
    render(args.expr, out, dpi=args.dpi, katex_js=args.katex_js)
    out = os.path.abspath(out)

    if args.b64:
        with open(out, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        print(f"data:image/png;base64,{b64}")
    else:
        print(out)


if __name__ == "__main__":
    main()
