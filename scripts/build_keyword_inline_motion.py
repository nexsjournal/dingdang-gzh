#!/usr/bin/env python3
"""生成一组以参考 SVG 分镜为底的蓝色关键词行内动画。"""

from __future__ import annotations

from pathlib import Path


OUT = Path(__file__).resolve().parent.parent / "assets" / "custom-inline-motion"
MAIN_DURATION = "7.2s"

INK = "#102A43"
NAVY = "#164E8C"
BLUE = "#1D73D4"
SKY = "#6EB6FF"
CYAN = "#34B5FF"
PALE = "#E8F3FF"
MIST = "#F6FBFF"
GLOW = "#9AE6FF"
MINT = "#B7F1D1"


def animation(tag: str, attribute: str, values: str, times: str, *, duration: str = MAIN_DURATION) -> str:
    values_count = len(values.split(";"))
    splines = ";".join(["0.45 0 0.55 1"] * (values_count - 1))
    return (
        f'<{tag} attributeName="{attribute}" values="{values}" keyTimes="{times}" '
        f'calcMode="spline" keySplines="{splines}" dur="{duration}" repeatCount="indefinite"/>'
    )


def transform(kind: str, values: str, times: str, *, duration: str = MAIN_DURATION) -> str:
    splines = ";".join(["0.45 0 0.55 1"] * (len(values.split(";")) - 1))
    return (
        f'<animateTransform attributeName="transform" type="{kind}" values="{values}" '
        f'keyTimes="{times}" calcMode="spline" keySplines="{splines}" '
        f'dur="{duration}" repeatCount="indefinite"/>'
    )


def fade(content: str, start: float, end: float, hold: float = 0.84) -> str:
    end = max(end, start + 0.03)
    exit_start = min(0.96, max(hold + 0.06, end + 0.08))
    times = f"0;{start:.2f};{end:.2f};{hold:.2f};{exit_start:.2f};1"
    return f'<g opacity="0">{animation("animate", "opacity", "0;0;1;1;0;0", times)}{content}</g>'


def move(content: str, values: str, times: str, start: float, end: float, hold: float = 0.84) -> str:
    return fade(f'<g>{transform("translate", values, times)}{content}</g>', start, end, hold)


def rotate(content: str, values: str, times: str, start: float, end: float, hold: float = 0.84) -> str:
    return fade(f'<g>{transform("rotate", values, times)}{content}</g>', start, end, hold)


def scale(content: str, values: str, times: str, start: float, end: float, hold: float = 0.84) -> str:
    return fade(f'<g>{transform("scale", values, times)}{content}</g>', start, end, hold)


def rotate_at(content: str, angles: str, times: str, cx: float, cy: float, start: float, end: float, hold: float = 0.84) -> str:
    values = ";".join(f"{angle} {cx:g} {cy:g}" for angle in angles.split(";"))
    return fade(f'<g>{transform("rotate", values, times)}{content}</g>', start, end, hold)


def scale_at(content: str, values: str, times: str, cx: float, cy: float, start: float, end: float, hold: float = 0.84) -> str:
    return fade(f'<g transform="translate({cx:g} {cy:g})"><g>{transform("scale", values, times)}{content}</g></g>', start, end, hold)


def shell(name: str, width: float, body: str, view_width: float = 140) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="28" viewBox="0 0 {view_width:g} 28" '
        'style="display:inline-block;vertical-align:-7px;overflow:visible;margin:0 2px" '
        f'aria-hidden="true" data-inline-motion="{name}">'
        '<g opacity="0" data-inline-loop-fade="true">'
        f'{animation("animate", "opacity", "0;0;1;1;0;0", "0;.01;.05;.94;.98;1")}'
        f'{body}</g></svg>'
    )


def ground(width: float = 140) -> str:
    return f'<ellipse cx="{width / 2:g}" cy="25.4" rx="{width * .43:g}" ry="1.25" fill="{PALE}"/>'


def detail_pack(kind: str) -> str:
    """为主体补足参考稿常见的局部姿态和物件状态。"""
    points = (
        (8, 6, 2, -1), (16, 14, -2, 1), (28, 4, 1, -2), (38, 22, -1, 1),
        (50, 6, 2, 1), (59, 20, -2, -1), (82, 5, 1, -2), (92, 21, 2, 1),
        (104, 5, -1, -2), (114, 20, 2, -1), (126, 8, -2, 1), (132, 15, 1, 2),
        (22, 11, 2, -1), (45, 12, -2, 1), (95, 12, 2, -1), (118, 12, -2, 1),
        (64, 4, 1, 2), (76, 23, -1, -2),
    )
    if kind == "rain":
        points = tuple(point for point in points if 20 <= point[0] <= 120)
    result = ""
    for index, (x, y, dx, dy) in enumerate(points):
        start = 0.06 + index * 0.043
        end = start + 0.055
        hold = min(0.93, start + 0.34)
        if kind == "rain":
            shape = f'<path d="M{x} {y}l{-dx:g} 2" stroke="{CYAN}" stroke-width=".55" stroke-linecap="round" stroke-dasharray="3" stroke-dashoffset="3"><animate attributeName="stroke-dashoffset" values="3;3;0;0;3" keyTimes="0;.2;.48;.8;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>'
        elif kind == "frame":
            shape = f'<path d="M{x} {y}h3M{x} {y}v3" stroke="{BLUE}" stroke-width=".55" stroke-linecap="round"/>'
        elif kind == "dragon":
            shape = f'<circle cx="{x}" cy="{y}" r=".7" fill="{GLOW}" stroke="{BLUE}" stroke-width=".25"/>'
        elif kind == "fantasy":
            shape = f'<path d="M{x} {y-1.5}l.5 1 .95.1-.7.65.2.95-.95-.45-.85.45.15-.95-.7-.65.95-.1Z" fill="{GLOW}" stroke="{BLUE}" stroke-width=".2"/>'
        elif kind == "folder":
            shape = f'<rect x="{x}" y="{y}" width="4" height="2.4" rx=".45" fill="{PALE}" stroke="{BLUE}" stroke-width=".4"/><path d="M{x+1} {y+1.2}h2" stroke="{NAVY}" stroke-width=".35" stroke-linecap="round"/>'
        elif kind == "storybook":
            shape = f'<path d="M{x} {y+1.8}V{y}h2l1 1v.8h-3" fill="{PALE}" stroke="{BLUE}" stroke-width=".4" stroke-linejoin="round"/>'
        elif kind == "miniature":
            shape = f'<path d="M{x} {y+2}v-1l1.2-1 1.2 1v1Z" fill="{PALE}" stroke="{BLUE}" stroke-width=".4"/><circle cx="{x+1.2}" cy="{y+1.1}" r=".25" fill="{GLOW}"/>'
        else:
            shape = f'<rect x="{x}" y="{y}" width="3" height="1.5" rx=".4" fill="{PALE}" stroke="{BLUE}" stroke-width=".35"/>'
        result += move(shape, f"0 0;0 0;{dx:g} {dy:g};{dx:g} {dy:g};0 0", f"0;{start:.2f};{end:.2f};{hold:.2f};1", start, end, hold)
    return result


def storybook() -> str:
    body = ground()
    body += f'<path d="M11 21V8.5Q38 5 70 10Q102 5 129 8.5V21Q99 17.6 70 21Q41 17.6 11 21Z" fill="{MIST}" stroke="{INK}" stroke-width="1"/>'
    body += f'<path d="M70 10v11M14 18.3Q42 15 70 20M70 20Q98 15 126 18.3" fill="none" stroke="{SKY}" stroke-width=".65"/>'
    body += move(f'<path d="M13 8.5Q39 5 69 10v2Q40 8 13 11Z" fill="{PALE}" stroke="{BLUE}" stroke-width=".7"/>', "0 0;0 0;0 -1.5;0 -1.5;0 0", "0;.10;.24;.58;1", .10, .18, .72)
    body += move(f'<path d="M71 10Q101 5 127 8.5v2Q100 8 71 12Z" fill="{PALE}" stroke="{BLUE}" stroke-width=".7"/>', "0 0;0 0;0 -1.5;0 -1.5;0 0", "0;.16;.30;.64;1", .16, .24, .76)
    body += scale_at(f'<path d="M-6 8 0-3 6 8Z" fill="{SKY}" stroke="{NAVY}" stroke-width=".55"/><path d="M-2 4h4M-1 1h2" stroke="{INK}" stroke-width=".5" stroke-linecap="round"/>', "0 0;0 0;1 1;1.08 1.08;1 1", "0;.24;.36;.48;1", 70, 10, .24, .32, .8)
    body += fade(f'<g transform="translate(35 13)"><path d="M0 4V-2l3-3 3 3v6M-2 4h12M2 0h2" fill="none" stroke="{NAVY}" stroke-width=".7" stroke-linecap="round" stroke-linejoin="round"/><path d="M-4 4h16" stroke="{SKY}" stroke-width=".55"/></g>', .28, .36, .82)
    body += fade(f'<g transform="translate(104 13)"><path d="M0 4V-2l3-3 3 3v6M-2 4h12M2 0h2" fill="none" stroke="{NAVY}" stroke-width=".7" stroke-linecap="round" stroke-linejoin="round"/><path d="M-4 4h16" stroke="{SKY}" stroke-width=".55"/></g>', .34, .42, .84)
    body += move(f'<circle cx="25" cy="7" r="1.15" fill="{GLOW}"/><circle cx="115" cy="7" r=".9" fill="{GLOW}"/>', "0 0;0 0;0 -3;0 -3;0 0", "0;.38;.52;.76;1", .38, .46, .86)
    body += rotate_at(f'<path d="M18 4l.7 1.4 1.6.2-1.15 1.05.3 1.6-1.45-.75-1.45.75.3-1.6-1.15-1.05 1.6-.2Z" fill="{CYAN}" stroke="{NAVY}" stroke-width=".35"/>', "0;0;18;0;-10;0", "0;.42;.54;.68;.8;1", 19, 6, .42, .5, .88)
    body += rotate_at(f'<path d="M119 4l.7 1.4 1.6.2-1.15 1.05.3 1.6-1.45-.75-1.45.75.3-1.6-1.15-1.05 1.6-.2Z" fill="{CYAN}" stroke="{NAVY}" stroke-width=".35"/>', "0;0;-18;0;10;0", "0;.46;.58;.72;.84;1", 120, 6, .46, .54, .9)
    body += fade(f'<path d="M70 5v-2M68 4h4" stroke="{BLUE}" stroke-width=".65" stroke-linecap="round"/>', .58, .64, .9)
    body += fade(f'<path d="M28 19h20M92 19h20" stroke="{SKY}" stroke-width=".65" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="8;8;0;0;8" keyTimes="0;.54;.7;.9;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .54, .6, .9)
    body += detail_pack("storybook")
    return shell("keyword-storybook", 140, body)


def folder() -> str:
    body = ground()
    body += f'<path d="M10 8h31l4 3h85v11H10Z" fill="{PALE}" stroke="{INK}" stroke-width="1" stroke-linejoin="round"/>'
    body += f'<path d="M10 8h30l4 3H10Z" fill="{SKY}" stroke="{BLUE}" stroke-width=".75"/>'
    body += move(f'<path d="M15 10h37v10H15Z" fill="{MIST}" stroke="{BLUE}" stroke-width=".7"/><path d="M19 13h25M19 16h18" stroke="{SKY}" stroke-width=".7" stroke-linecap="round"/>', "0 0;0 0;4 -1;9 -1;9 0", "0;.10;.28;.5;1", .10, .18, .76)
    body += move(f'<g><path d="M47 9h45v11H47Z" fill="{MIST}" stroke="{NAVY}" stroke-width=".8"/><path d="M52 12h29M52 15h21" stroke="{BLUE}" stroke-width=".7" stroke-linecap="round"/></g>', "0 0;0 0;6 -2;13 -2;13 0", "0;.18;.36;.58;1", .18, .26, .8)
    body += move(f'<g><path d="M76 8h43v12H76Z" fill="{MIST}" stroke="{INK}" stroke-width=".8"/><path d="M81 11h28M81 14h23M81 17h17" stroke="{BLUE}" stroke-width=".65" stroke-linecap="round"/></g>', "0 0;0 0;7 -2;15 -2;15 0", "0;.26;.44;.66;1", .26, .34, .82)
    body += fade(f'<path d="M15 21h108" stroke="{NAVY}" stroke-width="1.2" stroke-linecap="round" stroke-dasharray="108" stroke-dashoffset="108">{animation("animate", "stroke-dashoffset", "108;108;0;0;108", "0;.32;.5;.84;1")}</path>', .32, .4, .86)
    body += move(f'<circle cx="27" cy="17" r="1.5" fill="{CYAN}"/><circle cx="66" cy="16" r="1.5" fill="{CYAN}"/><circle cx="108" cy="16" r="1.5" fill="{CYAN}"/>', "0 0;0 0;0 -2;0 -2;0 0", "0;.42;.56;.76;1", .42, .5, .88)
    body += rotate_at(f'<path d="M119 6l.8 1.6 1.8.2-1.3 1.2.35 1.8-1.65-.85-1.65.85.35-1.8-1.3-1.2 1.8-.2Z" fill="{GLOW}" stroke="{BLUE}" stroke-width=".35"/>', "0;0;22;0;-12;0", "0;.48;.6;.72;.86;1", 120, 8, .48, .56, .9)
    body += fade(f'<path d="M13 5h14M116 5h10" stroke="{SKY}" stroke-width=".7" stroke-linecap="round" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="6;6;0;0;6" keyTimes="0;.58;.7;.9;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .58, .64, .92)
    body += detail_pack("folder")
    return shell("keyword-folder", 140, body)


def still_frame() -> str:
    body = ground()
    body += f'<rect x="25" y="4" width="90" height="17" rx="2.2" fill="{MIST}" stroke="{INK}" stroke-width="1"/>'
    body += f'<path d="M29 8h82M29 18h82" stroke="{SKY}" stroke-width=".6"/>'
    body += f'<path d="M31 6h4M105 6h6M31 19h4M105 19h6" stroke="{BLUE}" stroke-width=".9" stroke-linecap="round"/>'
    body += fade(f'<rect x="42" y="8" width="56" height="9" rx="1.2" fill="{PALE}" stroke="{NAVY}" stroke-width=".8"/>', .08, .16, .76)
    body += fade(f'<path d="M47 15l10-5 8 4 8-5 14 6" fill="none" stroke="{BLUE}" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round"/>', .18, .26, .8)
    body += rotate_at(f'<circle cx="70" cy="12.5" r="4.1" fill="{MIST}" stroke="{NAVY}" stroke-width=".75"/><path d="M70 9.1v6.8M66.6 12.5h6.8M67.6 10.1l4.8 4.8M72.4 10.1l-4.8 4.8" stroke="{SKY}" stroke-width=".55" stroke-linecap="round"/>', "0;0;45;90;135;180;180", "0;.24;.4;.56;.7;.84;1", 70, 12.5, .24, .32, .86)
    body += fade(f'<path d="M18 7h-5v11h5M122 7h5v11h-5" fill="none" stroke="{CYAN}" stroke-width="1" stroke-linecap="round"/>', .28, .36, .84)
    body += move(f'<path d="M35 12h13" stroke="{BLUE}" stroke-width=".8" stroke-linecap="round" stroke-dasharray="13" stroke-dashoffset="13">{animation("animate", "stroke-dashoffset", "13;13;0;0;13", "0;.34;.5;.82;1")}</path>', "0 0;0 0;10 0;18 0;18 0", "0;.34;.52;.72;1", .34, .42, .88)
    body += fade(f'<circle cx="110" cy="12.5" r="2.2" fill="{GLOW}" stroke="{BLUE}" stroke-width=".55"/>', .48, .56, .9)
    body += fade(f'<path d="M111 12.5h8" stroke="{BLUE}" stroke-width=".65" stroke-linecap="round" stroke-dasharray="8" stroke-dashoffset="8">{animation("animate", "stroke-dashoffset", "8;8;0;0;8", "0;.5;.68;.9;1")}</path>', .5, .58, .9)
    body += fade(f'<path d="M42 3h56" stroke="{SKY}" stroke-width=".65" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="8;8;0;0;8" keyTimes="0;.62;.76;.92;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .62, .68, .94)
    body += detail_pack("frame")
    return shell("keyword-still-frame", 140, body)


def rainy_night() -> str:
    body = ground()
    body += f'<rect x="15" y="3" width="110" height="19" rx="2" fill="{INK}" stroke="{NAVY}" stroke-width="1"/>'
    body += f'<circle cx="96" cy="8" r="3.2" fill="{GLOW}"/><path d="M93 8h6" stroke="{PALE}" stroke-width=".5" stroke-linecap="round"/>'
    body += f'<path d="M23 18h20l5-5 5 5h17l5-4 5 4h22" fill="none" stroke="{SKY}" stroke-width=".8" stroke-linejoin="round"/>'
    body += f'<path d="M57 18v-7h11v7M59 14h7" fill="none" stroke="{BLUE}" stroke-width=".7"/>'
    for x, y, length, start in ((24, 5, 6, .08), (33, 4, 7, .14), (42, 6, 5, .2), (75, 4, 7, .26), (84, 6, 5, .32), (108, 4, 7, .38), (116, 6, 5, .44)):
        body += fade(f'<path d="M{x} {y}l-2 {length}" stroke="{CYAN}" stroke-width=".65" stroke-linecap="round" stroke-dasharray="{length + 2}" stroke-dashoffset="{length + 2}">{animation("animate", "stroke-dashoffset", f"{length + 2};{length + 2};0;0;{length + 2}", f"0;{start:.2f};{start+.12:.2f};.82;1")}</path>', start, start + .06, .88)
    body += move(f'<path d="M52 20q14-6 28 0" fill="none" stroke="{SKY}" stroke-width=".6" stroke-linecap="round" stroke-dasharray="2 2"/>', "0 0;0 0;0 2;0 2;0 0", "0;.38;.54;.76;1", .38, .46, .9)
    body += fade(f'<ellipse cx="70" cy="20" rx="11" ry="1.6" fill="none" stroke="{GLOW}" stroke-width=".55"><animate attributeName="rx" values="6;6;11;11;6" keyTimes="0;.48;.62;.82;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></ellipse>', .48, .56, .9)
    body += move(f'<path d="M67 17l3-3 3 3" fill="none" stroke="{PALE}" stroke-width=".7" stroke-linecap="round" stroke-linejoin="round"/><path d="M70 14v6" stroke="{SKY}" stroke-width=".55"/>', "0 0;0 0;0 -2;0 -2;0 0", "0;.52;.66;.82;1", .52, .6, .92)
    body += fade(f'<path d="M29 19h8M103 19h8" stroke="{BLUE}" stroke-width=".75" stroke-linecap="round" stroke-dasharray="3 2"><animate attributeName="stroke-dashoffset" values="5;5;0;0;5" keyTimes="0;.58;.74;.92;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .58, .64, .93)
    body += detail_pack("rain")
    return shell("keyword-rainy-night", 140, body)


def fantasy_scene() -> str:
    body = ground()
    body += f'<path d="M18 21V11Q18 3 28 3h84q10 0 10 8v10" fill="{MIST}" stroke="{INK}" stroke-width="1"/>'
    body += f'<path d="M25 20q15-8 30 0t30 0 30 0" fill="none" stroke="{SKY}" stroke-width=".8"/>'
    body += scale_at(f'<path d="M-15 6 0-9 15 6Z" fill="{PALE}" stroke="{BLUE}" stroke-width=".75"/><path d="M-9 6 0-2 9 6" fill="none" stroke="{NAVY}" stroke-width=".7"/><circle cx="0" cy="-3" r="1.8" fill="{GLOW}"/>', "0 0;0 0;0.7 0.7;1 1;1 1", "0;.10;.25;.42;1", 70, 13, .10, .18, .82)
    body += move(f'<path d="M39 17q5-7 10 0l-2 2H41Z" fill="{SKY}" stroke="{NAVY}" stroke-width=".6"/><path d="M91 17q5-7 10 0l-2 2H93Z" fill="{SKY}" stroke="{NAVY}" stroke-width=".6"/>', "0 0;0 0;0 -3;0 -3;0 0", "0;.24;.38;.66;1", .24, .32, .86)
    for cx, cy, start in ((31, 7, .28), (110, 6, .34), (52, 6, .4), (91, 5, .46)):
        body += rotate_at(f'<path d="M{cx:g} {cy-2:g}l.7 1.4 1.5.2-1.1 1.05.25 1.5-1.35-.7-1.35.7.25-1.5-1.1-1.05 1.5-.2Z" fill="{GLOW}" stroke="{BLUE}" stroke-width=".3"/>', "0;0;22;0;-12;0", f"0;{start:.2f};{start+.1:.2f};.68;.84;1", cx + .5, cy, start, start + .06, .9)
    body += fade(f'<path d="M44 12Q70 4 96 12" fill="none" stroke="{CYAN}" stroke-width=".65" stroke-dasharray="3 2"><animate attributeName="stroke-dashoffset" values="8;8;0;0;8" keyTimes="0;.38;.58;.86;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .38, .46, .9)
    body += move(f'<circle cx="70" cy="7" r="2.2" fill="{MINT}" stroke="{BLUE}" stroke-width=".55"/>', "0 0;0 0;0 -2;0 -2;0 0", "0;.48;.62;.82;1", .48, .56, .92)
    body += rotate_at(f'<path d="M70 2v3M67.4 3.5l2.6 1.5M72.6 3.5 70 5" stroke="{PALE}" stroke-width=".55" stroke-linecap="round"/>', "0;0;45;0;-45;0", "0;.52;.66;.8;.9;1", 70, 4, .52, .6, .94)
    body += fade(f'<path d="M23 18h8M109 18h8" stroke="{BLUE}" stroke-width=".7" stroke-linecap="round" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="6;6;0;0;6" keyTimes="0;.62;.76;.92;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .62, .68, .94)
    body += detail_pack("fantasy")
    return shell("keyword-fantasy-scene", 140, body)


def dragon_ball() -> str:
    body = ground()
    body += f'<circle cx="70" cy="13" r="8.5" fill="{PALE}" stroke="{INK}" stroke-width="1"/><circle cx="70" cy="13" r="6.5" fill="{SKY}" stroke="{BLUE}" stroke-width=".8"/>'
    body += rotate_at(f'<path d="M70 7Q75 10 74 14T70 19Q65 16 66 12T70 7Z" fill="{GLOW}" opacity=".9"/><path d="M68 12q2-2 4 0t-4 2" fill="none" stroke="{MIST}" stroke-width=".65" stroke-linecap="round"/>', "0;0;120;240;360;480;720", "0;.12;.28;.44;.6;.76;1", 70, 13, .12, .2, .84)
    body += f'<circle cx="70" cy="13" r="10.8" fill="none" stroke="{CYAN}" stroke-width=".55" stroke-dasharray="2 2"/>'
    stars = ((70, 2, .16), (78, 5, .24), (81, 13, .32), (76, 21, .4), (64, 21, .48), (59, 13, .56), (62, 5, .64))
    for cx, cy, start in stars:
        body += scale_at(f'<path d="M0-1.5l.45 1.05 1.1.1-.8.75.2 1.1L0 1-.95 1.5l.2-1.1-.8-.75 1.1-.1Z" fill="{GLOW}" stroke="{BLUE}" stroke-width=".25"/>', "0 0;0 0;1 1;1.2 1.2;1 1;0 0", f"0;{start:.2f};{start+.08:.2f};{start+.18:.2f};.84;1", cx, cy, start, start + .05, .92)
    body += fade(f'<path d="M45 13h12M83 13h12" stroke="{SKY}" stroke-width=".65" stroke-linecap="round" stroke-dasharray="4 2"><animate attributeName="stroke-dashoffset" values="6;6;0;0;6" keyTimes="0;.42;.58;.86;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .42, .5, .9)
    body += rotate_at(f'<path d="M47 5l.7 1.5 1.6.2-1.2 1.1.3 1.6-1.4-.8-1.4.8.3-1.6-1.2-1.1 1.6-.2Z" fill="{CYAN}" stroke="{BLUE}" stroke-width=".35"/>', "0;0;30;0;-20;0", "0;.48;.62;.76;.9;1", 48, 6, .48, .56, .94)
    body += fade(f'<path d="M68 13h4M70 11v4" stroke="{MIST}" stroke-width=".65" stroke-linecap="round"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.52;.62;.84;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .52, .58, .92)
    body += detail_pack("dragon")
    return shell("keyword-dragon-ball", 140, body)


def preview() -> str:
    body = ground()
    body += f'<rect x="14" y="3" width="112" height="19" rx="2.2" fill="{MIST}" stroke="{INK}" stroke-width="1"/><path d="M14 7h112" stroke="{SKY}" stroke-width=".7"/>'
    body += f'<circle cx="20" cy="5" r=".8" fill="{CYAN}"/><circle cx="23" cy="5" r=".8" fill="{GLOW}"/><circle cx="26" cy="5" r=".8" fill="{BLUE}"/>'
    body += f'<rect x="23" y="9" width="62" height="9" rx="1.2" fill="{PALE}" stroke="{NAVY}" stroke-width=".7"/><path d="M29 16l10-5 9 4 9-4 18 5" fill="none" stroke="{BLUE}" stroke-width=".8" stroke-linecap="round" stroke-linejoin="round"/>'
    body += fade(f'<path d="M97 9l8 4-8 4Z" fill="{CYAN}" stroke="{NAVY}" stroke-width=".6"/>', .10, .18, .78)
    body += move(f'<path d="M34 12h20" stroke="{GLOW}" stroke-width="1.1" stroke-linecap="round"/>', "0 0;0 0;21 0;39 0;39 0", "0;.18;.38;.58;1", .18, .26, .82)
    body += fade(f'<path d="M28 20h80" stroke="{NAVY}" stroke-width="1.2" stroke-linecap="round" stroke-dasharray="80" stroke-dashoffset="80">{animation("animate", "stroke-dashoffset", "80;80;0;0;80", "0;.28;.48;.86;1")}</path>', .28, .36, .88)
    body += move(f'<circle cx="56" cy="20" r="1.8" fill="{BLUE}" stroke="{MIST}" stroke-width=".5"/>', "0 0;0 0;35 0;50 0;50 0", "0;.36;.52;.72;1", .36, .44, .9)
    body += fade(f'<path d="M109 9v8M105 13h8" stroke="{SKY}" stroke-width=".55" stroke-linecap="round"/>', .46, .54, .9)
    body += fade(f'<path d="M88 8h25" stroke="{SKY}" stroke-width=".6" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="6;6;0;0;6" keyTimes="0;.58;.72;.92;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .58, .64, .94)
    body += detail_pack("frame")
    return shell("keyword-preview", 140, body)


def miniature_world() -> str:
    body = ground()
    body += f'<rect x="16" y="4" width="108" height="18" rx="3" fill="{MIST}" stroke="{INK}" stroke-width="1"/><path d="M22 19q12-8 24 0t24 0 24 0 24 0" fill="none" stroke="{SKY}" stroke-width=".8"/>'
    body += f'<path d="M34 18v-5l5-4 5 4v5M51 18v-4l4-3 4 3v4M85 18v-5l5-4 5 4v5M102 18v-4l4-3 4 3v4" fill="{PALE}" stroke="{NAVY}" stroke-width=".7" stroke-linejoin="round"/><path d="M37 15h3M53 15h3M88 15h3M104 15h3" stroke="{BLUE}" stroke-width=".6" stroke-linecap="round"/>'
    body += move(f'<path d="M70 18v-8M66 13l4-4 4 4" fill="none" stroke="{BLUE}" stroke-width=".8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="70" cy="8" r="2.4" fill="{GLOW}" stroke="{BLUE}" stroke-width=".55"/>', "0 0;0 0;0 -2;0 -2;0 0", "0;.14;.3;.58;1", .14, .22, .8)
    body += scale_at(f'<path d="M0 4Q4-2 8 4" fill="none" stroke="{CYAN}" stroke-width=".8" stroke-linecap="round"/><circle cx="4" cy="1" r="1.7" fill="{GLOW}"/>', "0 0;0 0;1 1;1.14 1.14;1 1", "0;.28;.44;.58;1", 26, 8, .28, .36, .84)
    body += move(f'<rect x="18" y="16" width="5" height="1.8" rx=".9" fill="{CYAN}"/>', "0 0;0 0;28 0;42 0;42 0", "0;.38;.54;.74;1", .38, .46, .9)
    body += fade(f'<path d="M24 7h9M107 7h9" stroke="{SKY}" stroke-width=".7" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="6;6;0;0;6" keyTimes="0;.42;.58;.86;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .42, .5, .9)
    body += rotate_at(f'<path d="M70 4l.7 1.4 1.6.2-1.15 1.05.3 1.6-1.45-.75-1.45.75.3-1.6-1.15-1.05 1.6-.2Z" fill="{MINT}" stroke="{BLUE}" stroke-width=".35"/>', "0;0;20;0;-12;0", "0;.5;.64;.78;.9;1", 71, 6, .5, .58, .94)
    body += fade(f'<path d="M31 20h78" stroke="{BLUE}" stroke-width=".55" stroke-dasharray="2 2"><animate attributeName="stroke-dashoffset" values="6;6;0;0;6" keyTimes="0;.62;.76;.92;1" dur="{MAIN_DURATION}" repeatCount="indefinite"/></path>', .62, .68, .94)
    body += detail_pack("miniature")
    return shell("keyword-miniature-world", 140, body)


BUILDERS = {
    "keyword-storybook.svg": storybook,
    "keyword-folder.svg": folder,
    "keyword-still-frame.svg": still_frame,
    "keyword-rainy-night.svg": rainy_night,
    "keyword-fantasy-scene.svg": fantasy_scene,
    "keyword-dragon-ball.svg": dragon_ball,
    "keyword-preview.svg": preview,
    "keyword-miniature-world.svg": miniature_world,
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, builder in BUILDERS.items():
        path = OUT / filename
        path.write_text(builder(), encoding="utf-8")
        print(f"已生成蓝色关键词动画：{path}")


if __name__ == "__main__":
    main()
