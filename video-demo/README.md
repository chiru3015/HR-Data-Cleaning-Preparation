# PolicyPro — demonstration video pipeline

This folder contains the Playwright recording scripts and FFmpeg editing instructions for the PolicyPro walkthrough. **The web application source is not modified by anything in this folder.**

## Status

The pipeline is prepared but **not yet run**, because the supplied Vercel URL is behind SSO deployment protection:

```
HTTP 302 → https://vercel.com/sso-api?... → vercel.com/login
```

`verify.mjs` deliberately refuses to record when it sees a Vercel login page. No authentication was bypassed and no private credentials were used. Recording will start once a public URL is supplied.

**Pipeline validation:** the scripts were dry-run against a local build of the same app — all 25 recording steps passed, FFmpeg produced a 206.8s (3m27s) 1920×1080 H.264 MP4, and full decode verification passed. Those dry-run artifacts were deleted. No final video exists yet; `PolicyPro_Demo.mp4` will be created only from the public URL.

## Prerequisites

- Node.js 18+ (tested on v25)
- FFmpeg and ffprobe on `PATH` (verified: `ffmpeg -version`)
- A Playwright-compatible browser installation. This machine has the patchright fork at the path in `config.json` and Chromium at `C:/Users/uppal/AppData/Local/ms-playwright/chromium-1248/chrome-win64/chrome.exe`. If you have standard `playwright` installed, the scripts will prefer it automatically.

## Set the public URL

PowerShell:

```powershell
$env:POLICYPRO_URL = "https://YOUR-PUBLIC-DEPLOYMENT/"
```

Or edit `config.json` and set `"baseUrl"` to the public URL. The environment variable takes precedence.

## Run everything

```powershell
cd "C:\Users\uppal\OneDrive\Documents\Default Project\video-demo"
node run-all.mjs
```

The pipeline runs, in order:

1. `verify.mjs` — confirms the site loads publicly, without a login wall.
2. `make-cards.mjs` — renders the 1920×1080 opening and closing cards as PNGs.
3. `record.mjs` — opens a **fresh browser context** with Playwright video recording at 1920×1080 and performs the real interactions.
4. `assemble.mjs` — uses FFmpeg to join the cards and recording into a 1080p H.264 MP4.
5. `verify-video.mjs` — probes the MP4, fully decodes it and extracts a frame.

## Individual commands

```powershell
node verify.mjs
node make-cards.mjs
node record.mjs
node assemble.mjs
node verify-video.mjs
```

## What gets recorded

All actions are real interactions with the live app; nothing is faked or pre-rendered.

| Section | Interaction |
| --- | --- |
| Sign in | Clicks the public **Use demo account** button (no credentials typed) |
| Dashboard | Reads the four derived metric cards |
| Policy listing | Searches "Sharma", filters by status, sorts by premium, clears filters |
| Policy creation | Fills all form sections and creates a real policy (Jordan Ellis, Auto) |
| Policy details | Shows the generated policy number, cover, add-ons and activity |
| Endorsements | Adds an approved add-on endorsement with a premium impact |
| Renewals | Shows the worklist, simulates a reminder, then renews the created policy |
| Cancellations | Cancels the created policy with a reason and note |
| Premium tracking | Records a simulated payment from the premiums page |
| Reports | Switches all three report tabs and downloads a real CSV file |
| Dark mode | Toggles the theme and confirms it is saved in Appearance |
| Mobile | Switches to 390px, opens the drawer, shows card-style tables and stacked form controls |

Expected length: roughly 3–5 minutes including the 3.5s title and 4.5s closing cards.

## Output files

| Path | Description |
| --- | --- |
| `PolicyPro_Demo.mp4` | Final 1920×1080 H.264 MP4 |
| `raw/recording.webm` | Raw Playwright recording |
| `raw/recording-log.json` | Per-step pass/fail log and captured values |
| `raw/stills/*.png` | Screenshot after each step |
| `raw/final-check-frame.png` | Frame extracted during final verification |
| `cards/title.png`, `cards/closing.png` | Opening and closing cards |

## Opening and closing text

- Opening: **PolicyPro – Insurance Policy Management System**
- Closing: **Developed by Sai Chiranjeevi**, **Task ID: WD-INS-003**, **Student Code: DAS-INS-003**

## Failure policy

If `verify.mjs` detects authentication, recording is aborted with a clear error. If any recorded step fails, `record.mjs` logs the failed step, saves the partial recording and exits non-zero; the pipeline stops before export. A video is only reported as complete after `verify-video.mjs` confirms a valid, fully decodable 1080p MP4 of plausible duration.

## Notes

- A small on-screen caption and a "Live Demonstration" badge are injected into the browser DOM for video clarity. They are presentation overlays only and do not change application behaviour or source code. Set `"captions": false` in `config.json` to disable them.
- Payments, reminders and authentication are simulated by the application itself; the video does not claim otherwise.
- No private credentials are used or stored in these scripts.
