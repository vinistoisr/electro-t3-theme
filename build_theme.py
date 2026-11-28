"""Assemble the Electro theme: T3 Soft palette + electrified CSS + animated drawing background."""
import json, os, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
uri = open(os.path.join(HERE, 'electro.uri.txt'), encoding='utf8').read()
soft = json.load(open(os.path.join(HERE, 't3-soft.json'), encoding='utf8'))


def wave(c1, c2, c3):
    """three-phase sine strip: 120x10 tile, one period per tile, phases 120 deg (40 px) apart."""
    def ph(dx, c):
        return ("<path d='M%d 4q40-5 80 0t80 0t80 0t80 0' fill='none' stroke='%s' stroke-width='.9' stroke-opacity='.38'/>" % (-160 + dx, c))
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='160' height='8'>%s%s%s</svg>"
           % (ph(0, c1), ph(53, c2), ph(107, c3)))
    return 'data:image/svg+xml,' + urllib.parse.quote(svg, safe="/:='-. ")


# CSA phase colours: L1 red, L2 black, L3 blue (L2 lightened in dark mode so it shows)
WAVE_L = wave('#d6343d', '#3f3f46', '#1b4ed8')
WAVE_D = wave('#ff5a5f', '#c9ced8', '#4f8bff')

CA = '[data-workspace-area="conversation"]'
css = f"""
:root{{--e-arc:#1b4ed8;--e-spark:#2f8cff;--e-glow:rgba(27,78,216,.30);--e-wire:rgba(27,78,216,.22);--e-bg-op:.42;--e-wave:url("{WAVE_L}")}}
.dark{{--e-arc:#4f8bff;--e-spark:#5cc4ff;--e-glow:rgba(79,170,255,.32);--e-wire:rgba(92,170,255,.20);--e-bg-op:.34;--e-wave:url("{WAVE_D}")}}

/* session background: engineering drawings that draw themselves, ~7 min each, three sheets in rotation */
{CA}{{position:relative;isolation:isolate}}
{CA}::before{{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;
background:url("{uri}") center/cover no-repeat;background-position:right bottom;opacity:var(--e-bg-op);
-webkit-mask-image:linear-gradient(90deg,#000 calc(50% - 600px),rgba(0,0,0,.13) calc(50% - 420px),rgba(0,0,0,.13) calc(50% + 420px),#000 calc(50% + 600px));
mask-image:linear-gradient(90deg,#000 calc(50% - 600px),rgba(0,0,0,.13) calc(50% - 420px),rgba(0,0,0,.13) calc(50% + 420px),#000 calc(50% + 600px))}}
.messages-timeline-scroll{{background:transparent}}

/* chat header: three-phase waveform along the bottom edge */
[data-chat-header]{{background-image:var(--e-wave);background-repeat:repeat-x;background-size:160px 8px;background-position:0 100%;animation:e-ac 40s steps(160,end) infinite}}
@keyframes e-ac{{to{{background-position:160px 100%}}}}

/* composer: a spark travels the border while you type */
@property --e-a{{syntax:"<angle>";inherits:false;initial-value:0deg}}
[data-slot="composer-host"]{{position:relative}}
[data-slot="composer-host"]::after{{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:1.5px;pointer-events:none;
background:conic-gradient(from var(--e-a),transparent 0 82%,var(--e-wire) 93%,color-mix(in srgb,var(--e-spark) 70%,transparent) 97%,transparent 97.5% 100%);
-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;
opacity:0;transition:opacity .5s;animation:e-spin 12s steps(120,end) infinite paused}}
[data-slot="composer-host"]:focus-within::after{{opacity:.6;animation-play-state:running}}
[data-slot="composer-host"]:focus-within{{box-shadow:0 0 0 1px var(--e-wire)}}
@keyframes e-spin{{to{{--e-a:360deg}}}}
.composer-tiptap{{caret-color:var(--e-spark)}}

/* messages and code */
[data-user-message-bubble]{{box-shadow:inset 0 0 0 1px var(--e-wire)}}
.chat-markdown-codeblock{{box-shadow:inset 2px 0 0 var(--e-arc)}}
::selection{{background:color-mix(in srgb,var(--e-spark) 30%,transparent)}}

/* sidebar: energised bus bar on the active thread */
[data-slot="sidebar-inner"]{{box-shadow:inset -1px 0 0 var(--e-wire)}}
[data-thread-item]{{transition:box-shadow .25s}}
[data-thread-item]:hover{{box-shadow:inset 2px 0 0 var(--e-wire)}}
[data-thread-item]:is([data-active="true"],[aria-current="page"],[aria-current="true"],[data-selected="true"]){{box-shadow:inset 2px 0 0 var(--e-spark),inset 14px 0 16px -14px var(--e-glow)}}
[data-slot="project-monogram"] svg{{filter:drop-shadow(0 0 3px var(--e-glow))}}

/* controls */
[data-slot="button"]:focus-visible,[data-slot="input"]:focus-visible,[data-slot="select-trigger"]:focus-visible{{box-shadow:0 0 0 1px var(--e-spark),0 0 14px -2px var(--e-glow)}}
[data-slot="switch"]:is([data-checked],[aria-checked="true"],[data-state="checked"]){{box-shadow:0 0 12px -2px var(--e-glow)}}
:is([data-slot="dialog-popup"],[data-slot="popover-popup"],[data-slot="menu-popup"]){{outline:1px solid var(--e-wire);outline-offset:-1px}}
[data-slot="scroll-area-thumb"]{{background:color-mix(in srgb,var(--e-spark) 32%,transparent)!important}}
::-webkit-scrollbar-thumb{{background:color-mix(in srgb,var(--e-spark) 28%,transparent);border-radius:8px}}

@media (prefers-reduced-motion:reduce){{{CA}::before{{display:none}}[data-chat-header]{{animation:none}}[data-slot="composer-host"]::after{{animation:none}}}}
"""
import status_icons
import ui_extras
css = css.strip() + '\n' + status_icons.css() + '\n' + ui_extras.css()
css = '\n'.join(l for l in css.splitlines() if l.strip())

colors = dict(soft['colors'])
light = dict(soft['variants']['light'])
# electrified tweaks to the T3 Soft palette
colors.update({'focus': '#4f8bff', 'terminalCursor': '#5cc4ff', 'terminalSelection': '#26385c', 'updateForeground': '#5cc4ff'})
light.update({'focus': '#2f6bff', 'terminalCursor': '#1b4ed8', 'terminalSelection': '#c9d6f5'})

theme = {'version': 1, 'name': 'Electro', 'appearance': 'dark', 'canvas': colors['canvas'], 'accent': colors['accent'],
         'colors': colors, 'variants': {'light': light}, 'css': css}
json.dump(theme, open(os.path.join(HERE, 'electro.json'), 'w', encoding='utf8'), indent=2)
small = dict(theme); small['css'] = css.replace(uri, 'data:image/svg+xml,PLACEHOLDER')
json.dump(small, open(os.path.join(HERE, 'electro-theme-small.json'), 'w', encoding='utf8'))
print('css chars', len(css), 'small css', len(small['css']))
