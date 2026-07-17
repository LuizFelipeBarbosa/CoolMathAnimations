#!/usr/bin/env python3
"""Validate and register a finished short.

    tools/register.py <scene-file-stem> [--desc TEXT] [--allow-no-vo]
    tools/register.py <scene-file-stem> --precheck

--precheck reports whether a scene stem is already used, without writing
anything. Full registration finds the newest voiceover render, validates its
portrait resolution, audio, and duration with ffprobe, then copies it to
media/final/ and prints the README table row to paste.
"""

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINAL_QUALITIES = ("1920p60", "1080p60")


def die(msg: str, code: int = 1) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def precheck(stem: str) -> None:
    scene = f"scenes/{stem}/{stem}.py"
    if (ROOT / scene).exists():
        die(f"stem '{stem}' collides: {scene} already exists")
    if f"`{scene}`" in (ROOT / "README.md").read_text():
        die(f"stem '{stem}' collides: `{scene}` appears in README.md")
    print(f"stem '{stem}' is free")


def newest(paths: list[Path]) -> Path:
    return max(paths, key=lambda path: path.stat().st_mtime)


def find_source(stem: str, allow_no_vo: bool) -> tuple[Path, bool]:
    base = ROOT / "media" / "videos" / stem
    voiceovers = [path for path in base.glob("*/*_vo.mp4") if path.is_file()]
    if voiceovers:
        return newest(voiceovers), True

    if not allow_no_vo:
        die(f"no *_vo.mp4 found under {base} — render first, then run "
            f"tools/voiceover.py {stem}")

    renders = []
    for quality in FINAL_QUALITIES:
        renders.extend(path for path in (base / quality).glob("*.mp4")
                       if path.is_file() and not path.stem.endswith("_vo"))
    if not renders:
        die(f"no final render found under {base} — render first with "
            f"tools/render.sh {stem} final")
    return newest(renders), False


def probe(path: Path) -> tuple[int, int, int, float]:
    cmd = ["ffprobe", "-v", "error",
           "-show_entries", "stream=codec_type,width,height",
           "-show_entries", "format=duration", "-of", "json", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        die(f"ffprobe failed for {path}:\n{proc.stderr.strip()}")
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        die(f"invalid ffprobe JSON for {path}: {exc}")

    streams = data.get("streams", [])
    videos = [stream for stream in streams
              if stream.get("codec_type") == "video"]
    audio_count = sum(stream.get("codec_type") == "audio"
                      for stream in streams)
    if len(videos) != 1:
        die(f"expected exactly one video stream, found {len(videos)}")
    width = videos[0].get("width")
    height = videos[0].get("height")
    if (width, height) != (1080, 1920):
        die(f"expected 1080x1920 portrait video, found {width}x{height}")
    try:
        duration = float(data["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        die("ffprobe did not report a valid format duration")
    if not math.isfinite(duration) or duration < 0:
        die(f"ffprobe reported an invalid duration: {duration}")
    return width, height, audio_count, duration


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stem", help="scene file stem, e.g. golden_spiral")
    ap.add_argument("--precheck", action="store_true",
                    help="check whether the stem is already used, then exit")
    ap.add_argument("--desc", metavar="TEXT",
                    help="README description text")
    ap.add_argument("--allow-no-vo", action="store_true",
                    help="allow a silent final-quality render when no "
                         "voiceover exists")
    args = ap.parse_args()

    if args.precheck:
        precheck(args.stem)
        return

    source, has_voiceover = find_source(args.stem, args.allow_no_vo)
    width, height, audio_count, duration = probe(source)
    if has_voiceover and audio_count != 1:
        die(f"expected exactly one audio stream in voiceover render, found "
            f"{audio_count}")
    if not has_voiceover and audio_count != 0:
        print(f"WARNING: fallback render has {audio_count} audio stream(s); "
              "continuing without voiceover")
    if duration > 60.0:
        die(f"duration {duration:.2f}s exceeds the 60.0s platform limit", 3)
    if duration < 45.0:
        print(f"WARNING: duration {duration:.2f}s is outside the 45–60s "
              "target range")

    destination_dir = ROOT / "media" / "final"
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / source.name
    shutil.copy2(source, destination)

    scene_class = source.stem.removesuffix("_vo")
    desc = (args.desc.rstrip().rstrip(".")
            if args.desc is not None else "<description>")
    row = (f"| `{scene_class}` | `scenes/{args.stem}/{args.stem}.py` | {desc} "
           f"(~{round(duration)}s, short). |")
    print(f"copied: {destination}")
    print(f"validation: {width}x{height}, {audio_count} audio stream(s), "
          f"{duration:.2f}s")
    print(f"README_ROW: {row}")


if __name__ == "__main__":
    main()
