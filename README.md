# mobile-shot

Screenshot and probe a web page the way a phone sees it, from the command line. It drives a headless Chrome through the DevTools protocol with touch emulation on, so `(pointer:coarse)` and `(hover:none)` rules apply, taps are real touch events, and text can be typed the way a mobile keyboard composes it.

For people (and coding agents) who build web apps used on phones and want to check a change without picking one up.

![A flawed test page captured at 448x930, DPR 2.25](docs/demo.png)

## Install

Python 3.11 or later, Chrome, Chromium or Brave, and the `websockets` package.

```sh
git clone https://github.com/emoubarak/mobile-shot
cd mobile-shot
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python mobile-shot "file://$PWD/tests/fixture.html" --out out
```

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

## Configure

The default device can be changed in a config file: see [docs/instance.md](docs/instance.md).

## Scope

- Owns one throwaway headless browser per run, the steps played in it, the screenshots, the `probe` report and the list of page errors.
- Does not drive your own browser or profile, keep cookies between runs, or emulate iOS Safari.
- Needs no other tool. Uses the first Chrome, Chromium or Brave it finds, or `MOBILE_SHOT_CHROME`; without one it stops with an error.

## Data sources

- The page at the URL you pass: loaded in the headless browser (rendering it is the job), with whatever that page itself requests.
- Settings: local `config.toml` and `MOBILE_SHOT_*` variables.
- `--fake-audio`: a local WAV file served to the page as the microphone.

## Tests

```sh
python3 -m unittest discover -s tests
```

End to end against local pages on random ports; the browser tests are skipped when no browser is installed.

## Design

One Python file. Each run starts its own browser with a throwaway profile on a free port and deletes it afterwards, so runs do not share cookies or state. Rendering uses SwiftShader, so no GPU is touched. `--auth` answers the HTTP Basic challenge of the target origin only, so third parties loaded by the page never receive the password.

## Known limits

- It emulates a phone in desktop Chrome. It does not reproduce iOS Safari, the on-screen keyboard's height, or a real GPU.
- Steps run in order with no automatic waiting after navigation triggered by a tap: add `wait:` steps.
- `--auth` needs the server to send a Basic challenge (401 with `WWW-Authenticate`).
- `--auth` and `--cookie` values are visible in the process list: use it with test accounts.
- The `js:` step runs whatever you pass in the page.

## License

MIT
