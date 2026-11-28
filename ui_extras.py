"""Electrical touches for the rest of the T3 Code UI: knife-switch toggles, E-stop, lightning send button,
drawing-sheet dialogs, CAD callout tooltips, terminal-block project icons, DIN-style titles, phasor spinner.
Selectors come from the T3 Code 0.1.14 client bundle; a later app update may rename some of them."""
import urllib.parse


def uri(body, vb='0 0 24 24', sw='1.9'):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='%s' fill='none' stroke='black' "
           "stroke-width='%s' stroke-linecap='round' stroke-linejoin='round'>%s</svg>" % (vb, sw, body))
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe="/:='-. ") + '")'


MASK = 'background:currentColor;mask:%s center/contain no-repeat'

# knife switch on a 30x18 track: hinge contact left, jaw contact right
KNIFE_OPEN = uri("<path d='M3 12h4M23 12h4M7 12 20.5 4.5'/><circle cx='7' cy='12' r='1.8' fill='black'/><circle cx='23' cy='12' r='1.8'/>", '0 0 30 18', '1.8')
KNIFE_SHUT = uri("<path d='M3 12h24'/><circle cx='7' cy='12' r='1.8' fill='black'/><circle cx='23' cy='12' r='1.8' fill='black'/>", '0 0 30 18', '1.8')
BOLT = uri("<path d='M13.5 2 4.5 13.5h6.5l-1 8.5 9-11.5h-6.5z' fill='black'/>", sw='1.4')
# mushroom-head pushbutton (emergency stop) seen from the side
ESTOP = uri("<path d='M3.5 11.5a8.5 6.5 0 0 1 17 0z' fill='black'/><path d='M12 11.5v6M7 19.5h10'/>", sw='2')
# phasor diagram: reference circle and three phase vectors 120 deg apart
PHASOR = uri("<circle cx='12' cy='12' r='10' stroke-width='1.4' opacity='.55'/><path d='M12 12V3.5M9.6 6 12 3.5 14.4 6' stroke-width='2.2'/>"
             "<path d='M12 12l6.5 3.8M12 12l-6.5 3.8' stroke-width='1.6'/><circle cx='12' cy='12' r='1.6' fill='black'/>")

SEND = 'svg:has(>path:is([d^="M7 11.5V2.5"],[d^="M8 3L8 13"]))'
STOP = 'button:has(>svg[viewBox="0 0 12 12"]>rect[rx="1.5"])'
SW = '[data-slot="switch"]'
TIP = '[data-slot="tooltip-popup"]'
DLG = ':is([data-slot="dialog-popup"],[data-slot="sheet-popup"])'
MONO = '[data-slot="project-monogram"]>svg'
DIN = 'font-family:Bahnschrift,"DIN Alternate","D-DIN",var(--font-sans,system-ui)'


def css():
    return '\n'.join([
        '/* settings toggles: knife switches */',
        '%s{position:relative}' % SW,
        '%s>[data-slot="switch-thumb"]{opacity:0}' % SW,
        '%s::after{content:"";position:absolute;inset:1px 2px;pointer-events:none;background:var(--background);mask:%s center/contain no-repeat}' % (SW, KNIFE_OPEN),
        '%s:not([data-checked])::after{background:var(--muted-foreground)}' % SW,
        '%s[data-checked]::after{mask-image:%s;animation:e-flash .6s steps(6,end)}' % (SW, KNIFE_SHUT),
        '@keyframes e-flash{0%{filter:drop-shadow(0 0 4px var(--e-spark)) drop-shadow(0 0 2px #fff)}100%{filter:none}}',
        '/* stop generation: E-stop with yellow collar */',
        '%s{box-shadow:0 0 0 2px #f2c200,0 0 10px -2px rgba(255,60,60,.5)}' % STOP,
        '%s>svg{%s;width:15px;height:15px}' % (STOP, MASK % ESTOP),
        '%s>svg>*{display:none}' % STOP,
        '/* send: lightning bolt */',
        '%s{%s;width:15px;height:15px}' % (SEND, MASK % BOLT),
        '%s>*{display:none}' % SEND,
        '/* loading: rotating phasor */',
        'svg[role="status"]{%s}' % (MASK % PHASOR),
        'svg[role="status"]>*{display:none}',
        '/* dialogs: drawing sheet with title block tag */',
        ':is(%s,[data-thread-details-card]){outline:1px solid var(--e-wire);outline-offset:-4px}' % DLG,
        '[data-thread-details-card] section{border-color:var(--e-wire)}',
        '%s::after{content:"ELECTRO  |  DWG E-001  |  SHT 1 OF 1";position:absolute;right:16px;bottom:9px;padding:1px 7px;'
        'font:600 8px/12px ui-monospace,Consolas,monospace;letter-spacing:.08em;color:var(--muted-foreground);opacity:.55;'
        'border:1px solid var(--e-wire);pointer-events:none}' % DLG,
        '/* tooltips: CAD callouts */',
        '%s{border-radius:2px!important;font-family:ui-monospace,Consolas,monospace;font-size:11px;letter-spacing:.02em;'
        'box-shadow:inset 2px 0 0 var(--e-arc),0 0 0 1px var(--e-wire)}' % TIP,
        '/* project icons: terminal blocks with two screws */',
        '%s{border-radius:2px;box-shadow:inset 0 0 0 1px color-mix(in srgb,currentColor 35%%,transparent);'
        'background-image:radial-gradient(circle at 3px 3px,color-mix(in srgb,currentColor 55%%,transparent) .9px,transparent 1.4px),'
        'radial-gradient(circle at calc(100%% - 3px) 3px,color-mix(in srgb,currentColor 55%%,transparent) .9px,transparent 1.4px)}' % MONO,
        '/* engineering lettering */',
        '[data-thread-item],[data-chat-header],[data-slot$="-title"],[data-slot="menu-label"],[data-slot$="group-label"],[data-thread-details-card] :is(h2,h3,[id$="-heading"]){%s}' % DIN,
        '@media (prefers-reduced-motion:reduce){%s[data-checked]::after{animation:none}}' % SW,
    ])


if __name__ == '__main__':
    c = css()
    print(len(c))
