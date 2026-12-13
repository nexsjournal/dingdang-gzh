"""公众号 Storyboard 行业基准样片；场景坐标为 270 × 230。"""

from __future__ import annotations

from html import escape

DURATION = 7.6
INK = "#152641"
BLUE = "#136CFC"
PALE = "#EAF2FF"
LINE = "#B9CDE2"
MUTED = "#536C89"
MINT = "#E0F6EF"
TEAL = "#08765E"
AMBER = "#D97918"
EASE = "0.25 0.72 0.27 1"


def rect(x: int, y: int, width: int, height: int, fill: str, radius: int = 8, stroke: str = "none") -> str:
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>')


def text(x: int, y: int, value: str, size: int = 25, fill: str = INK, *,
         align: str = "start", mono: bool = False, weight: int = 650) -> str:
    family = ' font-family="ui-monospace,Menlo,monospace"' if mono else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"{family}>{escape(value)}</text>')


def line(path: str, color: str = BLUE, width: int = 3) -> str:
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linejoin="round" stroke-linecap="round"/>')


def position(x: int, y: int, body: str) -> str:
    return f'<g transform="translate({x} {y})">{body}</g>'


def animation(attribute: str, values: str, times: str, transform: str = "") -> str:
    tag = "animateTransform" if transform else "animate"
    kind = f' type="{transform}"' if transform else ""
    splines = ";".join([EASE] * (times.count(";")))
    return (f'<{tag} attributeName="{attribute}"{kind} values="{values}" keyTimes="{times}" '
            f'calcMode="spline" keySplines="{splines}" dur="{DURATION}s" repeatCount="indefinite"/>')


def move(body: str, values: str, times: str) -> str:
    return '<g>' + animation("transform", values, times, "translate") + body + '</g>'


def appear(body: str, start: float, end: float, *, until: float = .94, fade: float = .04) -> str:
    times = f"0;{start:g};{end:g};{until:g};{until + fade:g};1"
    return '<g opacity="0">' + animation("opacity", "0;0;1;1;0;0", times) + body + '</g>'


def trace(path: str, start: float, end: float, color: str = BLUE, width: int = 4) -> str:
    return (f'<path d="{path}" pathLength="100" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="100 102" stroke-dashoffset="101">'
            + animation("stroke-dashoffset", "101;101;0;0;101", f"0;{start:g};{end:g};.94;1") + '</path>')


def ticks(x: int, y: int, color: str = TEAL) -> str:
    return line(f"M{x - 6} {y}l4 4 8-9", color, 4)


def surface(title: str, *, dark: bool = False) -> str:
    return (
        rect(14, 23, 242, 184, "#101C30" if dark else "#F8FBFF", 14, "#243754" if dark else LINE)
        + line("M15 66H255", "#30445F" if dark else "#DCE6EF", 2)
        + '<circle cx="35" cy="45" r="4" fill="#60A5FA"/>'
        + text(48, 53, title, 21, "#DCE9FE" if dark else INK, mono=dark)
    )


def scene_bank(index: int) -> str:
    if index == 0:
        route = "M26 199Q53 201 73 187L117 163"
        return (
            '<path d="M17 152 132 99 251 149 134 216Z" fill="#EAF2FF"/>'
            '<path d="M36 68 153 123V184L36 129Z" fill="#D9E9FF" stroke="#7693B7" stroke-width="2"/>'
            '<path d="M153 123 234 82V143L153 184Z" fill="#ADC6E6" stroke="#7693B7" stroke-width="2"/>'
            '<path d="M36 68 119 25 234 82 153 123Z" fill="#F7FAFF" stroke="#7693B7" stroke-width="2"/>'
            '<path d="M30 67 119 20 240 81 153 126Z" fill="#D9E9FF" stroke="#7693B7" stroke-width="2"/>'
            '<path d="M30 67 153 126v11L30 78Z" fill="#1C467A"/>'
            '<path d="m153 126 87-45v11l-87 45Z" fill="#244F84"/>'
            '<path d="M56 54 103 31l84 41-46 24Z" fill="#BCD5F4"/>'
            '<path d="M158 140 229 104v29l-71 36Z" fill="#33639B"/>'
            + line("M181 128v28m24-40v28", "#BBD9FC", 2)
            + '<path d="M48 88 144 134v42L48 131Z" fill="#174476"/>'
            '<path d="M54 101 87 117v29l-33-16Zm60 28 25 12v29l-25-12Z" fill="#78A8DF"/>'
            '<path d="M85 113 114 127v35l-29-14Z" fill="#F8FBFF"/>'
            '<path d="M85 148l29 14 16-8-29-14Z" fill="#C0D6EE"/>'
            '<path d="M88 117v30m24-18v30" stroke="#AFD2F7" stroke-width="2"/>'
            '<g transform="matrix(1 .475 0 1 48 86)"><rect y="-27" width="88" height="30" rx="3" fill="#1C467A"/>'
            + text(9, -5, "银行", 23, "#FFFFFF") + '</g>'
            + line(route, "#BDD0E8", 5) + trace(route, .06, .25, AMBER, 5)
            + '<circle cx="26" cy="199" r="5" fill="#D97918"/>'
            + appear('<circle cx="117" cy="163" r="6" fill="#FFBD55" stroke="#975007" stroke-width="2"/>', .22, .25)
        )
    if index == 1:
        stamp = (
            '<ellipse cx="0" cy="-62" rx="17" ry="12" fill="#F9C279" stroke="#9A500D" stroke-width="2"/>'
            '<path d="M-12-61Q-9-43-7-27L7-27Q9-43 12-61Z" fill="#D97918" stroke="#9A500D" stroke-width="2"/>'
            '<path d="M-23-20v8c0 14 46 14 46 0v-8Z" fill="#A85018"/>'
            '<ellipse cy="-20" rx="23" ry="10" fill="#F0A748" stroke="#9A500D" stroke-width="2"/>'
            '<path d="M-10-20q10-4 20 0" fill="none" stroke="#FFD99A" stroke-width="3" stroke-linecap="round"/>'
        )
        seal = ('<ellipse cx="160" cy="133" rx="17" ry="8" transform="rotate(-13 160 133)" '
                'fill="#FBE2CA" stroke="#BC5D15" stroke-width="3"/>' + ticks(160, 133, "#9A500D"))
        return (
            '<path d="M26 121 151 61 246 108 119 172Z" fill="#F3F8FF" stroke="#8EAAD0" stroke-width="2.5"/>'
            '<path d="M26 121v32l93 51v-32Z" fill="#D9E9FC" stroke="#8EAAD0" stroke-width="2.5"/>'
            '<path d="M119 172 246 108v34l-127 62Z" fill="#93B4DC" stroke="#8EAAD0" stroke-width="2.5"/>'
            '<path d="M119 172 246 108v9l-127 64Z" fill="#315E94"/>'
            '<path d="M35 127 119 172v8l-84-45Z" fill="#ADC9EA"/>'
            '<path d="M69 124 141 88l66 33-73 39Z" fill="#C8DAEF"/>'
            '<path d="M65 118 137 82l66 33-73 39Z" fill="#FFFFFF" stroke="#87A5CA" stroke-width="2"/>'
            + line("M84 119l49-25m-36 32 53-27m-40 34 28-14", "#6E91BD", 3)
            + appear(seal, .448, .465)
            + position(160, 141, move(stamp, "0 -31;0 -31;0 0;0 -2;0 -41;0 -31", "0;.34;.452;.49;.59;1"))
        )
    card = (
        rect(0, 0, 170, 108, "#174A88", 12, "#14386A")
        + '<path d="M72 107c36-32 62-43 97-46v13c-33 5-54 16-74 33Z" fill="#2868B0"/>'
        + '<path d="M101 107c20-15 40-24 68-29v6c-24 6-40 13-58 23Z" fill="#5598DB"/>'
        + text(15, 31, "储蓄卡", 26, "#F5FAFF")
        + rect(18, 47, 34, 26, "#FFDA8F", 5, "#B88738")
        + line("M30 48v25m10-25v25M19 60h33", "#A97632", 2)
        + line("M131 46q8 7 0 14m7-18q12 11 0 22m8-26q15 16 0 30", "#BBDDFF", 2)
        + text(18, 95, "••••  0186", 18, "#DCEAFF", mono=True)
    )
    return (
        '<path d="M22 202H224l30-17H58Z" fill="#ECF4FF"/>'
        '<path d="M28 161 55 145h196l-27 16Z" fill="#C5DAF2" stroke="#789CC8" stroke-width="2"/>'
        '<path d="M42 153h197l-13 8H31Z" fill="#102C53"/>'
        '<defs><clipPath id="pm-bank-card-slot"><rect x="28" y="0" width="222" height="161"/></clipPath></defs>'
        '<g clip-path="url(#pm-bank-card-slot)">'
        + position(50, 53, move(card, "0 66;0 66;0 0;0 0;0 66", "0;.62;.77;.94;1"))
        + '</g><path d="M28 161h196v33H28Z" fill="#E4EFFC" stroke="#789CC8" stroke-width="2"/>'
        '<path d="M224 161l27-16v33l-27 16Z" fill="#A8C4E5" stroke="#789CC8" stroke-width="2"/>'
        + text(47, 184, "取卡口", 19, "#325F92")
        + appear(rect(182, 174, 26, 9, "#63B69D", 4), .76, .82)
    )


def scene_api(index: int) -> str:
    if index == 0:
        return (
            surface("接口配置") + text(30, 102, "Endpoint", 18, MUTED, mono=True)
            + rect(29, 112, 212, 37, PALE, 7)
            + text(39, 137, "POST /chat", 23, BLUE, mono=True)
            + text(31, 180, "API Key", 20, MUTED, mono=True)
            + line("M151 170h66", LINE, 3)
            + appear(text(151, 180, "••••••", 23, BLUE, mono=True), .09, .20)
        )
    if index == 1:
        packet = rect(-33, -16, 66, 32, PALE, 7, "#84B6FB") + text(0, 7, "POST", 18, BLUE, align="middle", mono=True)
        return (
            line("M32 101H235", LINE, 5)
            + trace("M32 101H235", .3, .56)
            + rect(103, 56, 64, 90, "#1A4880", 12)
            + line("M123 124V95a12 12 0 0 1 24 0v29m-28-17h32", "#BBDBFF", 4)
            + text(135, 175, "鉴权网关", 24, INK, align="middle")
            + move(packet, "42 101;42 101;92 101;179 101;223 101;223 101", "0;.29;.38;.50;.57;1")
            + appear(rect(118, 91, 34, 30, MINT, 7) + ticks(135, 106), .40, .46)
        )
    return (
        surface("JSON", dark=True)
        + text(32, 108, "{", 23, "#D7E9FF", mono=True)
        + text(32, 179, "}", 23, "#D7E9FF", mono=True)
        + appear(rect(139, 31, 103, 27, "#194E45", 6) + text(190, 51, "200 OK", 19, "#97F2D4", align="middle", mono=True), .64, .72)
        + appear(text(42, 145, '"status": "ok"', 21, "#82DDBE", mono=True), .70, .82)
    )


def scene_chat(index: int) -> str:
    if index == 0:
        return (
            surface("对话") + rect(40, 149, 189, 38, "#FFFFFF", 10, "#BDD1E9")
            + text(52, 175, "输入消息…", 20, MUTED)
            + '<path d="M196 168l18-8-6 17-3-7Z" fill="#136CFC"/>'
            + appear(move(
                '<path d="M70 81h148q12 0 12 12v32l-13-8H70q-10 0-10-10V91q0-10 10-10Z" fill="#136CFC"/>'
                + text(145, 106, "解释一下缓存", 24, "#FFFFFF", align="middle"),
                "0 33;0 33;0 0;0 0", "0;.09;.22;1"), .08, .16)
        )
    if index == 1:
        tiles = [(43, "解释"), (104, "一下"), (165, "缓存")]
        return (
            line("M135 69v32m0 53v29", "#BBD1E9", 4)
            + rect(44, 94, 182, 65, "#1A4F90", 14)
            + '<path d="M61 104h148M61 113h148" stroke="#548DCA" stroke-width="2"/>'
            + text(135, 143, "语言模型", 30, "#FFFFFF", align="middle")
            + ''.join(move(rect(x, 39, 54, 33, PALE, 7, "#ABCFFF") + text(x + 27, 62, token, 20, BLUE, align="middle"),
                           "0 0;0 0;0 15;0 15;0 0", f"0;{.28 + n * .04:.2f};{.39 + n * .04:.2f};.89;1")
                      for n, (x, token) in enumerate(tiles))
            + appear(rect(58, 178, 67, 29, PALE, 7) + text(91, 199, "把常用", 18, BLUE, align="middle"), .50, .55)
            + appear(rect(131, 178, 81, 29, PALE, 7) + text(171, 199, "结果…", 18, BLUE, align="middle"), .57, .62)
        )
    return (
        surface("连续输出")
        + rect(70, 80, 162, 33, PALE, 9)
        + text(151, 104, "解释一下缓存", 20, BLUE, align="middle")
        + '<path d="M56 125h163q11 0 11 11v46q0 12-11 12H56q-11 0-11-12v-38l-12 5 12-16q2-8 11-8Z" '
        'fill="#FFFFFF" stroke="#AAC4E1" stroke-width="2"/>'
        + appear(text(61, 153, "把常用结果", 25), .63, .70)
        + appear(text(61, 181, "先存起来。", 25) + rect(190, 160, 4, 22, BLUE, 1), .73, .81)
    )


def scene_rag(index: int) -> str:
    if index == 0:
        return (
            rect(35, 49, 167, 117, "#F0F6FF", 10, LINE)
            + rect(53, 38, 168, 117, "#FFFFFF", 10, LINE)
            + text(137, 71, "售后知识库", 27, INK, align="middle")
            + line("M69 86h137M69 102h98", "#BDD0E6", 3)
            + rect(23, 117, 224, 54, "#FFFFFF", 13, "#7AABE7")
            + '<circle cx="47" cy="143" r="8" fill="none" stroke="#136CFC" stroke-width="3"/>'
            + line("M53 149l7 7") + text(71, 152, "退款多久到账？", 23)
            + appear(rect(70, 160, 46, 3, BLUE, 1), .10, .18)
        )
    if index == 1:
        entries = [(47, "01", "退款条款"), (100, "02", "渠道说明"), (153, "03", "运费说明")]
        return (
            line("M21 68v106m0-106h20m-20 53h20m-20 53h20", LINE)
            + ''.join(rect(42, y, 206, 42, "#F8FBFF", 9, LINE)
                      + text(57, y + 28, number, 20, MUTED, mono=True)
                      + text(96, y + 29, title, 24) for y, number, title in entries)
            + ''.join(appear(
                rect(42, y, 206, 42, PALE, 9, "#7AB4F8")
                + text(57, y + 28, number, 20, BLUE, mono=True)
                + text(96, y + 29, title, 24)
                + ticks(229, y + 21, BLUE), start, start + .06)
                for (y, number, title), start in zip(entries[:2], (.32, .44)))
            + trace("M21 68v53m0-53h20m-20 53h20", .28, .52)
        )
    return (
        surface("带引用的回答")
        + appear(text(32, 105, "到账时间取决于", 24)
                 + text(32, 135, "支付渠道 [1][2]", 24), .61, .72)
        + appear(rect(29, 151, 103, 40, PALE, 8) + rect(138, 151, 103, 40, PALE, 8)
                 + text(81, 178, "1 退款条款", 18, BLUE, align="middle")
                 + text(190, 178, "2 渠道说明", 18, BLUE, align="middle"), .72, .80)
    )


def scene_agent(index: int) -> str:
    if index == 0:
        return (
            rect(36, 26, 198, 184, "#F4F8FF", 12, LINE)
            + text(53, 65, "做销售周报", 29)
            + line("M53 80h164", "#C6D7EB", 2)
            + ''.join(rect(55, 96 + n * 33, 16, 16, "#FFFFFF", 4, "#7FA7D8")
                      + appear(text(84, 111 + n * 33, label, 22), .06 + n * .045, .13 + n * .045)
                      for n, label in enumerate(("取数", "汇总", "写报告")))
        )
    if index == 1:
        paths = ["M135 63v24H69v26", "M135 63v24h66v26"]
        return (
            ''.join(line(path, LINE, 4) for path in paths)
            + trace(paths[0], .27, .39) + trace(paths[1], .41, .53)
            + rect(71, 26, 128, 42, "#184C87", 9)
            + text(135, 55, "执行计划", 24, "#FFFFFF", align="middle")
            + '<path d="M43 122v37c0 16 52 16 52 0v-37Z" fill="#D4E7FF" stroke="#487FB9" stroke-width="2.5"/>'
            '<ellipse cx="69" cy="122" rx="26" ry="10" fill="#F6FAFF" stroke="#487FB9" stroke-width="2.5"/>'
            + line("M43 138c0 13 52 13 52 0", "#487FB9", 2)
            + rect(176, 111, 50, 61, "#EAF2FF", 8, "#487FB9")
            + rect(185, 120, 32, 15, "#ABC9EA", 3)
            + line("M187 145h5m8 0h5m8 0h3m-29 11h5m8 0h5m8 0h3", "#376BA6", 4)
            + text(69, 201, "查数据", 22, INK, align="middle")
            + text(201, 201, "算合计", 22, INK, align="middle")
            + appear(rect(92, 146, 20, 20, MINT, 5) + ticks(102, 156), .40, .45)
            + appear(rect(222, 146, 20, 20, MINT, 5) + ticks(232, 156), .51, .56)
        )
    return (
        rect(37, 24, 196, 185, "#F9FCFF", 12, LINE)
        + text(55, 64, "销售周报", 28)
        + line("M55 79h155", LINE, 2)
        + line("M57 173h145", "#B7CDE8", 3)
        + ''.join(appear(move(rect(x, 172 - height, 22, height, color, 3), "0 9;0 9;0 0;0 0", f"0;{start:g};{start + .07:g};1"), start, start + .07)
                  for x, height, color, start in ((66, 29, "#ABCFFF", .63), (99, 48, "#79B2FC", .67),
                                                   (132, 37, "#ABCFFF", .71), (165, 65, BLUE, .75)))
        + appear(text(55, 195, "取数与汇总完成", 18, TEAL), .79, .85)
    )


def scene_development(index: int) -> str:
    if index == 0:
        return (
            surface("cart.js", dark=True)
            + text(32, 109, "const total =", 23, "#B4DAFF", mono=True)
            + appear(text(46, 145, "2 + 3;", 28, "#FFD391", mono=True)
                     + rect(146, 123, 4, 24, "#91C6FF", 1), .10, .23)
            + text(32, 183, "render(total)", 21, "#91E3CB", mono=True)
        )
    if index == 1:
        return (
            surface("Terminal", dark=True)
            + text(32, 112, "> npm test", 23, "#DCEAFF", mono=True)
            + appear(text(32, 147, "total === 5", 22, "#A0BDDE", mono=True), .32, .43)
            + appear(rect(30, 159, 143, 34, "#1D4A44", 6)
                     + text(44, 183, "1 passed", 23, "#95E8CF", mono=True), .47, .57)
        )
    return (
        surface("应用预览")
        + line("M42 110h12l10 34h32l10-25H58M72 158h1m16 0h1", BLUE, 4)
        + text(116, 126, "购物车", 26)
        + appear(text(116, 163, "合计  5", 29, BLUE) + rect(116, 177, 99, 5, "#A5CCFC", 2), .62, .78)
    )


def paper(x: int, y: int, heading: str = "", color: str = "#F8FBFF") -> str:
    return position(x, y, rect(0, 0, 134, 137, color, 9, LINE)
                    + text(15, 37, heading, 25)
                    + line("M16 58h101M16 77h78M16 96h101M16 115h62", "#8BABCE", 3))


def scene_documents(index: int) -> str:
    if index == 0:
        return (
            '<g transform="rotate(-12 108 120)">' + paper(39, 47, "摘录", PALE) + '</g>'
            + '<g transform="rotate(10 171 135)">'
            + move(paper(99, 62, "记录"), "13 9;13 9;0 0;0 0", "0;.06;.22;1") + '</g>'
        )
    if index == 1:
        return (
            paper(68, 45, "提纲")
            + appear(move(rect(95, 103, 91, 16, "#C7DEFF", 4), "-47 0;-47 0;0 0;0 0", "0;.28;.46;1"), .27, .36)
            + appear(move(rect(95, 142, 91, 16, "#D7EBFF", 4), "43 0;43 0;0 0;0 0", "0;.39;.56;1"), .38, .47)
        )
    return (
        paper(68, 45, "成稿")
        + appear(rect(86, 102, 100, 5, BLUE, 2) + rect(86, 122, 76, 5, "#517EB9", 2)
                 + rect(171, 150, 63, 34, MINT, 8) + text(181, 174, "定稿", 20, TEAL), .64, .78)
    )


def scene_engineering(index: int) -> str:
    base = (
        '<path d="M26 137 133 84l110 55-108 56Z" fill="#EAF2FF" stroke="#91AED0" stroke-width="2.5"/>'
        '<path d="M26 137v15l109 56v-13Zm109 58 108-56v15l-108 54Z" fill="#C7DDF3" stroke="#91AED0" stroke-width="2"/>'
    )
    block = ('<path d="M76 108 135 79l59 30-60 31Z" fill="#C6DFFD" stroke="#729AC7" stroke-width="2"/>'
             '<path d="M76 108v42l58 31v-41Z" fill="#F4F9FF" stroke="#729AC7" stroke-width="2"/>'
             '<path d="M134 140l60-31v42l-60 30Z" fill="#A6C5E9" stroke="#729AC7" stroke-width="2"/>')
    if index == 0:
        return (
            base + line("M48 148l106-53m-79 68 106-53m-76 69 107-55M79 113l110 55m-84-66 111 55", "#9CBADD", 2)
            + trace("M76 134l58-29 58 29-58 32Z", .08, .24)
            + ''.join(line(f"M{x} {y}v-18", "#557BA9", 3)
                      + f'<path d="M{x} {y-18}l15 5-15 6Z" fill="#DA8D40"/>'
                      for x, y in ((76, 134), (134, 105), (192, 134)))
        )
    if index == 1:
        return (
            base + block
            + line("M54 137V40h155M54 40l37 24m5-24-42 30M54 85l17 13-17 16", "#99602E", 4)
            + line("M157 40v50", "#7E8CA2", 2)
            + move('<path d="M104 107l34-17 40 20-35 19Z" fill="#F6B567" stroke="#9F5E25" stroke-width="2"/>',
                   "0 -28;0 -28;0 0;0 0;0 -28", "0;.28;.55;.94;1")
        )
    return (
        base + block + position(0, -40, block)
        + line("M88 86l35 18m-35-5 35 18m-35 10 35 18m-35-5 35 18M145 105l36-18m-36 31 36-18m-36 38 36-18m-36 31 36-18", "#487BB3", 4)
        + appear(rect(194, 60, 32, 30, MINT, 7) + ticks(210, 75), .63, .75)
    )


def scene_migration(index: int) -> str:
    route = "M47 165C81 117 136 171 141 112S185 61 222 58"
    bird = '<path d="M-12 3Q-4-4 0 2 4-4 12 3M-9 8q5-3 9 0t9 0" fill="none" stroke="#235890" stroke-width="3" stroke-linecap="round"/>'
    return (
        rect(22, 31, 226, 172, "#F2F8F5", 16, "#BBD6CC")
        + '<path d="M22 88q24-17 51-11T123 52l9-21h100q16 0 16 16v42q-37-18-63 0t-55 33q-24 28-56 17t-52 17Z" fill="#DDEFE7"/>'
        '<path d="M34 72q20-10 39-6t33-9l12-26m-87 69q19-14 44-9t57-23l17-37M169 185q23-29 79-33m-69 45q27-20 63-24" '
        'fill="none" stroke="#AAD1C0" stroke-width="2.5"/>'
        '<path d="M30 190c23-21 55-20 78-15s49-8 61-31 41-31 67-30" fill="none" stroke="#9BCADD" stroke-width="9" opacity=".75"/>'
        + f'<path d="{route}" fill="none" stroke="#829DB6" stroke-width="3" stroke-linecap="round" stroke-dasharray="4 8"/>'
        + '<circle cx="47" cy="165" r="6" fill="#D97918"/><circle cx="222" cy="58" r="7" fill="#439980"/>'
        + (move(bird, "47 146;47 146;69 126;69 126", "0;.08;.22;1") if index == 0 else
           trace(route, .29 if index == 1 else .57, .56 if index == 1 else .73)
           + (move(bird, "64 142;64 142;99 134;141 112;180 64;180 64", "0;.27;.38;.48;.60;1") if index == 1 else
              appear(position(217, 79, bird) + ticks(221, 58, "#FFFFFF"), .65, .75)))
    )


def scene_deployment(index: int) -> str:
    artifact = rect(-65, -20, 130, 40, "#EAF2FF", 8, "#7CB0F2") + text(0, 8, "app:v1", 25, BLUE, align="middle", mono=True)
    if index == 0:
        return (
            surface("Build", dark=True) + text(32, 106, "> build app", 22, "#DCEAFF", mono=True)
            + line("M32 129h204", "#52729C", 4) + trace("M32 129h204", .07, .22, "#80B8FF", 4)
            + appear(position(108, 169, artifact), .17, .24)
        )
    if index == 1:
        return (
            '<path d="M65 96c-24 1-34-16-29-33 4-15 17-23 34-22 6-19 23-30 43-30 25 0 42 15 48 31 25-6 49 8 49 28 0 15-12 26-32 26Z" '
            'fill="#EAF2FF" stroke="#A5C2E4" stroke-width="2"/>'
            + line("M135 100v38", "#A5C2E4", 4)
            + rect(74, 109, 122, 86, "#1D4B80", 10)
            + line("M87 136h96m-96 27h96m-96 18h54", "#95BAE4", 3)
            + move(artifact, "135 67;135 67;135 142;135 142", "0;.29;.53;1")
            + appear(rect(162, 169, 17, 13, MINT, 3), .49, .56)
        )
    return (
        surface("线上监控") + text(32, 104, "app:v1", 24, INK, mono=True)
        + appear(text(178, 103, "在线", 24, TEAL), .63, .70)
        + line("M32 163h204", "#C4D5EA", 2)
        + trace("M32 163h35l13-19 15 30 17-46 15 35h26l13-15 14 15h56", .64, .84, TEAL)
    )


def scene_automation(index: int) -> str:
    mail = rect(0, 0, 61, 42, PALE, 7, "#7FA9D8") + line("M4 5l26 19L57 5", BLUE, 3)
    if index == 0:
        return (
            surface("收件箱") + rect(26, 92, 218, 74, "#F4F8FF", 9, LINE)
            + move(position(39, 106, mail), "-13 0;-13 0;0 0;0 0", "0;.06;.20;1")
            + appear(text(112, 125, "新邮件", 26) + text(112, 151, "附件：发票", 20, MUTED), .10, .23)
        )
    if index == 1:
        return (
            line("M42 95H226", LINE, 5) + trace("M42 95H226", .30, .57)
            + position(17, 74, mail)
            + '<path d="M106 61h58l-21 34v24l-16 9V95Z" fill="#EAF2FF" stroke="#558BCB" stroke-width="3"/>'
            '<path d="M193 79h18l8 8h32v32h-58Z" fill="#D4E7FF" stroke="#558BCB" stroke-width="3" stroke-linejoin="round"/>'
            + text(135, 171, "识别发票", 23, INK, align="middle")
            + text(220, 171, "归档", 23, INK, align="middle")
            + move(rect(-5, -5, 10, 10, "#F5A54E", 2), "80 95;80 95;136 95;224 95;224 95", "0;.30;.42;.57;1")
        )
    return (
        rect(22, 61, 226, 103, "#F7FAFF", 13, LINE)
        + '<path d="M38 125h42l-6-10v-13a15 15 0 0 0-30 0v13Zm15 9a6 6 0 0 0 12 0" fill="#CCDEFA" stroke="#467DBB" stroke-width="2.5"/>'
        + appear(text(91, 107, "发票已归档", 26) + text(91, 138, "已发送通知", 21, TEAL), .64, .78)
    )


def scene_design(index: int) -> str:
    mark = '<path d="M0 62 54 0l54 62Z" fill="#9DC7FD"/><circle cx="77" cy="20" r="17" fill="#136CFC"/>'
    if index == 0:
        return (
            rect(30, 31, 210, 167, "#F7FAFF", 10, LINE)
            + line("M49 114h172M135 52v128", "#BED2EA", 2)
            + position(81, 78, mark)
            + trace("M72 70h126v79H72Z", .08, .23, BLUE, 2)
        )
    if index == 1:
        return (
            rect(34, 45, 146, 143, "#FFFFFF", 12, LINE)
            + rect(165, 60, 70, 114, "#EDF4FF", 8, LINE)
            + '<path d="M182 86l8-8 8 8-8 8Zm0 28 8-8 8 8-8 8Zm0 28 8-8 8 8-8 8Z" fill="#3983E7"/>'
            + line("M204 86h18m-18 28h18m-18 28h18", "#82A4CF", 3)
            + position(52, 77, move(mark, "0 14;0 14;0 0;0 0", "0;.28;.51;1"))
            + trace("M47 69h116v76H47Z", .30, .53, BLUE, 2)
        )
    return (
        surface("原型预览") + position(37, 85, mark)
        + appear(text(158, 119, "首屏", 25)
                 + line("M158 135h63m-63 12h49", "#89A8CD", 3)
                 + rect(158, 160, 62, 23, BLUE, 6), .65, .79)
    )


SCENE_BUILDERS = {
    "documents": scene_documents,
    "engineering": scene_engineering,
    "migration": scene_migration,
    "bank": scene_bank,
    "api": scene_api,
    "chat": scene_chat,
    "rag": scene_rag,
    "agent": scene_agent,
    "development": scene_development,
    "deployment": scene_deployment,
    "automation": scene_automation,
    "design": scene_design,
}

DOMAIN_DESCRIPTIONS = {
    "documents": "把摘录和记录归入提纲，再把提纲扩成定稿。",
    "engineering": "同一地块先放样，再吊装楼板，最后检查完工建筑。",
    "migration": "候鸟从出发地沿水域迁飞，到达新的栖息地。",
    "bank": "沿路线进入银行网点；柜台印章落到表单并留下印记；银行卡从取卡口滑出。",
    "api": "配置端点和密钥；POST 请求通过鉴权网关；返回 200 OK 与 JSON。",
    "chat": "发送缓存问题；问题片段进入语言模型；回答逐段出现。",
    "rag": "用退款问题查知识库；挑出退款条款和渠道说明；回答附上引用。",
    "agent": "为销售周报安排计划；调用数据源和计算工具；汇成周报。",
    "development": "在购物车代码中计算合计；终端跑测试；应用显示同一个合计。",
    "deployment": "构建 app:v1；上传到服务机；同一个版本进入在线监控。",
    "automation": "收到带发票的邮件；识别并归档附件；输出归档通知。",
    "design": "图形从画布构图进入组件，再在最终原型中复用。",
}


def _contains_any(text: str, words: tuple[str, ...]) -> bool:
    normalized = text.lower()
    return any(word.lower() in normalized for word in words)


def infer_domain(labels: list[str]) -> str | None:
    source = "".join(labels)
    for domain, words in (
        ("api", ("API", "密钥", "鉴权", "Token", "请求参数", "响应")),
        ("rag", ("RAG", "检索", "召回", "知识库", "资料源", "引用来源")),
        ("agent", ("Agent", "智能体", "工具调用", "调用工具", "任务规划", "目标拆解", "执行计划")),
        ("chat", ("对话", "提问", "聊天", "模型推理", "上下文", "回答")),
        ("deployment", ("部署", "上线", "云端", "容器", "监控", "服务器")),
        ("development", ("编码", "开发", "代码", "测试", "构建", "调试", "IDE")),
        ("automation", ("自动化", "触发器", "触发任务", "定时", "连接器", "执行链", "执行流程")),
        ("design", ("设计", "画布", "原型", "组件", "配色", "视觉稿")),
        ("migration", ("迁徙", "迁出", "候鸟", "动物", "栖息", "路线")),
        ("bank", ("银行", "银行卡", "办卡", "柜台", "开户", "存款", "贷款")),
        ("engineering", ("工程", "施工", "测绘", "蓝图", "工地", "建设", "验收", "审批")),
        ("documents", ("文档", "文章", "写作", "初稿", "成稿", "收集", "归纳", "资料整理")),
    ):
        if _contains_any(source, words):
            return domain
    return None


def build_scene(domain: str, index: int) -> str:
    return SCENE_BUILDERS[domain](index)


def domain_label(domain: str) -> str:
    return {
        "documents": "文档", "engineering": "工程", "migration": "迁徙", "bank": "银行",
        "api": "API 配置", "chat": "模型对话", "rag": "检索增强", "agent": "智能体",
        "development": "开发", "deployment": "部署", "automation": "自动化", "design": "设计",
    }[domain]
