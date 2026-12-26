import math
import shutil
import struct
import wave

import pytest

from voice2avatar import cli, recording, voices

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


def tone(path, seconds, silence=2.0, rate=16_000):
    """Half-second beeps with pauses, silence around them."""
    n, pad = int(seconds * rate), int(silence * rate)
    body = [int(9000 * math.sin(i * 0.17)) if (i // (rate // 2)) % 3 else 0 for i in range(rate // 2, n + rate // 2)]
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", ""))
        w.writeframes(struct.pack(f"<{n + 2 * pad}h", *([0] * pad + body + [0] * pad)))
    return path


def test_trims_silence_and_converts(tmp_path):
    advice = recording.prepare(tone(tmp_path / "a.wav", 18), tmp_path / "b.wav")
    assert 16 < recording.length(tmp_path / "b.wav") < 19
    assert advice == []


def test_long_is_cut_and_short_is_refused(tmp_path):
    recording.prepare(tone(tmp_path / "a.wav", 40), tmp_path / "b.wav")
    assert recording.length(tmp_path / "b.wav") <= recording.MAX_SECONDS + 0.1
    with pytest.raises(recording.RecordingError, match="at least"):
        recording.prepare(tone(tmp_path / "a.wav", 2), tmp_path / "b.wav")


def test_not_a_recording(tmp_path):
    (tmp_path / "a.mp3").write_text("hello")
    with pytest.raises(recording.RecordingError, match="cannot read"):
        recording.prepare(tmp_path / "a.mp3", tmp_path / "b.wav")


def test_clone_and_forget(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("VOICE2AVATAR_HOME", str(tmp_path / "home"))
    source = str(tone(tmp_path / "a.wav", 8))
    monkeypatch.setattr("sys.stdin.isatty", lambda: False, raising=False)
    assert cli.main(["clone", "ben", source, "--transcript", "Merhaba"]) == 1
    assert voices.VoiceStore().names() == []
    assert cli.main(["clone", "ben", source, "--transcript", "Merhaba", "--i-consent"]) == 0
    assert "short" in capsys.readouterr().out
    assert voices.VoiceStore().reference("ben").transcript == "Merhaba"
    assert cli.main(["forget", "ben"]) == 0
    assert cli.main(["forget", "ben"]) == 1
