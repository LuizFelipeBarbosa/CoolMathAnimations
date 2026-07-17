"""Internal driver for tools/voiceover.py — runs inside the f5-tts uv tool env.

Loads the F5-TTS model ONCE, then synthesizes every job in the JSON spec:

    {"ref_audio": ..., "ref_text": ..., "seed": 42, "speed": 1.0,
     "nfe_step": 64, "jobs": [{"text": ..., "out": ...}, ...]}

Invoked as:  <f5-tts-env-python> tools/_f5_synth.py <spec.json>
"""

import json
import sys

from f5_tts.api import F5TTS


def main() -> None:
    with open(sys.argv[1]) as f:
        spec = json.load(f)

    tts = F5TTS(model="F5TTS_v1_Base")
    for job in spec["jobs"]:
        tts.infer(
            spec["ref_audio"],
            spec["ref_text"],
            job["text"],
            file_wave=job["out"],
            seed=spec["seed"],
            speed=spec["speed"],
            nfe_step=spec["nfe_step"],
            show_info=lambda *a, **k: None,
        )
        print(f"synthesized: {job['out']}", flush=True)


if __name__ == "__main__":
    main()
