# Electro

A T3 Code theme for electrical engineers. The colours come from T3 Soft. Behind the chat, engineering drawings draw themselves line by line, and the UI uses electrical symbols.

![Electro in T3 Code, dark mode](screenshots/app-dark.png)

### The drawing, sped up

Each sheet takes about 7 minutes to draw in the app. This time-lapse shows the three sheets drawing, holding and fading out:

![Drawing time-lapse](screenshots/electro-drawing-timelapse.gif)

The same time-lapse in the app (light mode). The drawing stays faint behind the message column:

![App time-lapse](screenshots/electro-app-timelapse.gif)

## What it changes

- **Session background:** a dimmed engineering drawing draws itself in real time. A blue leading edge cools to grey as it moves along. It rotates through three sheets: a single-line diagram, a ladder control schematic and an electronics sheet. Each sheet takes about 7 minutes to draw, holds, fades out, and the next one starts. The drawing fades out behind the message column so text stays readable.
- **Chat header:** a three-phase waveform in CSA phase colours (L1 red, L2 black, L3 blue) moves slowly along the bottom edge.
- **Composer:** while you type, a spark travels around the border.
- **Sidebar thread status:**
  - Working: AC source.
  - Waiting: capacitor.
  - Needs approval: open disconnect.
  - Needs input: push button.
  - Done: lightning bolt.
  - Failed: X.
  - Disconnected: open circuit.
- **Settings toggles:** knife switches. They show an arc flash when closed.
- **Stop button:** emergency stop with a yellow collar. The send button is a lightning bolt.
- **Loading spinners:** a rotating three-phase phasor diagram.
- **Dialogs and the thread details panel:** a drawing-sheet border with a title block.
- **Tooltips:** CAD callouts.
- **Project icons:** terminal blocks.
- **Titles:** DIN-style lettering (Bahnschrift on Windows; it falls back to the system font elsewhere).

Light and dark modes are both included. With *reduce motion* turned on in your OS, the animations are off.

![Electro in T3 Code, light mode](screenshots/app-light.png)

Close-ups of the UI pieces (knife switches, E-stop, send, phasor spinner, terminal-block icon, callout tooltip, drawing-sheet dialog), rendered from the theme CSS on a test page:

![UI details, dark](screenshots/ui-extras-dark.png)
![UI details, light](screenshots/ui-extras-light.png)
![Status symbols](screenshots/icons.png)

## Install

1. Download [`electro.json`](electro.json). On that page, use the *Download raw file* button.
2. In T3 Code, open **Settings → Appearance → Add theme** and pick or drop `electro.json` there.
3. Select **Electro**.

Or copy `electro.json` into your T3 Code themes folder and restart T3 Code:

- Windows: `%USERPROFILE%\.t3\userdata\themes\`
- macOS / Linux: `~/.t3/userdata/themes/`

To go back, pick any other theme in Settings → Appearance.

### Requirements

- A T3 Code build with theme CSS support. Electro was made on T3 Code Nightly 0.1.14 (Chromium 152).
- The background uses the CSS `sibling-index()` function (Chromium 138 or later).
- The theme is 99.6k characters, just under T3 Code's 100k theme CSS limit. That is why it is not in the [t3themes.com](https://t3themes.com) gallery, which allows 20k.

### Performance

The background is an animated SVG that repaints about 8 times per second. While a sheet is drawing, it measured about 5% of one CPU core in headless Chrome, and about 3% between sheets. Hidden sheets are switched off rather than drawn invisibly.

### Selectors may change

Some of the UI touches (status symbols, stop/send buttons, switches, the details panel) target markup in the current T3 Code client. A T3 Code update can rename those, and the affected element will then show its normal look. The palette and background do not depend on this.

## Build it yourself

```
python gen.py 7        # generates electro.svg and electro.uri.txt (7 = random seed for the drawings)
python build_theme.py  # assembles electro.json from t3-soft.json + the CSS
```

- `gen.py`: drawing generator. It builds the three sheets from electrical symbol primitives and schedules every stroke on a shared timeline.
- `build_theme.py`: palette tweaks, conversation background, header waveform, composer spark and small UI touches.
- `status_icons.py`: sidebar status symbols, used as CSS masks.
- `ui_extras.py`: switches, E-stop, send, spinner, dialogs, tooltips, project icons and lettering.
- `tools/`: Playwright scripts that render preview frames (`pip install playwright`, with Chrome installed).

A different seed gives different drawings.

## Credits

The base palette is [T3 Soft](https://t3themes.com/themes/t3-soft/) by octanethegenio, included as `t3-soft.json`.

## License

MIT. See [LICENSE](LICENSE).
