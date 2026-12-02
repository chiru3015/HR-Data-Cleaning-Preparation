# PolicyPro — narration and music production

## Deliverables

| File | Description |
| --- | --- |
| `PolicyPro_Demo_With_Audio.mp4` | Final video with narration and background music |
| `PolicyPro_Narration.mp3` | 13-section narration track aligned to the video scenes |
| `PolicyPro_Background_Music.mp3` | Adapted, faded, −21 dB music bed |
| `PolicyPro_Demo.mp4` | Original silent video — **unchanged** |
| `audio/sections/*.mp3` | Individual TTS sections |
| `audio/sections.json` | Section text, start times, measured durations |
| `audio/audio_report.json` | Final verification results |
| `audio/MUSIC_LICENSE.md` | Music source and licence information |
| `audio/source/*.mp3` | Unmodified licensed source track |
| `build_audio.py` | Reproducible generation and mux script |

## Voice

Microsoft Edge Neural TTS via `edge-tts` 7.3.1, voice **`en-IN-NeerjaNeural`** (female, Indian English, Friendly/Positive). Rate `+0%`, volume `+0%`, moderate pace, no exaggerated prosody. Each of the 13 sections was synthesised separately so timing could be measured and aligned to the actual recorded scenes before being placed on one track.

## Narration timeline

Section start times were derived from the video's real scene timings, not estimated. Gaps were left between sections so speech never covers an important transition.

| # | Section | Start |
| --- | --- | --- |
| 1 | Introduction | 2.2 s |
| 2 | Dashboard | 10.5 s |
| 3 | Policy management / search / filters | 22.0 s |
| 4 | Policy creation and validation | 43.0 s |
| 5 | Policy details | 62.5 s |
| 6 | Endorsements | 73.0 s |
| 7 | Renewals and simulated reminders | 83.0 s |
| 8 | Cancellations | 107.0 s |
| 9 | Premium tracking and payments | 115.0 s |
| 10 | Reports and CSV export | 132.0 s |
| 11 | Dark mode | 153.0 s |
| 12 | Responsive mobile interface | 164.0 s |
| 13 | Conclusion | 190.0 s |

The script explicitly describes payments, reminders and authentication as demonstrations; it makes no claim that real insurance transactions occur.

## Music

Royalty-free instrumental: **Corporate Ambient Piano by Rockot**, sourced from Pixabay under the Pixabay Content License. Full source URL, licence summary and retained source file are in `audio/MUSIC_LICENSE.md`.

Processing: trimmed to 202.8 s, 2.5 s fade-in, 4 s fade-out, gain 0.09 (approximately −21 dB relative to narration). During the final mix a `sidechaincompress` filter ducks the music further under speech.

## Commands

```powershell
cd "C:\Users\uppal\OneDrive\Documents\Default Project\video-demo"

python build_audio.py sections    # generate + time-check TTS sections
python build_audio.py narration   # build aligned PolicyPro_Narration.mp3
python build_audio.py music       # build PolicyPro_Background_Music.mp3
python build_audio.py mux         # mux into PolicyPro_Demo_With_Audio.mp4
python build_audio.py verify      # probe, full decode, levels, card frames
python build_audio.py all         # all stages
```

## Verification results

See `audio/audio_report.json`. Summary from the final run:

- Duration **202.8 s**, matching the original video exactly.
- Video stream copied unchanged: **H.264, 1920×1080, 30 fps**.
- Audio: **AAC, 48 kHz, stereo**, peak **−7.6 dB** (no clipping).
- Mean level during narration **−24.1 dB**; music-only reference **−46.3 dB** — about **22 dB** of separation.
- Narration silence detection confirms clear gaps between sections and no overlapping speech.
- Full FFmpeg decode of the final MP4 completed without errors.
- Opening and closing card frames extracted and visually checked (`audio/check-opening.png`, `audio/check-closing.png`).

## Note on listening

Audio integrity, levels, timing and absence of clipping were verified programmatically. Subjective listening was not possible in this environment; the narration script and section start times are recorded above for review.
