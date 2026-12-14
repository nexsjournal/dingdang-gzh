from engine import EASE_IN_OUT, LINEAR, anim, fade_group, flash, motion, rise, shadow, sparkle


def settle_back(artwork, center):
    center_x, center_y = center
    local = f'<g transform="translate(-{center_x} -{center_y})">{artwork}</g>'
    return motion('scale', local, [(0, '1'), (.79, '1'), (.818, '1.025'), (.892, '.48'), (1, '.48')], origin=center)


def drawn_line(path, color, width, start, end, *, linear=False):
    ease = LINEAR if linear else EASE_IN_OUT
    stroke = anim('stroke-dashoffset', ['1', '1', '0', '0'], [0, start, end, 1], [ease] * 3)
    return (f'<path d="{path}" pathLength="1" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1" stroke-dashoffset="1">{stroke}</path>')


def icon():
    def tile(mark, size, front, edge):
        extent = size / 2
        return (f'<rect x="{-extent + .7}" y="{-extent + 1.1}" width="{size}" height="{size}" rx="1.45" fill="{edge}"/>'
                f'<rect x="{-extent}" y="{-extent}" width="{size}" height="{size}" rx="1.45" fill="{front}"/>'
                f'<path d="M{-extent + 1.4} {-extent + .7}h{size - 2.8}" stroke="#FFFFFF" stroke-width=".45" opacity=".68" stroke-linecap="round"/>' + mark)

    image_mark = '''<rect x="-2.45" y="-1.8" width="4.9" height="3.65" rx=".45" fill="#407A92"/>
    <circle cx="1.16" cy="-.78" r=".51" fill="#FFE4A1"/>
    <path d="M-2.45 1.4-.87-.45.2.57.93.18 2.45 1.64v.2h-4.9Z" fill="#C3EEE0"/>'''
    star_mark = '<path d="M0-2.5.78-.85 2.55-.65 1.28.57 1.62 2.35 0 1.46-1.62 2.35-1.28.57-2.55-.65-.78-.85Z" fill="#8F512D"/>'
    left = motion('rotate', tile(image_mark, 7, '#C9E3E9', '#7FABB8'), [(0, '4'), (.22, '4'), (.35, '-16'), (.40, '-10'), (.73, '-10'), (.84, '2'), (1, '2')])
    left = motion('translate', left, [(0, '15 10'), (.22, '15 10'), (.35, '6.5 12'), (.40, '6.8 12'), (.73, '6.8 12'), (.84, '15 10'), (1, '15 10')])
    right = motion('rotate', tile(star_mark, 7, '#FFDE9D', '#C79450'), [(0, '-5'), (.27, '-5'), (.39, '14'), (.44, '10'), (.74, '10'), (.85, '0'), (1, '0')])
    right = motion('translate', right, [(0, '16 11'), (.27, '16 11'), (.39, '24.8 11.6'), (.44, '24.2 11.6'), (.74, '24.2 11.6'), (.85, '16 11'), (1, '16 11')])
    flower = '''<path d="M0-3.8C2.85-3.8 3.1-1.5 1.8-.25 3.35-.3 4.2 1.85 2.42 3.13 1.28 3.96.26 3.15 0 2.26-.26 3.15-1.28 3.96-2.42 3.13-4.2 1.85-3.35-.3-1.8-.25-3.1-1.5-2.85-3.8 0-3.8Z" fill="#F8FFF5"/>
    <circle cy=".1" r=".91" fill="#28A584"/>'''
    selected = '''<path d="M-8.3-5.7v-2.3h2.3m12 0h2.3v2.3m0 11.4V8H6m-12 0h-2.3V5.7" fill="none" stroke="#0A8168" stroke-width=".65" stroke-linecap="round" stroke-linejoin="round"/>'''
    selected = fade_group(selected, .42, .49, .70, .77)
    center = motion('scale', tile(flower, 12, '#209B7D', '#126959') + selected, [(0, '.36'), (.085, '.36'), (.212, '1.09'), (.255, '1'), (.43, '1'), (.47, '1.055'), (.53, '1'), (1, '1')])
    center = motion('translate', center, [(0, '15.4 13.2'), (.09, '15.4 13.2'), (.22, '15.4 9.3'), (.27, '15.4 9.8'), (1, '15.4 9.8')])
    return settle_back(shadow(15.5, 12) + left + right + center + flash(sparkle(26.3, 3.8), .46, .51, .66), (15.5, 11))


def guideline():
    clipboard = '''
    <path d="M4 5.1 17.6 3.5l2.2 1.55v13.4L6 20.25l-2-1.5Z" fill="#6C8191"/>
    <path d="M4.1 5.05 17.6 3.5v14.3L4.1 19.6Z" fill="#A8BDC8"/>
    <path d="M5.3 5.85 16.55 4.55v12.45l-11.25 1.48Z" fill="#FFF9E9"/>
    <path d="M8.1 4.45 9.4 4.28V3.6l3.55-.41v.65l1.7-.17v2.5l-6.55.78Z" fill="#3A5966"/>
    <path d="M8.85 4.7 13.82 4.1v.59l-4.97.6Z" fill="#9CBBB8"/>
    '''
    rows = []
    for index, (y_pos, start) in enumerate([(8.65, .335), (11.7, .445), (14.76, .555)]):
        rows.append(f'''<path d="M6.45 {y_pos}l1.7-.22v1.66l-1.7.23Z" fill="none" stroke="#8BA3A5" stroke-width=".38"/>
        <path d="M10.21 {y_pos + .35:.2f}l{5.25 - index * .57:.2f}-.63" stroke="#859199" stroke-width=".53" stroke-linecap="round"/>''')
        rows.append(drawn_line(f'M6.7 {y_pos + .67:.2f}l.61.59 1.33-1.82', '#078168', '.68', start, start + .072))
    sheet = rise(clipboard + ''.join(rows), .09, .215, .27, 4.3)
    ruler = '''
    <path d="M0 0h4.15l.6.68v14.55H.6L0 14.55Z" fill="#B3874F"/>
    <path d="M0 0h4.15v14.55H0Z" fill="#F7CF78"/>
    <path d="M3.88.45v13.6" stroke="#FFE8A9" stroke-width=".45"/>
    <path d="M.35 1.45h2.1M.35 3h1.35m-1.35 1.55h2.1M.35 6.1H1.7M.35 7.65h2.1M.35 9.2H1.7m-1.35 1.55h2.1M.35 12.3H1.7m-1.35 1.55h2.1" stroke="#985F32" stroke-width=".38" stroke-linecap="round"/>
    '''
    ruler = motion('rotate', ruler, [(0, '-19'), (.19, '-19'), (.32, '9'), (.39, '7'), (.70, '7'), (.82, '16'), (1, '16')])
    ruler = motion('translate', ruler, [(0, '26 7'), (.17, '26 7'), (.32, '22.8 4.1'), (.39, '22.8 4.25'), (.7, '22.8 4.25'), (.82, '24.2 6.3'), (1, '24.2 6.3')])
    ruler = fade_group(ruler, .16, .23, .75, .84)
    badge = '''<circle cx="18.4" cy="16" r="2.6" fill="#087C64" stroke="#FFFFFF" stroke-width=".5"/>
    <path d="M17.16 16.02l.82.75 1.66-1.61" fill="none" stroke="#FFFFFF" stroke-width=".57" stroke-linecap="round" stroke-linejoin="round"/>'''
    return settle_back(shadow(15.5, 11.5, 20.8) + sheet + ruler + fade_group(badge, .644, .692, .775, .83), (15.5, 11))


def colorful_cursor():
    palette = '''
    <path d="M19 13.55l21.7-1.45 2.65 2.4v4.66l-21.25 1.5L19 19.08Z" fill="#8496A6"/>
    <path d="M19 13.55l21.7-1.45 2.65 2.4-21.25 1.56Z" fill="#FCFDFF"/>
    <path d="M22.1 16.06l21.25-1.56v4.66L22.1 20.66Z" fill="#D9E4E9"/>
    <path d="M23.1 16.92l5.3-.36v2.6l-5.3.35Z" fill="#D4759A"/>
    <path d="M29.89 16.44l5.27-.37v2.6l-5.27.36Z" fill="#DC9B43"/>
    <path d="M36.63 15.96l5.35-.35v2.59l-5.35.36Z" fill="#1D9D87"/>
    '''
    head = 'M0 0 10.75 5.2 6.2 6.02 8.03 9.78 6.02 10.8 3.97 7.18 1.53 10.37Z'
    fill_colors = ['#E39FBC', '#E39FBC', '#F5BB5C', '#F5BB5C', '#52C7AF', '#52C7AF', '#50C8AE', '#50C8AE']
    color = anim('fill', fill_colors, [0, .332, .353, .438, .46, .55, .57, 1], [EASE_IN_OUT] * 7)
    cursor = (f'<path d="{head}" transform="translate(.86 .78)" fill="#325B65"/>'
              f'<path d="{head}" fill="{fill_colors[0]}" stroke="#244B5A" stroke-width=".65" stroke-linejoin="round">{color}</path>'
              '<path d="M.73 1.06 9.2 5.22 5.64 5.57 4.18 6.25Z" fill="#FFF0B9"/>'
              '<path d="M.73 1.06 4.18 6.25 2.02 8.87Z" fill="#F49EAD" opacity=".89"/>'
              '<path d="M.75 1.06 2.02 8.87" fill="none" stroke="#FFFFFF" stroke-width=".48" stroke-linecap="round"/>')
    cursor = motion('scale', cursor, [(0, '.6'), (.24, '.6'), (.33, '.76'), (.35, '.64'), (.39, '.77'), (.46, '.65'), (.5, '.8'), (.56, '.64'), (.66, '1.06'), (.72, '1'), (1, '1')])
    cursor = motion('translate', cursor, [(0, '12.5 5.2'), (.20, '12.5 5.2'), (.34, '25.8 17.8'), (.39, '28.8 12.6'), (.45, '32.3 17.45'),
                                         (.50, '35.3 11.6'), (.56, '39 16.8'), (.665, '25 3.9'), (.72, '25.5 4.25'), (1, '25.5 4.25')])
    taps = []
    for x_pos, y_pos, start, color in [(25.8, 17.8, .33, '#A74270'), (32.3, 17.45, .44, '#A76E2C'), (39, 16.8, .55, '#097C67')]:
        ring = f'<circle r="2.4" fill="none" stroke="{color}" stroke-width=".52"/>'
        ring = motion('scale', ring, [(0, '.32'), (start, '.32'), (start + .08, '1.45'), (1, '1.45')], origin=(x_pos, y_pos))
        taps.append(flash(ring, start, start + .022, start + .085))
    trail = '''<path d="M41 15.2C46.8 12.65 43.6 7.55 30.5 5.3" fill="none" stroke="#7CD3BF" stroke-width=".95" stroke-linecap="round"/>
    <path d="M43.8 15C49.7 11.35 44.5 6.4 33.65 4.82" fill="none" stroke="#EAB364" stroke-width=".74" stroke-linecap="round"/>
    <path d="M46.5 14.67C51.5 9.48 44.2 5.14 37.6 4.4" fill="none" stroke="#E89AB7" stroke-width=".65" stroke-linecap="round"/>'''
    board = shadow(31.2, 14, 21.2) + rise(palette, .085, .2, .25, 3.7)
    return settle_back(board + flash(trail, .566, .64, .79, '.88') + ''.join(taps) + fade_group(cursor, .15, .23, .8, .87), (30, 11))


def play_animation():
    player = '''
    <path d="M9 3 49 1.8l3 2.05V17.6L12 19l-3-1.8Z" fill="#7890A3"/>
    <path d="M9 3 49 1.8v14.25L9 17.2Z" fill="#263E54"/>
    <path d="M10.5 4.18 47.5 3.05v10.3l-37 1.15Z" fill="#CDDFE6"/>
    <path d="M10.5 12.25 47.5 11.13v2.22l-37 1.15Z" fill="#A8CEC8"/>
    <path d="M10.5 14.5 47.5 13.35v1.8l-37 1.1Z" fill="#233D51"/>
    <path d="M49 1.8 52 3.85V17.6l-3-1.55Z" fill="#537184"/>
    <path d="M16.1 15.25l29.7-.89" stroke="#77949D" stroke-width=".45" stroke-linecap="round"/>
    <path d="M22 15.08v-.33m6.95.13v-.33m6.9.12v-.33m6.95.13v-.33" stroke="#ACC0C8" stroke-width=".42"/>
    '''
    play = fade_group('<path d="M12.22 14.49l1.98.67-1.98 1.03Z" fill="#FFFFFF"/>', .19, .24, .325, .375)
    pause = fade_group('<path d="M12.47 14.8v.98m1.01-1.02v.98" stroke="#FFFFFF" stroke-width=".46" stroke-linecap="round"/>', .34, .39, .8, .86)
    progress = drawn_line('M16.1 15.25l29.7-.89', '#71E4BE', '.62', .36, .78, linear=True)
    bead = motion('translate', '<circle r=".65" fill="#E7FFF6"/>', [(0, '16.1 15.25'), (.36, '16.1 15.25'), (.78, '45.8 14.36'), (1, '45.8 14.36')], linear=True)
    ball = '''<ellipse rx="1.91" ry="1.95" fill="#F5A34C" stroke="#BC7039" stroke-width=".42"/>
    <path d="M-1.68.84Q-.08 1.79 1.65.55A1.77 1.77 0 0 1-1.68.84Z" fill="#D98845"/>
    <ellipse cx="-.65" cy="-.82" rx=".65" ry=".38" transform="rotate(-24 -.65 -.82)" fill="#FFF1C3"/>'''
    ball = motion('scale', ball, [(0, '1 1'), (.45, '1 1'), (.48, '1.33 .67'), (.51, '.84 1.13'), (.55, '1 1'), (.60, '1 1'), (.625, '1.22 .76'), (.67, '1 1'), (1, '1 1')])
    arcs = [(.36, .48, (21.7, 2.6), (25.2, 11.15)), (.48, .625, (31, 3.2), (38.9, 10.9)), (.625, .76, (42.3, 7.3), (44.2, 10.55))]
    point = (16.3, 7.9)
    positions = [(0, '16.3 7.9'), (.36, '16.3 7.9')]
    guide = 'M16.3 7.9'
    for start, end, control, target in arcs:
        guide += f'Q{control[0]} {control[1]} {target[0]} {target[1]}'
        for fraction in (.25, .5, .75, 1):
            inverse = 1 - fraction
            x_pos, y_pos = [inverse**2 * first + 2 * inverse * fraction * middle + fraction**2 * last
                            for first, middle, last in zip(point, control, target)]
            positions.append((start + (end - start) * fraction, f'{x_pos:.2f} {y_pos:.2f}'))
        point = target
    positions.append((1, positions[-1][1]))
    ball = motion('translate', ball, positions, linear=True)
    guides = f'<path d="{guide}" fill="none" stroke="#588B92" stroke-dasharray=".65 1" stroke-width=".42" opacity=".77"/>'
    hits = flash('<path d="M22.3 12.4h-1.45m5.9-.12h2" stroke="#FFFFFF" stroke-width=".56" stroke-linecap="round"/>', .47, .495, .56)
    movie = player + play + pause + progress + fade_group(bead, .34, .36, .8, .86) + flash(guides, .36, .52, .77) + ball + hits
    return settle_back(shadow(31, 20, 20.4) + rise(movie, .09, .22, .285, 4.7), (30, 11))


def prepare_assets():
    tray = '''
    <path d="M11.3 13.16 47.5 11.45 52 15.45 16.4 17.8Z" fill="#A3C4C1"/>
    <path d="M11.3 13.16 16.4 17.8v3.05l-5.1-4.7Z" fill="#4D7779"/>
    <path d="M13.25 13.8 47.25 12.25 49.9 15.3 16.95 17.32Z" fill="#345967"/>
    <path d="M17 16.7 48.2 14.85l1.56.63L17 17.6Z" fill="#77A2A1"/>
    '''
    photo = '''<rect x="1.15" y="1.15" width="11.6" height="8.1" rx=".63" fill="#B8DEDF"/>
    <circle cx="10.15" cy="3.1" r="1.11" fill="#F7CC76"/>
    <path d="M1.15 8.32 5.2 3.8l3.05 3.52 1.85-1.62 2.65 2.5v1.05H1.15Z" fill="#4E9789"/>'''
    sound = '''<rect x="1.15" y="1.15" width="11.6" height="8.1" rx=".65" fill="#CEE8DA"/>
    <path d="M3 4.55v1.45m1.57-2.48v3.52m1.56-4.58v5.6m1.57-4.18v2.78m1.56-3.68v4.5m1.57-3.05v1.55" stroke="#147D71" stroke-width=".66" stroke-linecap="round"/>'''
    video = '''<rect x="1.15" y="1.15" width="11.6" height="8.1" rx=".65" fill="#527183"/>
    <path d="M2.04 2.04h1.11m1.33 0H5.6m1.33 0h1.11m1.33 0h1.11m1.33 0h.48m-10.25 6.32h1.11m1.33 0H5.6m1.33 0h1.11m1.33 0h1.11m1.33 0h.48" stroke="#CFDDE1" stroke-width=".48" stroke-linecap="round"/>
    <path d="M6.1 3.63 8.87 5.25 6.1 6.87Z" fill="#FCE4AB"/>'''
    slots = []
    for artwork, x_first, y_first, x_last, y_last, start in [(photo, 3, 4.3, 13.8, 7.4, .23), (sound, 23, 1.8, 24.4, 6.3, .32), (video, 45, 3.8, 35.6, 5.5, .41)]:
        file = ('''<rect x=".7" y=".85" width="13.7" height="10.5" rx="1.15" fill="#6B8694"/>
        <rect width="13.7" height="10.5" rx="1.15" fill="#FFFDF4" stroke="#93A9AF" stroke-width=".43"/>''' + artwork)
        file = motion('skewY', file, [(0, '5'), (start, '5'), (start + .13, '-3.5'), (1, '-3.5')])
        file = motion('translate', file, [(0, f'{x_first} {y_first}'), (start, f'{x_first} {y_first}'),
                                           (start + .13, f'{x_last} {y_last}'), (start + .17, f'{x_last} {y_last + .52}'), (1, f'{x_last} {y_last + .52}')])
        slots.append(fade_group(file, start - .055, start + .03, .805, .865))
    lip = '''<path d="M16.4 17.8 52 15.45v3.04l-35.6 2.36Z" fill="#75A6A2"/>
    <path d="M17.2 18.15 51.2 15.89" stroke="#BFE0D6" stroke-width=".51" stroke-linecap="round"/>
    <path d="M30.65 18.77l5.15-.35" stroke="#3D7172" stroke-width=".6" stroke-linecap="round"/>'''
    badge = '<circle r="2.95" fill="#078267" stroke="#ECFFF3" stroke-width=".52"/><path d="M-1.42.04-.36 1.02 1.62-.97" fill="none" stroke="#FFFFFF" stroke-width=".66" stroke-linecap="round" stroke-linejoin="round"/>'
    badge = motion('scale', badge, [(0, '.3'), (.60, '.3'), (.665, '1.16'), (.71, '1'), (1, '1')], origin=(52.35, 7.45))
    return settle_back(shadow(32, 21, 21.1) + rise(tray, .085, .19, .23, 3.8) + ''.join(slots)
                       + rise(lip, .085, .19, .23, 3.8) + fade_group(badge, .60, .648, .79, .86), (30, 11))


def radio():
    body = '''
    <path d="M7.1 8.25 32.9 6.5l4.25 2.33v9.1L11.25 20.2 7.1 17.82Z" fill="#477B79"/>
    <path d="M7.1 8.25 32.9 6.5l4.25 2.33-25.9 1.97Z" fill="#B2D8C7"/>
    <path d="M11.25 10.8 37.15 8.83v9.1L11.25 20.2Z" fill="#68AAA0"/>
    <path d="M12.5 11.48l23.31-1.76v7.51L12.5 19.2Z" fill="#F2E8D2"/>
    <path d="M13.65 12.65l9.7-.8v4.98l-9.7.85Z" fill="#374F54"/>
    <path d="M14.48 13.58l8.02-.65m-8.02 1.72 8.02-.67m-8.02 1.74 8.02-.69m-8.02 1.76 8.02-.7" stroke="#A4B7B0" stroke-width=".39" stroke-linecap="round"/>
    <path d="M24.55 11.73l9.91-.79v1.95l-9.91.81Z" fill="#7D7459"/>
    <path d="M25.06 12.05l8.85-.7v1.15l-8.85.7Z" fill="#F8D37D"/>
    <path d="M26.1 12.79v-.54m1.52.4v-.53m1.52.41V12m1.52.42v-.54m1.52.41v-.55m1.52.43v-.53" stroke="#9C6A3C" stroke-width=".34"/>
    <circle cx="25.2" cy="16.15" r="1.24" fill="#4B7E7A"/>
    <circle cx="25.05" cy="15.92" r=".78" fill="#A1C8BB"/>
    <circle cx="33.9" cy="15.88" r=".65" fill="#9E7E55"/>
    '''
    tuner = motion('translate', '<path d="M0-.65v1.3" stroke="#B54F3E" stroke-width=".62" stroke-linecap="round"/>',
                   [(0, '25.85 12.66'), (.28, '25.85 12.66'), (.37, '30.3 12.3'), (.425, '28.8 12.42'), (.48, '32.25 12.16'), (1, '32.25 12.16')])
    knob = '''<circle r="1.57" fill="#314E53"/><circle cx="-.15" cy="-.13" r="1.19" fill="#6EA499"/>
    <path d="M0-.58v-.46" stroke="#E8F8ED" stroke-width=".5" stroke-linecap="round"/>'''
    knob = motion('rotate', knob, [(0, '-40'), (.28, '-40'), (.37, '26'), (.425, '-3'), (.48, '57'), (1, '57')], origin=(29.75, 15.8))
    antenna = motion('scale', '<path d="M0 0v-6.28" stroke="#596F82" stroke-width=".7" stroke-linecap="round"/><path d="M-.17-3.65v-2.52" stroke="#C0D6DC" stroke-width=".28"/> <circle cy="-6.42" r=".52" fill="#E4EDF0" stroke="#637B85" stroke-width=".36"/>',
                     [(0, '1 .2'), (.22, '1 .2'), (.37, '1 1.05'), (.41, '1 1'), (.77, '1 1'), (.86, '1 .36'), (1, '1 .36')])
    antenna = f'<g transform="translate(14.8 8.5) rotate(-28)">{antenna}</g>'
    waves = '<path d="M.6-1.2a1.8 1.8 0 0 1 0 2.4m1.82-3.55a3.75 3.75 0 0 1 0 4.7m2.15-5.87a5.8 5.8 0 0 1 0 7.04" fill="none" stroke="#0F9880" stroke-width=".65" stroke-linecap="round"/>'
    broadcast = []
    for start in (.477, .628):
        wave = motion('scale', waves, [(0, '.65'), (start, '.65'), (start + .151, '1.13'), (1, '1.13')], origin=(37.5, 7.1))
        broadcast.append(flash(wave, start, start + .042, start + .151, '.86'))
    tuning_light = fade_group('<circle cx="33.9" cy="15.88" r=".59" fill="#0DA77D"/>', .475, .50, .79, .86)
    return settle_back(shadow(22.85, 14, 20.8) + rise(antenna + body + tuner + knob + tuning_light, .09, .21, .27, 4.4) + ''.join(broadcast), (23, 11))


def forest():
    ground = '''
    <path d="M1.5 15.2 12.8 10.6 29.6 14.6 18 19.45Z" fill="#B6D4A5"/>
    <path d="M1.5 15.2 18 19.45v1.56L1.5 16.8Z" fill="#67967C"/>
    <path d="M18 19.45 29.6 14.6v1.51L18 21.01Z" fill="#456F67"/>
    <path d="M12.4 12.65q1.5-.12 3.5.44c3.65 1.03-2.32 1.55.02 2.55 1.55.69 4.72.7 5.84 2.22l-3.84 1.6c-.18-1.74-4.07-1.9-5.28-2.84-1.33-1.12 3.98-2.31 1.92-2.82q-1.55-.45-3.2-.45Z" fill="#75C6D5"/>
    <path d="M15.44 16.15q1.41.52 3.05.72" fill="none" stroke="#D1F4EC" stroke-width=".43" stroke-linecap="round"/>
    '''
    trees = [
        (11.2, 12.7, .73, .145, '#83B3A1', '#578E86', '#B9DAC2'),
        (17.8, 12.8, .83, .169, '#6CA796', '#42796E', '#A1CDB2'),
        (22.7, 14.03, .83, .197, '#4B9B7C', '#2A7667', '#87C7A7'),
        (6.2, 15.85, .83, .231, '#258F75', '#116758', '#78BFA2'),
        (11, 16.72, 1.03, .258, '#239776', '#096B5A', '#7DCAA2'),
        (25.6, 15.65, 1.05, .28, '#358F76', '#176557', '#83BFA5'),
        (23, 17.1, .62, .315, '#57A886', '#2F7B66', '#94D4AD'),
    ]
    growth = []
    for index, (x_pos, y_pos, size, start, light, dark, tip) in enumerate(trees):
        tree = f'''<path d="M-.37-.15v-2.6h.74v2.6Z" fill="#785F4D"/>
        <path d="M0-11.25 2.3-7.2 1.44-7.19 3.45-3.83 2.44-3.87 4.09-1.49.06-.78-4.08-1.56-2.45-3.87-3.43-3.84-1.45-7.19-2.31-7.16Z" fill="{light}"/>
        <path d="M0-11.25 2.3-7.2 1.44-7.19 3.45-3.83 2.44-3.87 4.09-1.49.06-.78Z" fill="{dark}"/>
        <path d="M-1.12-8.4-.24-9.98M-2.15-5.2l1.16-.4m-1.75 3.2 1.38-.26" stroke="{tip}" stroke-width=".42" stroke-linecap="round"/>'''
        sign = -1 if index % 2 else 1
        tree = motion('rotate', tree, [(0, '0'), (.42, '0'), (.50, str(sign * 5)), (.61, str(-sign * 4)), (.73, '0'), (1, '0')])
        tree = motion('scale', tree, [(0, '0 0'), (start, '0 0'), (start + .105, f'{size} {size * 1.07:.3f}'),
                                      (start + .158, f'{size} {size}'), (1, f'{size} {size}')], origin=(x_pos, y_pos))
        growth.append(tree)
    breeze = flash('<path d="M3.3 5.86q2.6-1.46 4.56.05m10.5-2.65q2.08-1.04 3.96.02" fill="none" stroke="#70A7A3" stroke-width=".47" stroke-linecap="round"/>', .43, .53, .66, '.8')
    return settle_back(shadow(15.5, 12.3, 21.25) + rise(ground, .085, .20, .252, 3.9) + ''.join(growth) + breeze, (15.5, 11))


def diary():
    book = '''
    <path d="M4.2 6.05 10.8 3.9l10.6 1.5 1.35 2.5v10.2l-9.3 2.7-9.25-1.95Z" fill="#994F4D"/>
    <path d="M4.8 6.25 10.95 4.1l10.15 1.3v12.8l-7.72 2.12-8.58-1.64Z" fill="#D5BD9B"/>
    <path d="M5 5.65 11.05 3.98l2.2 1.34v14.35L5 18.26Z" fill="#F5E5C7"/>
    <path d="M13.25 5.32 21.04 3.95v13.76l-7.79 1.96Z" fill="#FFF7E3"/>
    <path d="M13.25 5.5v14.03M5.95 16.69l6.28 1.28" stroke="#C7AC8C" stroke-width=".45" stroke-linecap="round"/>
    <path d="M11.15 10.15 12.37 10.4v8.63l-1.22.96-.65-1.41Z" fill="#CD6E67"/>
    <path d="M14.38 6.63 19.68 5.67M14.38 9.13l5.3-1.04m-5.3 3.61 5.3-1.06m-5.3 3.56 5.3-1.14m-5.3 3.68 5.3-1.19" stroke="#DBC4A5" stroke-width=".42" stroke-linecap="round"/>
    '''
    closed = 'M4.1 5.9Q12.2 3.9 21.55 4.45L21.7 17.4Q12.5 18.4 4.18 18.83Z'
    upright = 'M4.1 5.9Q6.5 4.95 9.45 1.5L9.6 12.8Q6.5 16.95 4.18 18.83Z'
    opened = 'M4.1 5.9Q3.25 5.46 2.58 5.27L2.53 18.2Q3.25 18.42 4.18 18.83Z'
    cover = f'<path d="{closed}" fill="#CE776A" stroke="#9D5752" stroke-width=".49">' + anim(
        'd', [closed, closed, upright, opened, opened, upright, closed, closed],
        [0, .192, .255, .32, .72, .793, .852, 1], [EASE_IN_OUT] * 7,
    ) + '</path>'
    label = fade_group('<path d="M9.54 8.42 16.25 7.8v4.2l-6.71.72Z" fill="#F5D6A2" stroke="#AA6256" stroke-width=".40"/><path d="M11 10.15l3.8-.37m-3.8 1.42 2.4-.24" stroke="#A8775A" stroke-width=".4" stroke-linecap="round"/>',
                       .089, .117, .179, .222)
    writing = (drawn_line('M14.47 8.87q.72-.99 1.23-.2.39.6 1.09-.42.56-.75 1.2-.31l1.58-.28', '#6D5154', '.49', .394, .505, linear=True)
               + drawn_line('M14.47 11.45q.82-.98 1.3-.2.32.63 1.04-.34.56-.75 1.15-.31l1.61-.28', '#6D5154', '.49', .54, .65, linear=True)
               + drawn_line('M14.65 14.03q.78-.84 1.42-.12l1.9-.49', '#8D6670', '.47', .669, .732, linear=True))
    pen = '''<path d="M0 0 .42-2.17 5.32-8.22q.99-.89 1.84-.06.64.66.02 1.48L2.04-.96Z" fill="#3D8F81" stroke="#285C57" stroke-width=".44" stroke-linejoin="round"/>
    <path d="M0 0 .42-2.17l1.62 1.21Z" fill="#E9CA92"/><path d="M0 0 .23-1.01l.72.56Z" fill="#4A5562"/>
    <path d="M1.29-2.47l4.85-5.83" stroke="#A3E0C4" stroke-width=".48" stroke-linecap="round"/><path d="M4-6.64l1.12.94" stroke="#DFBE7C" stroke-width=".53"/>'''
    pen = motion('translate', pen, [(0, '13 7.2'), (.358, '13 7.2'), (.394, '14.47 8.87'), (.425, '15.78 8.28'),
                                   (.47, '17.88 7.99'), (.505, '19.57 7.66'), (.524, '16.2 8.45'), (.54, '14.47 11.45'),
                                   (.577, '16.07 11.11'), (.615, '18.12 10.51'), (.65, '19.57 10.21'), (.669, '14.65 14.03'),
                                   (.699, '16.14 13.63'), (.732, '17.97 13.42'), (.805, '23.1 8.6'), (1, '23.1 8.6')], linear=True)
    pen = fade_group(pen, .326, .38, .754, .814)
    return settle_back(shadow(15, 11, 20.8) + rise(book + writing + cover + label, .085, .19, .234, 4.1) + pen, (15.5, 11))


SECOND_SCENES = [
    ('图标', icon, 0, '选择这个{svg}，它就会出现在工具栏上。', '图块摊开、选中主图标'),
    ('规范', guideline, .47, '先按{svg}逐项核对，再提交这一版。', '标尺对齐、清单逐项打勾'),
    ('彩色光标', colorful_cursor, .24, '用{svg}标出刚刚点击的位置，观众更容易跟上。', '光标依次点取三色、带出彩虹尾迹'),
    ('播放动画', play_animation, .84, '点击按钮{svg}，看看小球落地时的节奏。', '播放启动、小球弹跳、进度推进'),
    ('准备素材', prepare_assets, .62, '开始剪辑前记得{svg}，把照片、声音和视频放到一起。', '图像、音频、视频卡依次入托盘'),
    ('收音机', radio, 1.2, '老式{svg}转到熟悉的频率，音乐慢慢清晰起来。', '天线升起、旋钮调频、信号波扩散'),
    ('森林', forest, 1.45, '越过小溪，一片{svg}从雾里露出来。', '松树由远及近长起、树梢随风摆动'),
    ('日记', diary, 1.66, '回到桌前翻开{svg}，把今天听见的声音写下来。', '翻开封面、笔尖逐行写字、合上书本'),
]
