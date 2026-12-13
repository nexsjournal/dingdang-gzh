#!/usr/bin/env python3
"""把 Mermaid 流程图渲染成 PNG，供公众号 HTML 嵌入。

公众号不支持 JS，Mermaid 必须先在本地/外部渲染成图片再嵌入。
优先使用已安装的 `mmdc`；也可指定本机 mermaid.min.js，通过 Playwright 渲染。
脚本不会自动下载安装。

用法:
    render_mermaid.py 图.mmd                     # 输出 mermaid_<name>.png 并打印路径
    render_mermaid.py "graph TD;A-->B" -o f.png  # 直接传源码字符串
    render_mermaid.py 图.mmd --width 677         # 限制宽度适配公众号

说明:
    - 输入可以是 .mmd 文件路径，也可以用 -e/--expr 传源码字符串（自动落盘成临时 .mmd）。
    - 渲染成功打印最终 PNG 路径；失败打印回退指引，退出码非 0。
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def main():
    ap = argparse.ArgumentParser(description="渲染 Mermaid 为 PNG")
    ap.add_argument("src", nargs="?", help=".mmd 文件路径")
    ap.add_argument("-e", "--expr", help="直接传 Mermaid 源码字符串")
    ap.add_argument("-o", "--out", help="输出 PNG 路径（默认 mermaid_<name>.png）")
    ap.add_argument("--width", type=int, default=677, help="图宽上限，默认 677")
    ap.add_argument("--mermaid-js", help="已安装的 mermaid.min.js 路径；未安装 mmdc 时使用")
    args = ap.parse_args()

    if not args.src and not args.expr:
        ap.error("必须提供 .mmd 文件路径，或 -e 源码字符串")

    tmp = None
    if args.expr:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".mmd", delete=False, encoding="utf-8")
        tmp.write(args.expr)
        tmp.close()
        src = tmp.name
        base = "expr"
    else:
        src = args.src
        base = os.path.splitext(os.path.basename(src))[0]

    out = args.out or (f"mermaid_{base}.png")
    out = os.path.abspath(out)

    mmdc = shutil.which("mmdc")
    if not mmdc:
        js_path = args.mermaid_js or os.environ.get("MERMAID_JS_PATH")
        try:
            if not js_path or not os.path.isfile(js_path):
                raise RuntimeError("需要安装 mmdc，或用 --mermaid-js 指定本机 mermaid.min.js")
            from playwright.sync_api import sync_playwright
            from render_svg_gif import chromium_path
            with open(src, encoding="utf-8") as source:
                diagram = source.read()
            with sync_playwright() as playwright:
                path = chromium_path(None)
                browser = playwright.chromium.launch(headless=True, **({"executable_path": path} if path else {}))
                try:
                    page = browser.new_page(viewport={"width": max(320, args.width), "height": 1200}, device_scale_factor=2)
                    page.set_content('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:white}#chart{display:inline-block;padding:8px}</style><div id="chart"></div>')
                    page.add_script_tag(path=os.path.abspath(js_path))
                    page.evaluate('''async source => { mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'base',themeVariables:{fontFamily:'PingFang SC, sans-serif',fontSize:'26px',primaryColor:'#EAF4FC',primaryTextColor:'#152641',primaryBorderColor:'#B8D4F0',lineColor:'#136CFC'},flowchart:{nodeSpacing:20,rankSpacing:20,padding:8}}); const result=await mermaid.render('chart-svg',source); document.querySelector('#chart').innerHTML=result.svg; }''', diagram)
                    page.locator("#chart").screenshot(path=out)
                finally:
                    browser.close()
            print(out)
            return
        except Exception as exc:
            print(f"本地渲染 Mermaid 失败：{exc}", file=sys.stderr)
            sys.exit(2)
        finally:
            if tmp:
                os.unlink(tmp.name)
    cmd_prefix = [mmdc]

    cmd = cmd_prefix + ["-i", src, "-o", out, "-w", str(args.width),
                        "-b", "transparent", "-f", "png"]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True,
                       timeout=180)
    except (subprocess.CalledProcessError, FileNotFoundError, OSError) as e:
        msg = getattr(e, "stderr", "") or str(e)
        print("❌ 本地渲染 Mermaid 失败（多半是缺少 Node/Chromium 或网络拉取失败）。",
              file=sys.stderr)
        print("   回退方案（任选其一）：", file=sys.stderr)
        print("   1) 本地装 CLI：npm i -g @mermaid-js/mermaid-cli，再跑本脚本", file=sys.stderr)
        print("   2) 打开 https://mermaid.live ，粘贴源码导出 PNG，把图给本 skill 走「2a 图片」组件",
              file=sys.stderr)
        if msg:
            print("   原始错误：", msg[:400], file=sys.stderr)
        sys.exit(2)
    finally:
        if tmp:
            try:
                os.unlink(tmp.name)
            except OSError:
                pass

    print(out)


if __name__ == "__main__":
    main()
