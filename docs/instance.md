# Local settings

Nothing is required. To change the default device or browser, create `~/.config/mobile-shot/config.toml` (or point `MOBILE_SHOT_CONFIG` at another file):

```toml
[defaults]
w = 448                  # CSS pixels
h = 930
dpr = 2.25
model = "Pixel 8 Pro"    # used in the user agent and client hints
android = "16"
chrome_version = "142"
ua = ""                  # full user agent; empty builds it from the three values above
chrome = ""              # browser binary; empty finds Chrome, Chromium or Brave
insecure = false         # accept invalid TLS certificates (self-signed dev servers)
```

| Environment variable | Effect |
|---|---|
| `MOBILE_SHOT_CONFIG` | config file path |
| `MOBILE_SHOT_CHROME` | browser binary |
| `MOBILE_SHOT_INSECURE` | `1` accepts invalid certificates, `0` refuses them |

Command line options win over both.
