"""Electrical schematic symbols that replace T3 Code's sidebar thread-status icons.
Each symbol is a 24x24 SVG used as a CSS mask, so it takes the status colour (currentColor)."""
import urllib.parse

# status -> (lucide icon it replaces, symbol meaning, svg body)
ICONS = {
    'working':    ('circle-dashed', 'AC source (energised)',
                   "<circle cx='12' cy='12' r='8.5'/><path d='M7 12q2.5-5 5 0t5 0'/>"),
    'waiting':    ('circle-dot-dashed', 'capacitor (charged, standing by)',
                   "<path d='M1.5 12H9M9 5v14M15 5v14M15 12h7.5'/>"),
    'approval':   ('shield-question-mark', 'open disconnect switch (needs closing)',
                   "<path d='M1.5 16H6M18 16h4.5M8.6 14.6 17 6.5'/><circle cx='7.5' cy='16' r='1.6'/><circle cx='16.5' cy='16' r='1.6'/>"),
    'input':      ('message-circle-question-mark', 'push button (needs operator)',
                   "<path d='M1.5 17h3M19.5 17h3M4 12.5h16M12 12.5V5.5M8.5 5.5h7'/><circle cx='6' cy='17' r='1.6'/><circle cx='18' cy='17' r='1.6'/>"),
    'request':    ('user-round', 'receptacle (guest plugging in)',
                   "<path d='M12 2v6M4 8h16M4 8a8 8 0 0 0 16 0M9 12v4M15 12v4'/>"),
    'failed':     ('circle-alert', 'tripped (X)',
                   "<circle cx='12' cy='12' r='8.5'/><path d='m6 6 12 12M18 6 6 18'/>"),
    'done':       ('circle-check', 'lightning bolt (charged)',
                   "<path d='M13.5 2 4.5 13.5h6.5l-1 8.5 9-11.5h-6.5z'/>"),
    'woke':       ('alarm-clock', 'alarm bell',
                   "<path d='M4 18h16M6.5 18v-5.5a5.5 5.5 0 0 1 11 0V18M12 7V3.5M10 21.5h4'/>"),
    'connection': ('unplug', 'open circuit (disconnected)',
                   "<path d='M1.5 12h5M17.5 12h5'/><circle cx='8.5' cy='12' r='2'/><circle cx='15.5' cy='12' r='2'/>"),
}


def uri(body):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
           "stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'>%s</svg>" % body)
    return 'data:image/svg+xml,' + urllib.parse.quote(svg, safe="/:='-. ")


def css():
    out = ['/* sidebar thread status: electrical symbols */']
    for status, (lucide, _, body) in ICONS.items():
        sel = '[data-thread-item] svg.lucide-%s' % lucide
        u = uri(body)
        out.append('%s{background:currentColor;mask:url("%s") center/contain no-repeat}' % (sel, u))
        out.append('%s>*{display:none}' % sel)
    out.append('[data-thread-item] svg.lucide-circle-dashed{animation:e-live 2.4s steps(24,end) infinite}')
    out.append('@keyframes e-live{0%,100%{filter:drop-shadow(0 0 0 transparent)}50%{filter:drop-shadow(0 0 3px currentColor)}}')
    out.append('[data-thread-item] svg.lucide-circle-check{filter:drop-shadow(0 0 2px currentColor)}')
    out.append('@media (prefers-reduced-motion:reduce){[data-thread-item] svg.lucide-circle-dashed{animation:none}}')
    return '\n'.join(out)
