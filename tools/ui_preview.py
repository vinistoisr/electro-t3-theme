"""Render the new UI pieces from the built theme CSS into frames/ui_extras.png (dark and light)."""
import json, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
css = json.load(open(os.path.join(HERE, 'electro-theme-small.json'), encoding='utf8'))['css']
BODY = """
<div class='row'>
 <span data-slot='switch' data-unchecked class='sw' style='background:var(--input)'><span data-slot='switch-thumb'></span></span>
 <span data-slot='switch' data-checked class='sw' style='background:var(--primary)'><span data-slot='switch-thumb'></span></span>
 <button class='rb' style='background:#dc2626;color:#fff'><svg width='12' height='12' viewBox='0 0 12 12' fill='currentColor'><rect x='2' y='2' width='8' height='8' rx='1.5'/></svg></button>
 <button class='rb' style='background:var(--primary);color:#fff'><svg width='14' height='14' viewBox='0 0 14 14' fill='none'><path d='M7 11.5V2.5M7 2.5L3 6.5M7 2.5L11 6.5' stroke='currentColor' stroke-width='1.8'/></svg></button>
 <svg role='status' class='spin' width='18' height='18' viewBox='0 0 24 24'><path d='M21 12a9 9 0 1 1-6.2-8.6' stroke='currentColor' fill='none'/></svg>
 <span data-slot='project-monogram'><svg viewBox='0 0 16 16' style='width:22px;height:22px;background-color:color-mix(in srgb,currentColor 14%,transparent)'><text x='8' y='10.8' text-anchor='middle' fill='currentColor' font-size='8.25' font-weight='700' font-family='monospace'>PD</text></svg></span>
 <div data-slot='tooltip-popup' style='position:relative;background:var(--popover);padding:4px 8px'>Open in editor</div>
</div>
<div class='row'><div data-thread-item style='padding:4px 8px'>Electro theme for T3 Code</div><div data-chat-header style='padding:4px 8px'>Chat header title</div></div>
<div data-slot='dialog-popup' style='position:relative;width:520px;height:150px;background:var(--popover);border:1px solid var(--border);border-radius:14px;padding:20px'>
 <div data-slot='dialog-title' style='font-size:17px;font-weight:600'>Settings</div><p>Dialog body text</p></div>
"""
PAGE = """<!doctype html><html class='%s'><head><style>
:root{--background:#f6f6f6;--muted-foreground:#71717a;--input:#d4d4d8;--primary:#1b4ed8;--popover:#fff;--border:#e4e4e7;color:#18181b}
.dark{--background:#141414;--muted-foreground:#a1a1aa;--input:#3f3f46;--primary:#346bf1;--popover:#1d1d1f;--border:#2a2a2e;color:#e4e4e7}
body{margin:0;padding:24px;background:var(--background);font:14px system-ui}
.row{display:flex;gap:18px;align-items:center;margin-bottom:22px}
.sw{display:inline-flex;--thumb-size:18px;height:20px;width:34px;border-radius:99px;padding:2px}
.sw>span{display:block;width:16px;height:16px;border-radius:99px;background:var(--background)}
.rb{width:32px;height:32px;border-radius:99px;border:0;display:flex;align-items:center;justify-content:center}
%s</style></head><body>%s</body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 620, 'height': 330}, device_scale_factor=2)
    for mode in ('dark', 'light'):
        pg.set_content(PAGE % (mode, css, BODY)); pg.wait_for_timeout(900)
        os.makedirs(os.path.join(HERE, 'frames'), exist_ok=True); pg.screenshot(path=os.path.join(HERE, 'frames', 'ui_%s.png' % mode))
    b.close()
print('ok')
