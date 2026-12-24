---
name: mobile-shot
description: Screenshot and check a web page as a phone sees it (touch emulation, real taps, mobile typing, probe for small targets, tiny text and horizontal scroll). Use after changing a page used on phones.
---

# mobile-shot

`mobile-shot URL --out DIR --step 'tap:#name' --step 'compose:Ada' --step 'shot:after' --step 'probe'`

Look at the screenshots, not only the probe. `mobile-shot --help` lists every step and option.
Settings: `mobile-shot config`. Is it set up: `mobile-shot doctor --json`.
`--auth` and `--cookie` show in the process list: test accounts only.
