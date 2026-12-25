# mobile-shot

<p align="center"><img src="docs/banner.svg" alt="mobile-shot: screenshot and probe a web page the way a phone sees it" width="100%"></p>

[![tests](https://github.com/emoubarak/mobile-shot/actions/workflows/test.yml/badge.svg)](https://github.com/emoubarak/mobile-shot/actions/workflows/test.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

**Check your web page on a phone layout without picking up a phone: screenshots, touch events and a list of layout problems.**

- **Touch, not a narrow window.** `(pointer:coarse)` and `(hover:none)` apply, and taps are real touch events.
- **A probe report.** Sideways scroll, small touch targets, tiny text, form fields that make iOS Safari zoom.
- **A throwaway browser per run.** Your own browser and profile are not driven.

It emulates a phone in desktop Chrome, not iOS Safari ([known limits](#known-limits)).

<p align="center">
<img src="docs/demo.png" alt="A flawed test page captured at 448x930, DPR 2.25, after typing a name and tapping the button, cropped to the content" width="30%" align="top">
<img src="docs/probe.svg" alt="The probe report printed for the same test page" width="65%" align="top">
</p>

<p align="center"><sub>Left: after typing a name and tapping the button. Right: what the first command below prints.</sub></p>

## Install

Python 3.11 or later, Chrome, Chromium or Brave, and the `websockets` package.

```sh
git clone https://github.com/emoubarak/mobile-shot
cd mobile-shot
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python mobile-shot "file://$PWD/tests/fixture.html" --out out
ln -s "$PWD/mobile-shot" ~/.local/bin/mobile-shot   # optional; needs websockets for the system Python
mobile-shot doctor
```

## What it does

Screenshot and probe a web page the way a phone sees it, from the command line. It drives a headless Chrome through the DevTools protocol with touch emulation on, so `(pointer:coarse)` and `(hover:none)` rules apply, taps are real touch events, and text can be typed the way a mobile keyboard composes it.

For people (and coding agents) who build web apps used on phones and want to check a change without picking one up.

## Use

From the clone:

```sh
.venv/bin/python mobile-shot http://localhost:3000 --out shots \
  --step 'tap:#name' --step 'compose:Ada Lovelace' --step 'tap:#order' \
  --step 'shot:after' --step 'probe'
```

`.venv/bin/python mobile-shot --help` lists every step (tap, click, swipe, scroll, type, compose, recompose, commit, key, js, shot, full, probe, wait) and option (`--dark`, `--desktop`, `--auth`, `--cookie`, `--fake-audio`, `--insecure`, `--w`, `--h`, `--dpr`).

`probe` reports what usually goes wrong on a phone. On the test page above it prints ([full output](docs/demo-output.txt)):

```
"hscroll": 604,
"smallTargets": ["button.dot \"info\" 24x24"],
"tinyText": ["p.tiny \"Ten pixel legal text.\" 10px"],
"smallInputs": ["input#name \"Ada\" 14px"],
```

The thresholds are 40 px for touch targets, 12 px for text and 16 px for form fields (below that, iOS Safari zooms in on focus).

## Configuration

`mobile-shot install` writes a commented `config.toml` if there is none (there is no service); `MOBILE_SHOT_HOME` moves its folder. `mobile-shot config`, `doctor`, `status` and `uninstall` do what their names say.

The default device can be changed in a config file: see [docs/instance.md](docs/instance.md).

## Scope

- Owns one throwaway headless browser per run, the steps played in it, the screenshots, the `probe` report and the list of page errors.
- Does not drive your own browser or profile, keep cookies between runs, or emulate iOS Safari.
- Needs no other tool. Uses the first Chrome, Chromium or Brave it finds, or `MOBILE_SHOT_CHROME`; without one it stops with an error.

## Data sources

- The page at the URL you pass: loaded in the headless browser (rendering it is the job), with whatever that page itself requests.
- Settings: local `config.toml` and `MOBILE_SHOT_*` variables.
- `--fake-audio`: a local WAV file served to the page as the microphone.

## Works with

- Works with any installed Chrome, Chromium or Brave; without one, it stops with an error.

## Tests

```sh
python3 -m unittest discover -s tests
```

End to end against local pages on random ports; the browser tests are skipped when no browser is installed.

## Design

One command and a small module for the common verbs. Each run starts its own browser with a throwaway profile on a free port and deletes it afterwards, so runs do not share cookies or state. Rendering uses SwiftShader, so no GPU is touched. `--auth` answers the HTTP Basic challenge of the target origin only, so third parties loaded by the page never receive the password.

## Known limits

- It emulates a phone in desktop Chrome. It does not reproduce iOS Safari, the on-screen keyboard's height, or a real GPU.
- Steps run in order with no automatic waiting after navigation triggered by a tap: add `wait:` steps.
- `--auth` needs the server to send a Basic challenge (401 with `WWW-Authenticate`).
- `--auth` and `--cookie` values are visible in the process list: use it with test accounts.
- The `js:` step runs whatever you pass in the page.

## License

MIT
