"""
PolicyPro narration + music + final mux.

Stages:
  1. Generate per-section narration with Microsoft Edge Neural TTS (en-IN-NeerjaNeural).
  2. Measure each section, align to the recorded video scenes, build PolicyPro_Narration.mp3.
  3. Prepare the licensed Pixabay bed as PolicyPro_Background_Music.mp3 (fades, ~-21 dB).
  4. Mux with FFmpeg into PolicyPro_Demo_With_Audio.mp4, preserving 1080p30 video.
  5. Verify with ffprobe, full decode and level checks.

Usage: python build_audio.py [sections|narration|music|mux|verify|all]
"""

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent
AUDIO = ROOT / "audio"
SECTIONS_DIR = AUDIO / "sections"
SOURCE = AUDIO / "source" / "rockot-corporate-ambient-piano-184583.mp3"
VIDEO = ROOT / "PolicyPro_Demo.mp4"
NARRATION = ROOT / "PolicyPro_Narration.mp3"
MUSIC = ROOT / "PolicyPro_Background_Music.mp3"
FINAL = ROOT / "PolicyPro_Demo_With_Audio.mp4"
MANIFEST = AUDIO / "sections.json"
REPORT = AUDIO / "audio_report.json"
VIDEO_DURATION = 202.8
VOICE = "en-IN-NeerjaNeural"

# (id, start seconds, text) — aligned to the actual scene timeline of the video.
SECTIONS = [
    ("01-introduction", 2.2,
     "Welcome to PolicyPro, a demonstration system for managing insurance policies across their full lifecycle."),
    ("02-dashboard", 10.5,
     "The dashboard shows the portfolio. Every figure comes from stored records: policies in force, expiring soon, and premiums collected."),
    ("03-policy-management", 22.0,
     "The policy register lists every record in one place. Search by policy number or holder name, filter by type or status, and sort the results to find what you need. Clear the filters at any time."),
    ("04-policy-creation", 43.0,
     "Creating a policy is a guided process. Enter the insurance type, holder details, cover amount, premium and policy dates. The form validates each entry before the record is saved, and a policy number is assigned automatically."),
    ("05-policy-details", 62.5,
     "The detail page brings everything together: policy information, the policyholder, cover, add-ons, premium history and activity."),
    ("06-endorsements", 73.0,
     "Endorsements record changes after issue. An approved add-on updates both the cover list and the policy premium."),
    ("07-renewals-reminders", 83.0,
     "The renewals worklist highlights policies approaching expiry. A reminder can be simulated and recorded in the activity history; no email is actually sent. Renewing extends the policy dates and updates the premium. Completed renewals stay in the report."),
    ("08-cancellations", 107.0,
     "Cancellation captures a reason, an effective date and notes, then updates the policy status."),
    ("09-premiums", 115.0,
     "Premium tracking shows billing status for every policy. Payments are simulated, but they update the ledger and the dashboard total. Each entry records the date, method and amount."),
    ("10-reports", 132.0,
     "Three reports are available: the policy register, a renewal report and a premium report. Each is generated from current records. Any report can be exported as CSV or printed, ready for a spreadsheet or PDF."),
    ("11-dark-mode", 153.0,
     "A dark theme is available in Appearance, and the preference is saved for your next visit."),
    ("12-mobile", 164.0,
     "PolicyPro is built for smaller screens too. The compact header and stacked cards keep the dashboard readable, while the drawer opens the full menu. Tables become labelled cards, forms use full-width controls, and dialogs work well on touch devices."),
    ("13-conclusion", 190.0,
     "That completes the walkthrough. PolicyPro covers the full policy lifecycle in one consistent interface, with all data stored locally in the browser."),
]


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{result.stderr[-1500:]}")
    return result.stdout.strip()


def duration(file):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(file)])
    return float(out)


async def _synthesize(text, out):
    communicate = edge_tts.Communicate(text, VOICE, rate="+0%", volume="+0%")
    await communicate.save(str(out))


def stage_sections():
    SECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    items = []
    for index, (name, start, text) in enumerate(SECTIONS):
        out = SECTIONS_DIR / f"{name}.mp3"
        if not out.exists():
            print(f"[{index + 1}/{len(SECTIONS)}] Synthesizing {name} …", flush=True)
            asyncio.run(_synthesize(text, out))
        seconds = duration(out)
        items.append({"id": name, "start": start, "text": text, "file": str(out), "duration": round(seconds, 3)})
        print(f"  {name:24s} start={start:6.1f}s  duration={seconds:6.2f}s  end={start + seconds:6.2f}s")

    problems = []
    for i, item in enumerate(items):
        end = item["start"] + item["duration"]
        if end > VIDEO_DURATION:
            problems.append(f"{item['id']} ends at {end:.2f}s, after video end {VIDEO_DURATION}s")
        if i + 1 < len(items) and end > items[i + 1]["start"]:
            problems.append(f"{item['id']} overlaps next section at {items[i + 1]['start']}s")
    MANIFEST.write_text(json.dumps(items, indent=2), encoding="utf-8")
    if problems:
        print("\nTIMING PROBLEMS:")
        for problem in problems:
            print(" -", problem)
        raise SystemExit(1)
    print(f"\nAll {len(items)} sections fit the {VIDEO_DURATION}s video. Manifest: {MANIFEST}")


def stage_narration():
    items = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cmd = ["ffmpeg", "-y", "-v", "error"]
    labels = []
    for i, item in enumerate(items):
        cmd += ["-i", item["file"]]
    parts = []
    for i, item in enumerate(items):
        delay = int(round(item["start"] * 1000))
        parts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"adelay={delay}|{delay}[n{i}]")
        labels.append(f"[n{i}]")
    # amix with normalize=0 preserves the original speech level.
    filt = ";".join(parts) + ";" + "".join(labels) + f"amix=inputs={len(items)}:normalize=0[out]"
    cmd += ["-filter_complex", filt, "-map", "[out]",
            "-t", str(VIDEO_DURATION), "-ar", "48000", "-ac", "2",
            "-c:a", "libmp3lame", "-b:a", "192k", str(NARRATION)]
    run(cmd)
    print(f"Narration track: {NARRATION} ({duration(NARRATION):.2f}s)")


def stage_music():
    if not SOURCE.exists():
        raise SystemExit(f"Missing licensed source track: {SOURCE}")
    # ~-21 dB bed (gain 0.09) with gentle fades, trimmed exactly to the film.
    fade_out_start = max(0.0, VIDEO_DURATION - 4.0)
    filt = (f"atrim=0:{VIDEO_DURATION},asetpts=PTS-STARTPTS,"
            "aformat=sample_rates=48000:channel_layouts=stereo,"
            f"afade=t=in:st=0:d=2.5,afade=t=out:st={fade_out_start}:d=4,"
            "volume=0.09[out]")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(SOURCE),
         "-filter_complex", filt, "-map", "[out]",
         "-c:a", "libmp3lame", "-b:a", "192k", str(MUSIC)])
    print(f"Music bed: {MUSIC} ({duration(MUSIC):.2f}s)")


def stage_mux():
    for required in (VIDEO, NARRATION, MUSIC):
        if not Path(required).exists():
            raise SystemExit(f"Missing input: {required}")
    filt = (
        "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[narr][narrsc];"
        "[2:a]aformat=sample_rates=48000:channel_layouts=stereo[music];"
        "[music][narrsc]sidechaincompress=threshold=0.05:ratio=4:attack=30:release=400:makeup=1[ducked];"
        "[narr][ducked]amix=inputs=2:duration=first:normalize=0[outa]"
    )
    run(["ffmpeg", "-y", "-v", "error",
         "-i", str(VIDEO), "-i", str(NARRATION), "-i", str(MUSIC),
         "-filter_complex", filt,
         "-map", "0:v:0", "-map", "[outa]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         "-t", str(VIDEO_DURATION), "-movflags", "+faststart", str(FINAL)])
    print(f"Final video: {FINAL} ({duration(FINAL):.2f}s)")


def stage_verify():
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                            "-of", "json", str(FINAL)]))
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    result = {
        "duration": float(probe["format"]["duration"]),
        "file_size_mb": round(int(probe["format"]["size"]) / 1048576, 2),
        "video_codec": video["codec_name"],
        "resolution": f"{video['width']}x{video['height']}",
        "fps": video["r_frame_rate"],
        "audio_codec": audio["codec_name"],
        "audio_sample_rate": audio.get("sample_rate"),
        "audio_channels": audio.get("channels")
    }
    run(["ffmpeg", "-v", "error", "-i", str(FINAL), "-f", "null", "-"])

    # Relative level check: narration window vs a music-only gap.
    def mean_volume(start, length):
        import re
        proc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-ss", str(start),
             "-t", str(length), "-i", str(FINAL), "-vn", "-af", "volumedetect",
             "-f", "null", "-"],
            capture_output=True, text=True
        )
        match = re.search(r"mean_volume:\s*([-\d.]+) dB", proc.stderr)
        return float(match.group(1)) if match else None

    result["mean_volume_narration_db"] = mean_volume(10.5, 8.0)
    result["mean_volume_music_only_db"] = mean_volume(114.0, 0.8)
    for t, name in [(1.5, "opening"), (201.0, "closing")]:
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(FINAL),
             "-frames:v", "1", str(AUDIO / f"check-{name}.png")])

    REPORT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("sections", "all"):
        stage_sections()
    if stage in ("narration", "all"):
        stage_narration()
    if stage in ("music", "all"):
        stage_music()
    if stage in ("mux", "all"):
        stage_mux()
    if stage in ("verify", "all"):
        stage_verify()
