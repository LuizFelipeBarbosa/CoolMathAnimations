"""Pull still frames out of a rendered video so layout can be eyeballed.

This is the QA step: a scene that renders without error can still have text
clipped off-frame or mobjects overlapping. Render a draft, extract frames,
LOOK at them.

    uv run python tools/frames.py three_distributions            # 7 evenly spaced
    uv run python tools/frames.py three_distributions 10.5 19 32 # specific seconds
    uv run python tools/frames.py half_series --beats --guides   # beat QA pass

--beats pulls every beat boundary ±0.4s from the beats.json the render wrote
(the scene's self.beat() calls; refuses stale/partial sidecars). --guides
draws the portrait shorts safe zone on each still in red.

Frames land in media/frames/<scene>/ and are printed as paths to open/read.
"""

import argparse
import json
import pathlib
import re

import av
from PIL import ImageDraw


def _beats_tolerance(sidecar: dict) -> float:
    try:
        fps = float(sidecar["fps"])
        plays = float(sidecar["plays"])
    except (KeyError, TypeError, ValueError):
        pass
    else:
        if fps > 0:
            return max(0.2, 0.5 * plays / fps)

    match = re.fullmatch(r"\d+p(\d+)", str(sidecar.get("quality", "")))
    if match:
        fps = float(match.group(1))
        if fps > 0:
            return max(0.2, 12.0 / fps)
    return 0.2


def find_video(name):
    """Accept a scene-file stem, a scene name, or a direct path to an mp4.

    Prefers the MOST RECENTLY RENDERED match across all quality dirs — a
    scene converted to portrait has both a stale landscape 480p15 draft and
    a fresh portrait 854p15 one, and we must grab the fresh one.
    """
    p = pathlib.Path(name)
    if p.suffix == ".mp4" and p.exists():
        return p
    hits = sorted(pathlib.Path("media/videos").glob("*/*/*.mp4"),
                  key=lambda h: h.stat().st_mtime, reverse=True)
    for h in hits:
        if name.lower() in (h.stem.lower(), h.parts[2].lower()):
            return h
    raise SystemExit(f"no rendered video matching {name!r}; render a draft first")


def draw_shorts_guides(image):
    """Draw the portrait shorts safe zone on a still frame."""
    width, height = image.size

    # Frame scene-coordinate mapping (mirrors SHORT_SAFE_* in lib/base.py):
    # x ∈ [-4.0, +4.0], y ∈ [-7.11, +7.11].
    safe_left, safe_right = -3.6, 3.2
    safe_bottom, safe_top = -5.2, 6.3
    left = (safe_left + 4.0) / 8.0 * width
    right = (safe_right + 4.0) / 8.0 * width
    top = (7.11 - safe_top) / 14.22 * height
    bottom = (7.11 - safe_bottom) / 14.22 * height

    ImageDraw.Draw(image).rectangle(
        [(left, top), (right, bottom)], outline=(255, 0, 0), width=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("times", nargs="*", type=float)
    parser.add_argument("--beats", action="store_true")
    parser.add_argument("--guides", action="store_true")
    args = parser.parse_args()

    video = find_video(args.name)
    times = args.times

    container = av.open(str(video))
    stream = container.streams.video[0]
    frame_dur = 1 / float(stream.average_rate) if stream.average_rate else 1 / 30
    duration = float(container.duration / av.time_base)
    beat_labels = {}
    if args.beats:
        sidecar_path = video.parent / "beats.json"
        if not sidecar_path.exists():
            raise SystemExit(
                f"no beats.json next to {video} — add self.beat(...) calls "
                "and re-render")
        sidecar = json.loads(sidecar_path.read_text())
        if sidecar["partial"]:
            raise SystemExit(
                f"refusing partial-render beats sidecar next to {video}; "
                "re-render the full scene")
        if abs(sidecar["end"] - duration) > _beats_tolerance(sidecar):
            raise SystemExit(
                f"stale sidecar — re-render {video} "
                f"(beats end {sidecar['end']:.3f}s, video {duration:.3f}s)")

        upper = max(0.0, duration - 0.05)

        def clamp(t):
            return max(0.0, min(t, upper))

        derived_times = []
        for beat in sidecar["beats"]:
            for offset in (-0.4, 0.0, 0.4):
                t = round(clamp(beat["t"] + offset), 2)
                derived_times.append(t)
                beat_labels.setdefault(t, []).append(beat["label"])
        derived_times.append(round(clamp(sidecar["end"] - 0.05), 2))
        times = sorted({round(t, 2) for t in times + derived_times})
    elif not times:
        times = [duration * f for f in
                 (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95)]

    outdir = pathlib.Path("media/frames") / video.stem
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"{video}  ({duration:.1f}s)")
    draw_guides = args.guides and stream.width <= stream.height
    if args.guides and not draw_guides:
        print("  guides skipped: shorts safe zone is portrait-only")
    for t in times:
        t = max(0.0, min(t, duration - 0.05))
        container.seek(int(t / stream.time_base), stream=stream)
        for frame in container.decode(stream):
            if float(frame.pts * stream.time_base) >= t - frame_dur:
                path = outdir / f"{t:06.2f}s.png"
                image = frame.to_image()
                if draw_guides:
                    draw_shorts_guides(image)
                image.save(path)
                labels = beat_labels.get(round(t, 2), [])
                prefix = f"[{', '.join(dict.fromkeys(labels))}] " if labels else ""
                print(f"  {prefix}{path}")
                break


if __name__ == "__main__":
    main()
