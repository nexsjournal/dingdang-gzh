import re
import subprocess
import sys
from html import escape
from pathlib import Path
from xml.etree import ElementTree


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'output' / 'inline-svg-demo')]

from build_all import render_word
from create_process_motion import frame_rect, storyboard_headers
from engine import EASE_IN_OUT, anim, fade_group, flash, motion, rise, shadow


def outlined(path, color, width):
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def waveform(x_pos, y_pos, amplitudes, step, color, width='.61'):
    path = ' '.join(f'M{x_pos + index * step:g} {y_pos - height / 2:g}v{height:g}'
                    for index, height in enumerate(amplitudes))
    return outlined(path, color, width)


def transcript():
    paper = '''
    <path d="M6.8 6.1 32.9 3.15l5.3 3.18v10.98l-27.45 3.6-3.95-2.25Z" fill="#8294A2"/>
    <path d="M6.8 5.75 32.9 2.8l4.8 3.15v10.66l-27.43 3.55-3.47-2Z" fill="#D5DEE4"/>
    <path d="M7.2 5.3 32.9 2.45l3.76 2.73v10.73L7.2 19.36Z" fill="#FAF7EB" stroke="#9BA8B3" stroke-width=".42"/>
    <path d="M32.9 2.45v3.1l3.76-.37Z" fill="#CAD7DE"/>
    <path d="M9.55 7.29 23.9 5.62" stroke="#95ABB8" stroke-width=".8" stroke-linecap="round"/>
    <path d="M9.55 11.57 32.2 8.95m-22.65 5.83 22.65-2.61m-22.65 5.43 16.1-1.89" stroke="#B4BFC4" stroke-width=".6" stroke-linecap="round"/>
    <path d="M29.8 14.15l3.12-.36v.65l-3.12.37Z" fill="#86A9AD"/>
    '''
    audio = '<rect x="10" y="4.5" width="26" height="5" rx="1.1" fill="#36516A"/>'
    audio += waveform(12, 7, (1, 2, 3, 1.5, 2.7, 1, 1.9, 3.5, 1.6, 2.9, 1.2), 2.2, '#BEE6E2')
    audio = f'<g transform="rotate(-6.6 10 5)">{audio}</g>'
    bars = []
    for x_pos, y_pos, length, start in [(10, 11.5, 6.1, .28), (18.4, 10.53, 7.5, .39), (28, 9.4, 4.8, .49), (10, 14.7, 9.0, .58)]:
        line = f'<path d="M{x_pos} {y_pos}l{length} {-length * .115:.2f}" stroke="#169A82" stroke-width="1.26" stroke-linecap="round"/>'
        bars.append(fade_group(line, start, start + .03, .77, .84))
    seek = motion('translate', outlined('M0-2.35v4.7', '#FFC67A', '.69'),
                  [(0, '12 6.8'), (.28, '12 6.8'), (.58, '34 4.25'), (1, '34 4.25')], linear=True)
    cue = fade_group(outlined('M17.9 10.01q4.2.26 8.45-.95', '#E18C48', '.62'), .57, .63, .77, .84)
    return shadow(22.4, 15.8, 20.85) + rise(paper + audio + ''.join(bars) + seek + cue, .085, .205, .265, 3.9)


def cut_point():
    def strip(light, edge, pattern):
        return (f'<path d="M0 0h11.35l.65.95v7.1H.65L0 7.2Z" fill="{edge}"/>'
                f'<rect width="11.35" height="7.2" rx=".65" fill="{light}"/>'
                + waveform(1.36, 3.68, pattern, 1.35, '#F7FCFB'))

    left = strip('#508FA1', '#30556C', (1.8, 3.7, 2.4, 4.2, 3, 1.7, .9))
    right = strip('#5AADA3', '#30766F', (.8, 1.7, 3.35, 4.5, 2.3, 3.4, 1.5))
    left = motion('translate', left, [(0, '4.12 10.4'), (.43, '4.12 10.4'), (.53, '2.2 10.4'), (.60, '2.5 10.4'), (1, '2.5 10.4')])
    right = motion('translate', right, [(0, '15.47 10.4'), (.43, '15.47 10.4'), (.53, '17.75 10.4'), (.60, '17.45 10.4'), (1, '17.45 10.4')])
    marker = '<path d="M-2.1-1.1 0 1.15l2.1-2.25Z" fill="#EE9D52"/>' + outlined('M0 .8v11.05', '#D9863B', '.66')
    marker = motion('translate', marker, [(0, '7.3 7.45'), (.21, '7.3 7.45'), (.38, '15.46 7.45'), (1, '15.46 7.45')])
    blade = '<path d="M0 0 3.05 1.05 1.03 5.18-.55 5.75Z" fill="#E7EFF4" stroke="#7593A3" stroke-width=".5"/><path d="M0 0 3.05 1.05l-.69 1.39L-.18 1.61Z" fill="#446474"/>'
    blade = motion('translate', blade, [(0, '15.28 2.25'), (.34, '15.28 2.25'), (.435, '15.28 8.55'), (.55, '15.28 4.72'), (1, '15.28 4.72')])
    impact = flash(outlined('M12.9 11.6l-1.6-.85m6.8.85 1.6-.85M15.46 8.75V7.1', '#FFC576', '.55'), .415, .445, .535)
    return shadow(15.5, 12, 20.45) + rise(left + right + marker, .09, .21, .275) + fade_group(blade, .31, .37, .51, .6) + impact


def breathing_space():
    tray = '''<path d="M2 10.7 26.15 8.15l3.2 2.5v6.3l-24.5 2.4L2 17.2Z" fill="#6D8797"/>
    <path d="M2 10.7 26.15 8.15l3.2 2.5L4.85 13.35Z" fill="#C2D7DF"/>
    <path d="M4.85 13.35l24.5-2.7v6.3l-24.5 2.4Z" fill="#D9E8E8"/>
    <path d="M6.6 16.32l20.4-2.08" stroke="#AEC2C4" stroke-width=".35" stroke-dasharray=".4 .65"/>'''
    first = waveform(0, 0, (1.15, 3.4, 4.3, 2.56, 3.45, 1.56, .75), 1.05, '#148679', '.67')
    second = waveform(0, 0, (.85, 1.55, 3.7, 2.55, 4.44, 2.8, 1.38), 1.05, '#2E7B94', '.67')
    first = motion('translate', first, [(0, '8 0'), (.29, '8 0'), (.47, '4.25 0'), (.54, '4.5 0'), (1, '4.5 0')])
    second = motion('translate', second, [(0, '14.75 0'), (.29, '14.75 0'), (.47, '18.3 0'), (.54, '18.05 0'), (1, '18.05 0')])
    mark = outlined('M12 .9v1.55h4.5V.9', '#9C692E', '.48')
    tracks = f'<g transform="translate(2.4 16.5) rotate(-6)">{first}{second}{fade_group(mark, .41, .49, .77, .84)}</g>'
    breath = outlined('M-2.5 1.2c.4-1.74 2.1-1.92 3.36-1.35.75.34 1.66.04 1.92-.76M-1.8 2.38c.9-.68 1.58-.12 2.88-.46', '#2C8D8B', '.48')
    breath = motion('translate', breath, [(0, '16.3 11.3'), (.46, '16.3 11.3'), (.64, '16.3 5.4'), (1, '16.3 5.4')])
    return shadow(15.7, 12.85, 20.35) + rise(tray + tracks, .09, .205, .26) + flash(breath, .46, .59, .79, '.97')


def synchronize():
    stage = '''<path d="M5 5.5 52.8 3.8l3 2.75v11.1L8.2 20.2 5 18.1Z" fill="#547487"/>
    <path d="M5 5.5 52.8 3.8v13.8L5 19.3Z" fill="#A9C1CB"/>
    <path d="M6.7 6.45 51.1 4.9v11.84L6.7 18.3Z" fill="#304C60"/>
    <path d="M8 7.1h4m-4 7.7 4-.12" stroke="#79A5B6" stroke-width=".79" stroke-linecap="round"/>'''
    thumbnail = '''<rect x="0" y="0" width="23" height="4.55" rx=".55" fill="#80A7C8"/>
    <path d="M.55 3.8 3.7.82 6.1 1.35l1.65 2.5Z" fill="#C9E4DC"/>
    <path d="M9 .78v2.95m4.4-2.95v2.95m4.4-2.95v2.95" stroke="#C9DEEA" stroke-width=".52" opacity=".75"/>'''
    top = motion('translate', thumbnail, [(0, '23 6.2'), (.29, '23 6.2'), (.51, '13.7 6.2'), (.56, '14 6.2'), (1, '14 6.2')])
    lower = '<rect x="14" y="12.15" width="33" height="4.4" rx=".55" fill="#408E87"/>'
    lower += waveform(15.45, 14.38, (2.9, 1.7, 3.45, 2, 1, 3.2, 2.6, 1, 2.4, 1.4, 3, 2, 1.2, 2.6, 1.2), 2.1, '#DCF8F0', '.47')
    tracks = f'<g transform="rotate(-2 15 11)">{top}{lower}</g>'
    needle = '<path d="M11.9 5.64h4.2l-2.1 2.04Z" fill="#FFD593"/>'
    needle += '<path d="M14 7.45v9.42" stroke="#F4AA6C" stroke-width=".68" stroke-linecap="round">' + anim(
        'stroke', ['#F4AA6C', '#F4AA6C', '#65E7BB', '#65E7BB'], [0, .497, .56, 1], [EASE_IN_OUT] * 3,
    ) + '</path>'
    result = fade_group('<circle cx="47.63" cy="7.3" r="2.19" fill="#187E6D" stroke="#E2F5EF" stroke-width=".38"/>'
                        + outlined('M46.56 7.34l.75.7 1.36-1.35', '#FAFFFA', '.53'), .546, .605, .788, .86)
    return shadow(30, 20.5, 20.95) + rise(stage + tracks + needle + result, .085, .215, .27)


def export_clip():
    machine = '''<path d="M3.3 13.32 24.25 11.3l3.9 2.62v4.38L7 20.57l-3.7-2.68Z" fill="#526D80"/>
    <path d="M3.3 13.32 24.25 11.3l3.9 2.62L7 16.22Z" fill="#B8CED6"/>
    <path d="M7 16.22l21.15-2.3v4.38L7 20.57Z" fill="#89ADB7"/>
    <path d="M8.98 13.67l14.2-1.52 1.7 1.05-14.52 1.64Z" fill="#365668"/>
    <path d="M9.2 18.24l12.5-1.35" stroke="#526F79" stroke-width=".82" stroke-linecap="round"/>'''
    progress = '<path d="M9.2 18.24l12.5-1.35" fill="none" stroke="#B9F9D6" stroke-width=".82" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">' + anim(
        'stroke-dashoffset', ['1', '1', '0', '0'], [0, .25, .49, 1], [EASE_IN_OUT] * 3,
    ) + '</path>'
    card = '''<path d="M9 3.45 21.45 2l1.4 1.35V12.4L10.4 13.9 9 12.82Z" fill="#294B64"/>
    <path d="M9 3.45 21.45 2v9.35L9 12.82Z" fill="#6499AF"/>
    <path d="M10.1 4.35l10.34-1.2V9.7l-10.34 1.2Z" fill="#C2E7DF"/>
    <path d="M10.1 9.7l3.52-3.53 3.22 2.43 1.16-1.22 2.44 1.47v.85l-10.34 1.2Z" fill="#59A896"/>
    <path d="M14.25 5.3 17.17 6.53l-2.92 2.08Z" fill="#FBFEF5"/>'''
    card = motion('translate', card, [(0, '0 10'), (.49, '0 10'), (.625, '0 -.7'), (.685, '0 0'), (1, '0 0')])
    badge = '<circle r="2.44" fill="#188371" stroke="#EAFFF8" stroke-width=".45"/>' + outlined('M-1.14.06l.73.68 1.57-1.49', '#FFFFFF', '.56')
    badge = motion('scale', badge, [(0, '0'), (.60, '0'), (.682, '1.1'), (.727, '1'), (1, '1')], origin=(24.9, 5.95))
    return shadow(15.75, 11.65, 21.15) + fade_group(card, .49, .562, .783, .861) + rise(machine + progress, .088, .215, .27) + fade_group(badge, .61, .67, .791, .856)


TERMS = {
    '逐字稿': (transcript, 0), '切点': (cut_point, .47), '留白': (breathing_space, .87),
    '声画对齐': (synchronize, 1.29), '导出': (export_clip, 1.68),
}


def process_story():
    def timed(tag, attribute, sequence, times, initial, *, extra=''):
        return (f'<{tag} {initial}><animate attributeName="{attribute}" values="{sequence}" keyTimes="{times}" '
                f'dur="7.6s" repeatCount="indefinite"{extra}/></{tag}>')

    def local_move(inner, sequence, times):
        return (f'<g><animateTransform attributeName="transform" type="translate" values="{sequence}" '
                f'keyTimes="{times}" dur="7.6s" repeatCount="indefinite"/>{inner}</g>')

    def scene(visual, voice):
        return '''<path d="M0 27h270M0 113h270" fill="none" stroke="#E2EAF0" stroke-width="3"/>
            <path d="M14 37h242M14 73h242M14 107h242" fill="none" stroke="#D7E4EA" stroke-width="3"/>
            <path d="M14 13V117m39-104V117m41-104V117m40-104V117m40-104V117m41-104V117m41-104V117" fill="none" stroke="#EAF0F3" stroke-width="2"/>''' + visual + voice

    def image_strip(x_pos, width):
        return (f'<g transform="translate({x_pos} 40)"><path d="M0 0h{width}v29H0Z" fill="#D3E4F1" stroke="#88ABC5" stroke-width="3"/>'
                '<path d="M11 22v-11h15v11m-15 0h15m1-9h3q5 5-3 7M50 23V5h22v18m-11-17v17m-11-9h22" '
                'fill="none" stroke="#527F9E" stroke-width="3" stroke-linecap="round"/></g>')

    def audio_clip(x_pos, width, amplitudes, color, ink):
        return (f'<g transform="translate({x_pos} 78)"><rect width="{width}" height="25" rx="4" fill="{color}"/>'
                + waveform(8, 12.5, amplitudes, 5, ink, '2.5') + '</g>')

    def playhead(extra=''):
        return ('<path d="M-6 17H6L0 23Z" fill="#136CFC"/>'
                f'<path d="M0 22v92" stroke="#136CFC" stroke-width="3">{extra}</path>')

    phrase = audio_clip(100, 70, (8, 14, 7, 12, 18, 11, 4, 10, 15, 11, 9), '#BAE3D9', '#227B72')
    tail = audio_clip(188, 66, (6, 10, 16, 13, 5, 8, 12, 6, 9, 5, 3), '#BAE3D9', '#227B72')
    restart = audio_clip(36, 51, (7, 15, 13, 9, 16, 8, 5, 3), '#FDE1BD', '#A75F39')
    early_picture = image_strip(80, 150)
    origin = scene(early_picture, restart + phrase + tail)
    origin += local_move(playhead(), '18 0;18 0;63 0;63 0;18 0', '0;.035;.19;.96;1')
    origin += timed('rect', 'opacity', '0;0;1;1;0;0', '0;.095;.185;.91;.97;1',
                    'x="33" y="75" width="57" height="31" rx="5" fill="none" stroke="#DB9457" stroke-width="3" opacity="0"')

    clipped = scene(early_picture, phrase + tail)
    lifted = local_move(restart, '0 0;0 0;0 -33;0 -33;0 0', '0;.335;.47;.96;1')
    clipped += ('<g><animate attributeName="opacity" values="1;1;0;0;1" '
                'keyTimes="0;.42;.52;.98;1" dur="7.6s" repeatCount="indefinite"/>' + lifted + '</g>')
    clipped += timed('rect', 'opacity', '0;0;1;1;0;0', '0;.295;.34;.92;.97;1',
                     'x="35" y="77" width="53" height="27" rx="4" fill="none" stroke="#D69356" stroke-width="3" stroke-dasharray="5 5" opacity="0"')
    clipped += '<g transform="translate(100 0)">' + playhead() + '</g>'

    interval = '<path d="M173 101v7h12v-7" fill="none" stroke="#A97443" stroke-width="3" stroke-linecap="round"/>'
    aligned = scene(local_move(early_picture, '0 0;0 0;20 0;20 0;0 0', '0;.59;.735;.96;1'), phrase + tail + interval)
    aligned += '<g transform="translate(100 0)">' + playhead(
        '<animate attributeName="stroke" values="#136CFC;#136CFC;#158A6E;#158A6E;#136CFC" '
        'keyTimes="0;.71;.76;.96;1" dur="7.6s" repeatCount="indefinite"/>',
    ) + '</g>'
    aligned += ('<g transform="translate(230 129)"><g opacity="0"><animate attributeName="opacity" '
                'values="0;0;1;1;0;0" keyTimes="0;.73;.79;.93;.97;1" dur="7.6s" repeatCount="indefinite"/>'
                '<circle r="14" fill="#C3F84A"/><path d="M-6 0l4 4 8-9" fill="none" stroke="#245953" '
                'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    strip = ''.join(f'<g data-storyboard-act="{index}" transform="translate({column} 108)">{art}</g>'
                    for index, (column, art) in enumerate(zip((70, 365, 660), (origin, clipped, aligned)), 1))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="270" viewBox="0 0 1000 270" '
            'role="img" aria-label="同一段口播先框出重录，再移除重录，最后将杯子镜头对齐第一句并保留换气间隔" '
            'data-process-motion="storyboard" font-family="PingFang SC, Microsoft YaHei, sans-serif" '
            'style="display:block;width:100%;height:auto;letter-spacing:0;">'
            + frame_rect(270) + storyboard_headers(['圈出重来', '移开重录', '对齐镜头'])
            + '<path d="m348 167 7 7-7 7m295-14 7 7-7 7" fill="none" stroke="#ABC2DD" stroke-width="3" '
              'stroke-linecap="round" stroke-linejoin="round"/>' + strip + '</svg>')


GREEN = ('按声音选一遍', '每次只挪一条轨道', '手先离开进度条')
YELLOW = ('辅音有没有被切薄', '短促的换气', '最后的尾音')
CHAPTER_LABELS = ('TRANSCRIPT', 'BREATH', 'SYNC', 'FINAL CHECK')
PARAGRAPH = 'margin:0 0 20px;font-size:16px;font-weight:400;line-height:2;letter-spacing:0.3px;text-align:justify;'
PRIMARY = ('display:inline-block;max-width:100%;box-sizing:border-box;vertical-align:baseline;background:#C3F84A;'
           'color:#152641;font-weight:700;line-height:1.65;padding:0 4px;border-radius:4px;margin:0 1px;white-space:normal;')
SECONDARY = 'background:linear-gradient(rgba(255,255,255,0) 58%,#FCE7A6 58%);padding:0 2px;font-weight:600;color:#152641;'


def skill_fragment(script, *args):
    return subprocess.check_output([sys.executable, str(ROOT / 'scripts' / script), *args], text=True).strip()


def write_svg(filename, source):
    (HERE / 'svgs').mkdir(exist_ok=True)
    ElementTree.register_namespace('', 'http://www.w3.org/2000/svg')
    node = ElementTree.fromstring(source)
    ElementTree.indent(node, space='  ')
    (HERE / 'svgs' / filename).write_text(ElementTree.tostring(node, encoding='unicode') + '\n', encoding='utf-8')


def leaf(text):
    return f'<span leaf="">{escape(text)}</span>'


def chapter(number, title):
    image = skill_fragment('embed_chapter_number.py', str(number))
    top = 36 if number == 1 else 76
    return (f'<section style="margin:{top}px 0 28px;"><section style="display:flex;align-items:center;gap:14px;">'
            f'<p style="margin:0;line-height:1;flex-shrink:0;">{image}</p>'
            '<span style="width:1px;height:32px;background:#D8E4EE;flex-shrink:0;"><span leaf=""><br></span></span>'
            '<section style="min-width:0;flex:1;"><p style="margin:0;font-size:18px;font-weight:800;color:#136CFC;'
            f'line-height:1.5;letter-spacing:0.5px;">{leaf(title)}</p>'
            '<p style="margin:5px 0 0;font-size:10px;font-weight:700;color:#C8CED5;letter-spacing:3px;line-height:1;">'
            f'{leaf(CHAPTER_LABELS[number - 1])}</p></section></section></section>')


def build():
    words = {}
    for word, (scene, delay) in TERMS.items():
        write_svg(f'{word}.svg', render_word(word, scene))
        words[word] = render_word(word, scene, delay)
    figure = process_story()
    write_svg('口播剪辑三幕.svg', figure)

    plain = (HERE / 'article.md').read_text(encoding='utf-8').strip().split('\n\n')
    title = plain[0].removeprefix('# ')
    content = [skill_fragment('embed_header.py', '--format', 'gif')]
    markers = re.compile('(' + '|'.join(map(re.escape, (*words, *GREEN, *YELLOW))) + ')')
    used_words = set()
    chapter_number = 0
    for block in plain[1:]:
        if block.startswith('> '):
            quoted = leaf(block.removeprefix('> '))
            content.append('<section style="margin:0 0 32px;border-left:1px solid #136CFC;padding-left:14px;">'
                           '<p style="margin:0;font-size:16px;font-weight:700;color:#152641;line-height:2;'
                           f'text-align:justify;">{quoted}</p></section>')
        elif block.startswith('## '):
            chapter_number += 1
            content.append(chapter(chapter_number, block.removeprefix('## ')))
        else:
            chunks = []
            for part in markers.split(block):
                if part in words and part not in used_words:
                    chunks.append(words[part])
                    used_words.add(part)
                elif part in GREEN or part in YELLOW:
                    style = PRIMARY if part in GREEN else SECONDARY
                    chunks.append(f'<span style="{style}">{leaf(part)}</span>')
                elif part:
                    chunks.append(leaf(part))
            content.append(f'<p style="{PARAGRAPH}">{"".join(chunks)}</p>')
            if block.startswith('下面用同一段录音画三幕'):
                content.append(f'<section style="margin:8px 0 20px;">{figure}</section>')
    if used_words != set(words):
        raise ValueError('样例原稿缺少动画词位')

    content.append(skill_fragment('embed_cat_divider.py'))
    template = (ROOT / 'assets' / 'template-dingdang-gzh.html').read_text(encoding='utf-8')
    start = template.split('  {{顶部横幅}}', 1)[0]
    body = start + '\n'.join(content) + '\n</section>\n'
    (HERE / 'article_dingdang-gzh.html').write_text(body, encoding='utf-8')

    preview_template = (ROOT / 'assets' / 'preview-template.html').read_text(encoding='utf-8')
    heading = ('<header style="padding:24px 16px 16px;"><h1 style="margin:0;color:#152641;font-size:24px;'
               f'line-height:1.3;letter-spacing:-.02em;">{escape(title)}</h1>'
               '<p style="margin:10px 0 0;font-size:12px;color:#66788a;">人造人十号 · 排版样例</p></header>')
    preview = preview_template.replace('{{TITLE}}', escape(title)).replace('<div id="article-content">', heading + '<div id="article-content">')
    preview = preview.replace('<!--GZH_CONTENT-->', body.removeprefix('<meta charset="utf-8">\n').strip())
    (HERE / 'preview.html').write_text(preview, encoding='utf-8')


if __name__ == '__main__':
    build()
