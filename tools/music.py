#!/usr/bin/env python3
"""Generate a unique music bed for a scene with Google Lyria 3.

    tools/music.py <scene-file-stem> --flavor "TEXT" [--takes N] [--force]

Every video gets its own track, but they all share the channel sound
(BASE_STYLE below: chip-funk — square-wave synth over funk bass and punchy
drums). --flavor adds this video's twist on top, tied to its topic, e.g.:

    tools/music.py golden_spiral --flavor "unhurried, hypnotic, gently
        spiraling arpeggios that keep climbing"

Writes media/music/<stem>.mp3 (extra takes: <stem>-take2.mp3, ...). Clips
are a fixed 30 s — tools/voiceover.py --music loops them over longer videos.
Requires GEMINI_API_KEY. Existing tracks are kept unless --force.
"""

import argparse
import base64
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = "lyria-3-clip-preview"

# The channel sound. Every bed starts from this; --flavor seasons it.
BASE_STYLE = (
    "Playful instrumental chip-funk at 112 BPM: bouncy 8-bit square-wave "
    "synth lead, tight funky electric bass groove, punchy dry drums. "
    "Instrumental only, no vocals. Steady energy throughout with no big "
    "build-up or drop, made to loop cleanly under a spoken voiceover. "
    "Clean, minimal, geometric feel; melodic hook stays sparse and leaves "
    "room in the midrange for speech."
)


def die(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def load_env() -> None:
    """Load KEY=value lines from the project .env (env vars win)."""
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stem", help="scene file stem, e.g. golden_spiral")
    ap.add_argument("--flavor", required=True,
                    help="this video's twist on the channel sound "
                         "(mood, texture, melodic idea — tie it to the topic)")
    ap.add_argument("--takes", type=int, default=1,
                    help="number of alternative takes to generate (default 1)")
    ap.add_argument("--force", action="store_true",
                    help="overwrite existing takes instead of skipping them")
    args = ap.parse_args()

    if not (ROOT / "scenes" / args.stem / f"{args.stem}.py").exists():
        die(f"no scene scenes/{args.stem}/{args.stem}.py — check the stem")
    load_env()
    if not os.environ.get("GEMINI_API_KEY"):
        die("GEMINI_API_KEY is not set — put it in .env at the project "
            "root, or get a key at https://aistudio.google.com/apikey")

    from google import genai  # deferred: import is slow

    client = genai.Client()
    prompt = f"{BASE_STYLE} This piece's character: {args.flavor.strip()}"
    out_dir = ROOT / "media" / "music"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"prompt:\n  {prompt}\n")
    for take in range(1, args.takes + 1):
        suffix = "" if take == 1 else f"-take{take}"
        out = out_dir / f"{args.stem}{suffix}.mp3"
        if out.exists() and not args.force:
            print(f"exists, skipping (use --force to regenerate): {out}")
            continue
        print(f"generating take {take}/{args.takes} with {MODEL} ...")
        interaction = client.interactions.create(model=MODEL, input=prompt)
        audio = interaction.output_audio
        if not audio or not audio.data:
            die(f"no audio in response (take {take}) — try again or "
                "reword --flavor")
        out.write_bytes(base64.b64decode(audio.data))
        print(f"  -> {out}")

    print("\naudition:  afplay " + str(out_dir / f"{args.stem}.mp3"))
    print(f"mux:       tools/voiceover.py {args.stem} --music")


if __name__ == "__main__":
    main()
