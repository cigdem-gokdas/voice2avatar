"""Turn whatever a phone recorded into a clean reference: mono WAV, no silence at the ends, even loudness."""

from __future__ import annotations

import array
import subprocess
import wave
from pathlib import Path

RATE = 24_000
MOST_READ = 120              # seconds of the recording that are looked at: turning it round needs all of it in memory
MIN_SECONDS, GOOD_SECONDS, MAX_SECONDS = 5, 15, 30
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.1"


class RecordingError(ValueError):
    pass


def prepare(source: Path, target: Path) -> list[str]:
    """Write the cleaned recording to `target` and return advice for a better one."""
    if not source.is_file():
        raise RecordingError(f"recording not found: {source}")
    chain = (f"{TRIM},atrim=0:{MAX_SECONDS + 10},areverse,{TRIM},areverse,"
             f"loudnorm=I=-20:TP=-2:LRA=11,atrim=0:{MAX_SECONDS}")
    # only local files: a playlist disguised as a recording must not make ffmpeg fetch anything
    cmd = ["ffmpeg", "-y", "-v", "error", "-protocol_whitelist", "file", "-t", str(MOST_READ),
           "-i", str(source.resolve()), "-vn", "-af", chain, "-ac", "1", "-ar", str(RATE),
           "-c:a", "pcm_s16le", "-f", "wav", str(target)]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        raise RecordingError("ffmpeg is needed to read recordings: install it first") from None
    if done.returncode:
        raise RecordingError(f"cannot read {source.name}: {(done.stderr.strip().splitlines() or ['unknown'])[-1]}")
    seconds = length(target)
    if seconds < MIN_SECONDS:
        raise RecordingError(f"only {seconds:.1f} s of speech: record at least {MIN_SECONDS} s, "
                             f"{GOOD_SECONDS}-{MAX_SECONDS} s is best")
    advice = []
    if seconds < GOOD_SECONDS:
        advice.append(f"{seconds:.0f} s is short; {GOOD_SECONDS}-{MAX_SECONDS} s sounds closer to you")
    if noise_gap_db(target) < 25:
        advice.append("there is noise or echo behind the voice; a quiet room with soft furniture helps")
    return advice


def length(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def noise_gap_db(wav: Path) -> float:
    """How far the quiet moments (pauses) are below the loud ones, in dB."""
    import math

    with wave.open(str(wav)) as w:
        samples = array.array("h", w.readframes(w.getnframes()))
        step = w.getframerate() // 20
    levels = sorted(math.sqrt(sum(s * s for s in samples[i:i + step]) / step) + 1
                    for i in range(0, len(samples) - step + 1, step))
    if not levels:
        return 0.0
    return 20 * math.log10(levels[int(len(levels) * 0.9)] / levels[int(len(levels) * 0.05)])
