from base64 import b64encode
from pathlib import Path
from xml.etree import ElementTree

from engine import EASE_IN_OUT, EASE_OUT, LINEAR, anim, fade_group, flash, motion, rise, shadow, sparkle, wrap_scene, wrap_svg, wrap_text_morph
from scenes_second import SECOND_SCENES


ROOT = Path(__file__).resolve().parent
SKILL_ASSETS = ROOT.parents[1] / 'assets' / 'inline-svg-words'


def storybook():
    book = '''
    <path d="M9 11Q22 8 30 12Q38 8 51 11L55 16.8 54 18.25Q39 16.3 30 20Q20 16.3 6 18.25L5 17Z" fill="#08775F"/>
    <path d="M9.4 10.2Q21 8.25 30 12Q39 8.25 50.6 10.2L53.4 16.65Q39 14.9 30 18.85Q21 14.9 6.6 16.65Z" fill="#D7C7A8"/>
    <path d="M9.4 9.35Q20.25 7.7 30 11.25V18Q20.5 14.4 6.8 15.9Z" fill="#FFF9EB"/>
    <path d="M30 11.25Q39.75 7.7 50.6 9.35L53.2 15.9Q39.5 14.4 30 18Z" fill="#F0E1C7"/>
    <path d="M30 11.3V18M9 14.8Q20 13.7 28 16.5M32 16.5Q40 13.7 51 14.8" fill="none" stroke="#BDA884" stroke-width=".42" opacity=".78"/>
    <path d="M11 11.45Q16 11 19.5 11.6M10.4 12.4Q15.6 12 18 12.5M40 11.8Q44 10.8 49 11.5M42 12.5Q46 11.8 49.5 12.4" fill="none" stroke="#A49E87" stroke-width=".42" stroke-linecap="round"/>
    '''
    opening = motion('scale', f'<g transform="translate(-30 -15)">{book}</g>', [
        (0, '.25 .12'), (.085, '.25 .12'), (.21, '1.038 1.04'),
        (.27, '1 1'), (.78, '1 1'), (.89, '.43 .14'), (1, '.43 .14'),
    ], origin=(30, 15))

    leaf_rest = 'M30 11.25Q39.7 7.7 50.5 9.45L53.2 15.85Q40 14.45 30 18Z'
    leaf_high = 'M30 11.25Q35.7 3.2 37 2.4L39.5 8.2Q34 11.1 30 18Z'
    leaf_edge = 'M30 11.25Q29.4 3.7 28.2 2.6L29.7 9Q30.2 12.9 30 18Z'
    leaf_left = 'M30 11.25Q19.8 7.6 9.5 9.4L6.8 15.85Q19.8 14.45 30 18Z'
    page = (
        f'<path d="{leaf_rest}" fill="#FFF9EB" stroke="#CEBD9D" stroke-width=".35">'
        + anim('d', [leaf_rest, leaf_rest, leaf_high, leaf_edge, leaf_left, leaf_left],
               [0, .20, .265, .31, .385, 1], [EASE_IN_OUT, EASE_OUT, LINEAR, EASE_IN_OUT, EASE_IN_OUT])
        + anim('fill', ['#F1E4CB', '#F1E4CB', '#FFF9EB', '#E3CFAD', '#FFF9EB', '#FFF9EB'],
               [0, .20, .265, .31, .385, 1], [EASE_IN_OUT] * 5) + '</path>'
    )

    landscape = '''
    <path d="M14 12.5 24.5 7.5 31.6 12.5 40 9.3 47 13.5 36.7 14.5 30 16.8 20.8 14.7Z" fill="#A7E1C9"/>
    <path d="M25 12.7 28.8 12.4 34 13.75 28 14.75 29.5 16.15 27.75 15.8 25.6 14.4 31.55 13.7Z" fill="#F5EEE0"/>
    <path d="M16 11V7.3M42 12V7.2" stroke="#875D45" stroke-width=".65"/>
    <path d="M12.7 10.55 16 4.25 19.25 10.6 16 11.2ZM39.1 11.4 42 5.5 45 11.45 42 12Z" fill="#0DA77D"/>
    <path d="M16 4.25 19.25 10.6 16 11.2ZM42 5.5 45 11.45 42 12Z" fill="#08775F"/>
    <path d="M24 8.05 29 7.55V12.9L24 13.15Z" fill="#FFF0C7"/>
    <path d="M29 7.55 33 9.4V12.25L29 12.9Z" fill="#D7AB72"/>
    <path d="M22.7 8.55 26.8 4.3 30.5 8.05 24 8.8Z" fill="#EA7364"/>
    <path d="M26.8 4.3 31.05 5.85 34 9.8 30.5 8.05Z" fill="#AC4948"/>
    <path d="M25.5 12.95V10.65L27.05 10.5V12.85" fill="#B77B54"/>
    <path d="M30 9.75 31.5 10.2V11.35L30 10.95Z" fill="#F8FCFF"/>
    '''
    details = fade_group(rise(landscape, .34, .46, .51, 5.5), .35, .44, .77, .84)
    stars = flash(sparkle(37.5, 4.4), .47, .53, .69) + flash(sparkle(21, 4.8, '#34D399'), .55, .61, .74)
    return shadow(30, 21.5) + opening + fade_group(page, .19, .208, .375, .398) + details + stars


def folder():
    back = '''
    <path d="M8 5.9Q8 4.9 9.3 4.85L16.7 4.35 19.1 6.05 34.7 4.95Q36.25 4.85 36.35 6.1L37 15.7 8.55 18.4Z" fill="#B97022"/>
    <path d="M8.5 5.45 16.75 4.8 19 6.5 35.4 5.35 35.85 14.95 9.2 17.6Z" fill="#FBBF62"/>
    <path d="M9.5 6.5 16.35 5.96 18.15 7.26 21 7.05" fill="none" stroke="#FFE3A0" stroke-width=".65" stroke-linecap="round"/>
    <path d="M9.8 16.25 35.8 13.8 36.6 16.8 10.5 19Z" fill="#BB6A27"/>
    '''
    papers = '''
    <path d="M15 3.8 31.7 2.15 32.3 13.1 15.85 15.3Z" fill="#9ACAC0"/>
    <path d="M12.9 5 26.7 3.7 30.45 6.4 31 14.9 13.55 16.65Z" fill="#FAFCFF" stroke="#B1BECA" stroke-width=".42"/>
    <path d="M26.7 3.7 27 6.75 30.45 6.4Z" fill="#D3DEE7"/>
    <path d="M15.5 7.9 25.6 6.9M15.65 9.8 27.8 8.55M15.8 11.5 24.2 10.65" fill="none" stroke="#8F9EAC" stroke-width=".55" stroke-linecap="round"/>
    <path d="M15.5 7.9 18.7 7.58" stroke="#0DA77D" stroke-width=".65" stroke-linecap="round"/>
    '''
    papers = motion('translate', papers, [
        (0, '1 3'), (.22, '1 3'), (.37, '0 -.8'), (.43, '0 0'),
        (.66, '0 0'), (.8, '1 3'), (1, '1 3'),
    ])
    papers = fade_group(papers, .24, .32, .72, .79)
    closed = 'M9 8.85L37 6.55Q38 6.55 37.9 7.65L36.6 17.2Q36.5 18 35.3 18.15L10.7 20Q9.8 20 9.7 19Z'
    opened = 'M7.15 12.35L40 9.55Q41.05 9.45 40.5 10.4L36.6 17.6Q36.25 18.3 35.3 18.45L10.7 20Q9.8 20 9.7 19Z'
    front = f'<path d="{closed}" fill="#F3AA42" stroke="#C27B2F" stroke-width=".45">' + anim(
        'd', [closed, closed, opened, opened, closed, closed], [0, .19, .33, .66, .82, 1], [EASE_IN_OUT] * 5,
    ) + '</path>'
    accents = fade_group('''
    <path d="M8.5 13.05 39.5 10.4" stroke="#FFD887" stroke-width=".6" stroke-linecap="round"/>
    <path d="M15.3 15.45 21.7 14.9 21 16.5 15.85 16.95Z" fill="#FFF2CC"/>
    <path d="M16.35 16.12 19.9 15.8" stroke="#C59253" stroke-width=".35" stroke-linecap="round"/>
    ''', .28, .358, .67, .73)
    return shadow(23, 15.8, 20.7) + rise(back + papers + front + accents, .085, .185, .235, 5)


def still_frame():
    landscape = '''
    <path d="M2.1 2.15H22.9V14.9H2.1Z" fill="#C9E5EE"/>
    <circle cx="18.1" cy="5.3" r="1.55" fill="#FFF0BC"/>
    <path d="M2.1 10.75 8.55 4.5 14.3 11.1 17.7 7.8 22.9 11.65V14.9H2.1Z" fill="#718BA1"/>
    <path d="M6.78 6.2 8.55 4.5 10.55 6.78 9 6.7 8.3 7.3Z" fill="#F5FAFC"/>
    <path d="M2.1 12.1 7.4 10.75 12.9 12.7 18.6 10.95 22.9 12.4V14.9H2.1Z" fill="#3C8275"/>
    <path d="M8.2 14.9 13.4 12.6 15.05 12.9 13.2 14.9Z" fill="#A5DAD4"/>
    '''
    focus = fade_group('''
    <path d="M8.3 7V5.65h1.45m5.3 0h1.45V7m0 3v1.35h-1.45m-5.3 0H8.3V10" fill="none" stroke="#FFFFFF" stroke-width=".58" stroke-linecap="round"/>
    <path d="M11.5 8.5h1.8m-.9-.9v1.8" stroke="#FFFFFF" stroke-width=".36" opacity=".85"/>
    ''', .35, .41, .48, .54)
    hold = fade_group('''
    <rect x="17" y="10" width="5.1" height="4.05" rx=".65" fill="#253647" opacity=".84"/>
    <path d="M18.85 11.05v1.95m1.35-1.95v1.95" stroke="#FFFFFF" stroke-width=".65" stroke-linecap="round"/>
    ''', .51, .56, .8, .86)
    artwork = '''
    <path d="M2.1 0H25L26.1 1.5V17.15H2.1L0 15.9Z" fill="#8492A5"/>
    <path d="M.35.25H24.75V16.15H.35Z" fill="#F8FAFC" stroke="#A6B3C3" stroke-width=".5"/>
    <path d="M1.4 1.45H23.6V15.55H1.4Z" fill="#48596D"/>
    ''' + landscape + focus + flash('<rect x="2.1" y="2.15" width="20.8" height="12.75" fill="#FFFFFF"/>', .46, .485, .535, '.86') + hold
    frame = motion('skewY', artwork, [(0, '-15'), (.095, '-15'), (.28, '5'), (.35, '4'), (1, '4')])
    frame = motion('translate', frame, [(0, '2.3 7'), (.09, '2.3 7'), (.25, '2.3 2'), (.32, '2.3 2.4'), (1, '2.3 2.4')])
    return shadow(15.7, 12.9, 21.1) + frame


def rainy_night():
    sky = '''
    <path d="M3.2 3.2 26 2.1 29.7 4.85 29.7 17.9 6.8 19.8 3.2 17.55Z" fill="#25354D"/>
    <path d="M3.2 3.2 26 2.1 26 16.5 3.2 18Z" fill="#304866"/>
    <path d="M26 2.1 29.7 4.85V17.9L26 16.5Z" fill="#16253B"/>
    <path d="M3.2 16.6 26 15.2 29.7 17.9 6.8 19.8 3.2 18Z" fill="#53748B"/>
    <path d="M3.2 18 6.8 19.8 29.7 17.9V19L6.8 21 3.2 19.2Z" fill="#314B62"/>
    <path d="M5 15.85V9.4L10 9.1v6.1l2-.12V7l5-.31v8.1l1.6-.1V11l5-.35v3.7Z" fill="#172C44"/>
    <path d="M6.2 11.1 7.45 11v.82l-1.25.1ZM8.3 13.1l1.15-.09v.8l-1.15.08ZM13.2 9l1.05-.08v.85l-1.05.06ZM15 11.7l1.17-.1v.82l-1.17.09ZM20 12.55l1.15-.08v.75l-1.15.09Z" fill="#FFD47D"/>
    <path d="M22.4 4.05a2.65 2.65 0 1 0 2.3 3.5 2.7 2.7 0 0 1-2.3-3.5Z" fill="#FFE8AF"/>
    <path d="M7.1 7.1c.1-1.1 1.7-1.8 2.6-.92.45-1.4 2.82-1.67 3.5-.25.92-.35 1.84.18 1.93.9Z" fill="#7792A8"/>
    <path d="M7 18l4.6-.38m3.9.53 5.9-.5m-.5-.8 3.9-.28" stroke="#8EBBD2" stroke-width=".35" stroke-linecap="round"/>
    '''
    rain = []
    for x_pos, y_pos, phase in [(6, 5, .24), (13, 3.5, .30), (20, 5.5, .34), (25, 7.5, .27), (11, 7, .38), (16.5, 6, .43), (23, 7, .40)]:
        for offset in (0, .23):
            start = phase + offset
            drop = f'<path d="M{x_pos} {y_pos}l-1.05 2.45" fill="none" stroke="#BCE8F7" stroke-width=".43" stroke-linecap="round"/>'
            falling = motion('translate', drop, [(0, '0 0'), (start, '0 0'), (start + .15, '-2.1 6.3'), (1, '-2.1 6.3')], linear=True)
            rain.append(flash(falling, start, start + .018, start + .15, '.92'))
    for x_pos, y_pos, start in [(10, 17.5, .41), (20, 17.3, .52), (14, 18.3, .65), (22, 16.7, .72)]:
        ring = '<ellipse rx="2.15" ry=".6" fill="none" stroke="#BCE8F7" stroke-width=".38"/>'
        widening = motion('scale', ring, [(0, '.2'), (start, '.2'), (start + .12, '1.2'), (1, '1.2')], origin=(x_pos, y_pos))
        rain.append(flash(widening, start, start + .03, start + .12))
    return shadow(16, 12.2, 21) + rise(sky, .085, .21, .27, 4) + ''.join(rain)


def fantasy_scene():
    far_islands = '''
    <path d="M7 10.2 12 8.9 16.3 9.85 11.4 11.3Z" fill="#B9DECE"/>
    <path d="M7 10.2 11.4 11.3 16.3 9.85 13.5 13.2 10.3 13.9Z" fill="#8AA5AA"/>
    <path d="M45.6 10.2 50.2 8.65 55 9.6 50.9 11.2Z" fill="#C0E6D5"/>
    <path d="M45.6 10.2 50.9 11.2 55 9.6 52.8 13 49.6 13.8Z" fill="#97ADAF"/>
    <path d="M7 15.45Q10.6 14.5 14.4 15.2M45.8 16Q50.2 15.1 55.3 15.5" fill="none" stroke="#C7DFE6" stroke-width=".65" stroke-linecap="round"/>
    '''
    island = '''
    <path d="M14 13.9 24 10.5 39 11 47 14.1 36.5 17.55 24 17.4Z" fill="#7AD2AA"/>
    <path d="M14 13.9 24 17.4 36.5 17.55 47 14.1 42 18.65 32.5 21 27.5 20.8 21 19.7Z" fill="#52667B"/>
    <path d="M14 13.9 24 17.4 27.5 20.8 21 19.7ZM36.5 17.55 47 14.1 42 18.65 32.5 21Z" fill="#8699A8"/>
    <path d="M20 15.35 24 17.4 36.5 17.55 42.2 15.7 39 17.8 36.45 18.45 28 18 24 18.35Z" fill="#3EAA84"/>
    <path d="M17.15 13.85 21.5 12.5 24.6 13.1 20.7 14.35ZM37.4 14 41.2 13.1 44.7 14.05 40.5 15.4Z" fill="#ADE8BA"/>
    <path d="M34.25 16.35 37.5 15.05 40.85 14.9 38.7 16.2 36.15 20.35 35 20.7 35.45 17.15Z" fill="#66C9E1"/>
    <path d="M36.7 16.65 35.6 20.4" stroke="#D6F7FC" stroke-width=".45" stroke-linecap="round"/>
    '''
    arch = '''
    <path d="M23 14.2V8.35a7.15 7.15 0 0 1 14.3 0v5.15l-2.35 1.55V8.8a5 5 0 0 0-10 0v5.7Z" fill="#627B8B"/>
    <path d="M21 14.75V8.95a7.2 7.2 0 0 1 14.4 0v6.14l-2.35.35V9.2a4.85 4.85 0 0 0-9.7 0v5.9Z" fill="#D9E6E5"/>
    <path d="M23.35 15.1V9.2a4.85 4.85 0 0 1 9.7 0v6.24Z" fill="#C9F1D9" opacity=".84"/>
    <path d="M23.8 13.9q4.7-5 8.8-2.9m-7.15 2.1q2.7-4.25 6.7-4.4" fill="none" stroke="#62CFAD" stroke-width=".56" opacity=".9"/>
    <path d="m22.05 8.9 1.25.02m1.15-5.02 1 1m4.5-1.92-.24 1.21m4.12 2.07-1.02.75m.54 6.2 1.13.02" stroke="#9EADBA" stroke-width=".42" stroke-linecap="round"/>
    '''
    trail = '<path d="M13 13.85C18 7.6 40 7.05 47.7 9.15" fill="none" stroke="#6FDABC" stroke-width=".62" stroke-linecap="round" stroke-dasharray="2.3 2"/>'
    return (shadow(30, 17, 21.7) + fade_group(rise(far_islands, .10, .22, .27), .10, .19, .79, .88, '.8')
            + rise(island, .085, .20, .25, 5) + fade_group(rise(arch, .21, .34, .39, 5), .21, .30, .79, .87)
            + flash(trail, .38, .49, .67, '.8') + flash(sparkle(28.1, 8.9, '#FFFFFF'), .36, .45, .56)
            + flash(sparkle(41.5, 5.7), .48, .56, .70) + flash(sparkle(17, 6.8, '#34D399'), .59, .65, .79))


def dragon_ball():
    star = 'M0-.97.28-.31 1-.27.45.18.61.9 0 .52-.61.9-.45.18-1-.27-.28-.31Z'
    stars = ''.join(f'<path transform="translate({x_pos} {y_pos})" d="{star}"/>' for x_pos, y_pos in [(-1.9, -1.8), (1.9, -1.8), (-1.9, 1.8), (1.9, 1.8)])
    ball = f'''
    <circle r="7.45" fill="#AE4B20"/>
    <circle cy="-.18" r="7.08" fill="#F79532"/>
    <path d="M-6.25 2.3C-2.45 6.05 4.45 4.95 6.67.7A6.75 6.75 0 0 1-6.25 2.3Z" fill="#D36825"/>
    <path d="M-5.9.7a5.95 5.95 0 0 1 10.25-4.7 6.3 6.3 0 0 0-10.25 4.7Z" fill="#FFCF73"/>
    <circle cy="-.25" r="5.6" fill="#FFB34A" opacity=".72"/>
    <g fill="#B93732">{stars}</g>
    <ellipse cx="-3.6" cy="-4.45" rx="2.15" ry=".8" transform="rotate(-28 -3.6 -4.45)" fill="#FFF2C6"/>
    <circle cx="-5.15" cy="-2.85" r=".38" fill="#FFF8DE"/>
    <path d="M1.4 6.15q3.5-1.3 4.6-3.6" fill="none" stroke="#FFC258" stroke-width=".46" stroke-linecap="round"/>
    '''
    core = motion('scale', ball, [(0, '.27'), (.085, '.27'), (.25, '1.075'), (.31, '1'), (.53, '1.035'), (.63, '1'), (.79, '1'), (.89, '.55'), (1, '.55')])
    core = motion('translate', core, [(0, '15.5 17.5'), (.085, '15.5 17.5'), (.29, '15.5 10.8'), (.5, '15.5 9.25'), (.73, '15.5 11'), (1, '15.5 11')])
    orbit = '<path d="M2.65 12.2C2 8.75 24.2 5.1 28.3 8.5C32 11.8 9.15 17.4 3.2 13.3" fill="none" stroke="#F6B954" stroke-width=".52" stroke-linecap="round"/>'
    pearl = '<circle r="2.1" fill="#C76528"/><circle cx="-.1" cy="-.19" r="1.85" fill="#FFB747"/><circle cx="-.65" cy="-.75" r=".42" fill="#FFF3CD"/>'
    left = motion('translate', pearl, [(0, '.8 15'), (.25, '.8 15'), (.37, '4.4 11'), (.49, '6.35 8.9'), (.59, '9.2 7.4'), (1, '9.2 7.4')])
    right = motion('translate', pearl, [(0, '30 7.5'), (.29, '30 7.5'), (.4, '27 10.6'), (.51, '24.55 13'), (.62, '21.6 12.8'), (1, '21.6 12.8')])
    ring = motion('scale', '<ellipse rx="9.3" ry="5.8" fill="none" stroke="#FFD271" stroke-width=".55"/>',
                  [(0, '.65'), (.55, '.65'), (.72, '1.36'), (1, '1.36')], origin=(15.5, 10.5))
    return (shadow(15.5, 8.9) + flash(orbit, .30, .46, .68, '.75') + fade_group(left, .24, .30, .54, .61)
            + core + fade_group(right, .29, .37, .57, .64) + flash(ring, .55, .59, .72)
            + flash(sparkle(24.6, 4), .52, .6, .73) + flash(sparkle(5.2, 15.3), .63, .69, .80))


def preview_scene():
    front = '''
    <path d="M.5 0H24.4L26.4 1.55V14.95H1.85L0 13.7Z" fill="#77869A"/>
    <path d="M.35.2H24.25V14.1H.35Z" fill="#F5F8FA" stroke="#9CAABB" stroke-width=".45"/>
    <path d="M.6 1.15Q.6.5 1.25.5H23.3q.7 0 .7.65V3.55H.6Z" fill="#D9E2E9"/>
    <circle cx="2" cy="2.08" r=".42" fill="#EF7879"/>
    <circle cx="3.5" cy="2.08" r=".42" fill="#F6BA60"/>
    <circle cx="5" cy="2.08" r=".42" fill="#40BF9D"/>
    <path d="M8.2 2.1h12.3" stroke="#F7FAFC" stroke-width=".8" stroke-linecap="round"/>
    <path d="M1.25 4.15H23.4V12.3H1.25Z" fill="#263D51"/>
    <path d="M1.25 10.3 7.1 6.8l4.7 3.6 5-2.8 6.6 3.15v1.55H1.25Z" fill="#3D7D77"/>
    <path d="M2.3 13.05h20.1" stroke="#B8C5D0" stroke-width=".45" stroke-linecap="round"/>
    '''
    progress = fade_group('<path d="M2.3 13.05h17" pathLength="1" fill="none" stroke="#0DA77D" stroke-width=".55" stroke-linecap="round" stroke-dasharray="1 1" stroke-dashoffset="1">'
                          + anim('stroke-dashoffset', ['1', '1', '0', '0'], [0, .41, .72, 1]) + '</path>', .39, .43, .78, .85)
    play = fade_group('<circle cx="12.15" cy="8.2" r="2.7" fill="#101D29" opacity=".72"/><path d="M11.35 6.8 13.7 8.2 11.35 9.6Z" fill="#FFFFFF"/>', .25, .30, .42, .48)
    screen = motion('skewY', front + progress + play, [(0, '10'), (.09, '10'), (.28, '-5'), (.34, '-4'), (1, '-4')])
    screen = rise(f'<g transform="translate(1.45 5.7)">{screen}</g>', .085, .21, .275, 5)
    iris = motion('translate', '<circle r="1.33" fill="#0DA77D"/><circle r=".65" fill="#132C2C"/><circle cx="-.3" cy="-.36" r=".27" fill="#FFFFFF"/>',
                  [(0, '0 0'), (.47, '0 0'), (.55, '-.75 0'), (.63, '.35 0'), (.74, '0 0'), (1, '0 0')])
    eye = '<path d="M-4 0C-1.62-2.9 1.62-2.9 4 0 1.62 2.9-1.62 2.9-4 0Z" fill="#FBFFFF" stroke="#9CB4B9" stroke-width=".52"/>' + iris
    eye = motion('scale', eye, [(0, '1 1'), (.61, '1 1'), (.635, '1 .1'), (.666, '1 1'), (1, '1 1')], origin=(23.3, 5.75))
    return shadow(14.9, 12.3, 20.8) + screen + fade_group(rise(eye, .33, .43, .48, 2.4), .33, .41, .78, .86)


def miniature_world():
    slab = '''
    <path d="M4 13.65 26.5 8.55 55.6 13.6 34 19.9Z" fill="#9BD7A9"/>
    <path d="M4 13.65 34 19.9V22L4 15.9Z" fill="#9A7961"/>
    <path d="M34 19.9 55.6 13.6V15.68L34 22Z" fill="#6C594C"/>
    <path d="M4 13.65 34 19.9V20.58L4 14.42Z" fill="#397E64"/>
    <path d="M34 19.9 55.6 13.6V14.3L34 20.58Z" fill="#2B6E5A"/>
    <path d="M7.65 13.9 27 9.45 51.5 13.64 34.1 18.85Z" fill="#B2E1AE"/>
    <path d="M10.2 14 18.65 11.95 26.15 13.5 29.2 15.15 23.4 16.95 17.3 15.62Z" fill="#72BDD3" stroke="#D0F0EC" stroke-width=".46"/>
    <path d="M12.7 14.25 18.65 13m1.55 2.82 4.1-.95" stroke="#D6F3F2" stroke-width=".38" stroke-linecap="round"/>
    <path d="M27.2 10.85 35 11.55 41.9 13.8 34 16.0 36.8 17.85 34.2 18.55 31 16 38.7 13.8 31.95 11.9 25.8 11.2Z" fill="#EDE0B5"/>
    <path d="M7 15.8 11 16.65m7 1.4 6.3 1.3m16.2.2 5.2-1.5m1.55-.42 2.3-.66" stroke="#CCB196" stroke-width=".4" stroke-linecap="round" opacity=".7"/>
    '''
    houses = '''
    <path d="M27.8 6.9 33 6.3v6.2l-5.2.78Z" fill="#F5E8C4"/>
    <path d="M33 6.3 36.1 7.75v5l-3.1-.25Z" fill="#C9A879"/>
    <path d="M27.05 7.46 30 3.5l3.95 3.13-6.17 1.15Z" fill="#E77868"/>
    <path d="M30 3.5l3.7.84 3.3 3.88-3.05-1.59Z" fill="#AB4F50"/>
    <path d="M29.5 12.96v-2.4l1.55-.24v2.44m2.8-3.55 1.1.46v1.08l-1.1-.4" fill="#916952"/>
    <path d="M40 8.9 44.1 8.45v5.08L40 14.6Z" fill="#F4E7C4"/>
    <path d="M44.1 8.45 46.75 9.9v3.25l-2.65.38Z" fill="#C6A475"/>
    <path d="M39.15 9.43 41.9 6.45l2.9 2.5-4.8.67Z" fill="#3B9F8F"/>
    <path d="M41.9 6.45l2.85.78 2.7 3.12L44.8 8.95Z" fill="#26766F"/>
    <path d="M41.5 11.1 42.75 10.9v1.2l-1.25.25Z" fill="#91B8AF"/>
    <path d="M23.2 13.1 25.7 12.5 30.4 14.95 27.9 15.55Z" fill="#BE8658"/>
    <path d="M23.95 13.15 28.6 15.3m-3.8-2.42 4.6 2.21" stroke="#EAD2A4" stroke-width=".42"/>
    '''
    trees = []
    for x_pos, y_pos, size, start in [(13.5, 12.9, .78, .23), (19.5, 11.55, 1, .18), (48, 14.15, .86, .26), (39.2, 11.8, .63, .24), (15.9, 13.55, .49, .27)]:
        tree = '''<path d="M0 0v-2" stroke="#8A6146" stroke-width=".7"/><path d="M-2.3-1.3 0-7.2 2.35-1.4 0-.75Z" fill="#31AB88"/><path d="M0-7.2 2.35-1.4 0-.75Z" fill="#087E64"/><path d="M-1.55-2.65.1-3.07" stroke="#91E0B8" stroke-width=".4"/>'''
        trees.append(fade_group(rise(f'<g transform="translate({x_pos} {y_pos}) scale({size})">{tree}</g>', start, start + .11, start + .16, 3), start, start + .1, .78, .86))
    hiker = '<circle cy="-1.55" r=".55" fill="#F1BD88"/><path d="M-.48-.98.36-1.03.53.23-.32.42Z" fill="#EC785A"/><path d="M-.22.27-.62 1.05m.83-.82.48.68" stroke="#2E5061" stroke-width=".37" stroke-linecap="round"/>'
    hiker = motion('translate', hiker, [(0, '34.5 17.6'), (.45, '34.5 17.6'), (.56, '31.8 15.98'), (.66, '36.2 14.7'), (.76, '38.5 13.8'), (1, '38.5 13.8')])
    world = slab + fade_group(rise(houses, .17, .34, .4, 5), .17, .30, .80, .88) + ''.join(trees) + fade_group(hiker, .40, .46, .76, .85)
    world = motion('rotate', f'<g transform="translate(-30 -14)">{world}</g>', [(0, '-4'), (.08, '-4'), (.25, '1.8'), (.42, '0'), (.66, '-2'), (.82, '0'), (1, '0')], origin=(30, 14))
    return shadow(30, 21, 21.85) + rise(world, .08, .19, .25, 5)


SCENES = [
    ('绘本故事', storybook, 0, '翻开{svg}，纸页掀过去，一座小屋和两棵树从书脊旁立了起来。', '开书、翻页、纸景弹起'),
    ('文件夹', folder, .44, '把这一版放进{svg}，展开就能看到里面的分镜稿。', '翻开封面、抽出纸张、合拢'),
    ('静帧', still_frame, .91, '在画面定格时截取一张{svg}，仔细看山脊和远处的光。', '相框转入、取景、闪光定格'),
    ('雨夜', rainy_night, .23, '镜头切到{svg}，窗里还亮着灯，雨滴在路面上散开。', '夜景升起、斜雨落下、水纹扩散'),
    ('幻想场景', fantasy_scene, .68, '下一幕过渡到{svg}，一扇发亮的门立在悬浮的小岛上。', '浮岛升起、门洞发亮、光屑散开'),
    ('龙珠', dragon_ball, 1.28, '把散落的{svg}聚在一起，中央的四星球在光环中亮起。', '四星球浮起、侧珠靠拢、光环扩张'),
    ('预览', preview_scene, .36, '先打开{svg}看看效果，播放进度会沿着画面底部走一遍。', '窗体展开、眼睛扫视、进度推进'),
    ('微缩世界', miniature_world, 1.62, '镜头俯看这个{svg}，湖边有树、小屋和沿着弯路前行的人。', '地台抬起、房树升起、小人沿路移动'),
]


def render_word(word, scene, delay=0):
    artwork = fade_group(wrap_scene(scene()), .085, .127, .844, .887)
    root = wrap_svg(word, wrap_text_morph(word) + artwork)
    if delay:
        for tag in ('animate', 'animateTransform'):
            root = root.replace(f'<{tag} ', f'<{tag} begin="{delay:g}s" ')
    return root


def build(scenes=SCENES, preview_name='preview.html', *, embedded_downloads=False):
    (ROOT / 'svgs').mkdir(exist_ok=True)
    SKILL_ASSETS.mkdir(exist_ok=True)
    ElementTree.register_namespace('', 'http://www.w3.org/2000/svg')
    article_rows, gallery_rows = [], []
    for word, scene, delay, sentence, action in scenes:
        svg = render_word(word, scene)
        source = ElementTree.fromstring(svg)
        ElementTree.indent(source, space='  ')
        source_xml = ElementTree.tostring(source, encoding='unicode') + '\n'
        filename = f'{word}.svg'
        (ROOT / 'svgs' / filename).write_text(source_xml, encoding='utf-8')
        (SKILL_ASSETS / filename).write_text(source_xml, encoding='utf-8')
        download = f'href="svgs/{filename}" download'
        if embedded_downloads:
            encoded = b64encode(source_xml.encode('utf-8')).decode('ascii')
            download = f'href="data:image/svg+xml;base64,{encoded}" download="{filename}"'
        article_rows.append('<p>' + sentence.format(svg=render_word(word, scene, delay)) + '</p>')
        gallery_rows.append(f'''<li>
          <div class="stage">{svg}</div>
          <div class="caption"><h3>{word}</h3><p>{action}</p></div>
          <a {download}>SVG <span aria-hidden="true">↓</span></a>
        </li>''')
    template = (ROOT / 'preview.template.html').read_text(encoding='utf-8')
    preview = template.replace('<!-- ARTICLE -->', '\n'.join(article_rows)).replace('<!-- GALLERY -->', '\n'.join(gallery_rows))
    (ROOT / preview_name).write_text(preview, encoding='utf-8')


if __name__ == '__main__':
    build()
    build(SECOND_SCENES, 'preview-02.html', embedded_downloads=True)
