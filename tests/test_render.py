import numpy as np
import soundfile as sf

from dalang.render import render
from dalang.script import Spoken
from tests_support import Fake


def line(text, voice="default", pause=500, index=0):
    return Spoken(text, voice, 1.05, pause, {}, index)


def test_joins_with_pause_level_voice_and_normalized_text(tmp_path):
    engine = Fake()
    result = render(engine, [line("Ada 3."), line("Halo", "M2", index=1)], "F1", tmp_path)
    audio, sr = sf.read(result["audio"])
    assert [c[:2] for c in engine.calls] == [("Ada tiga.", "F1"), ("Halo", "M2")]
    assert result["duration_ms"] == round(len(audio) / sr * 1000)
    assert 2600 <= result["duration_ms"] <= 2800          # 2 x ~1,1 dtk + jeda 0,5
    first, last = audio[:1000], audio[-1000:]
    assert abs(first.std() - last.std()) < 0.01           # kenyaringan rata


def test_one_failed_line_keeps_the_rest(tmp_path):
    result = render(Fake(), [line("rusak"), line("Halo", index=1)], "F1", tmp_path)
    assert [x["status"] for x in result["lines"]] == ["gagal", "ok"]


class FakeJudge:
    """Versi ke-n lolos; dicatat berapa kali dipanggil."""

    def __init__(self, pass_on):
        self.pass_on, self.calls = pass_on, 0

    def check_all(self, items):
        return [self.check(*item) for item in items]

    def check(self, x, sr, texts):
        self.calls += 1
        if self.calls >= self.pass_on:
            return [], 0.0
        return ["terdengar 'x'"], 0.5


def test_retries_only_until_a_version_passes(tmp_path):
    engine = Fake()
    result = render(engine, [line("Halo")], "F1", tmp_path, FakeJudge(pass_on=2))
    assert len(engine.calls) == 2 and result["lines"][0]["status"] == "ok"
    assert engine.calls[1][2] < engine.calls[0][2]          # ulangan lebih lambat


def test_all_versions_failing_is_reported_not_hidden(tmp_path):
    engine = Fake()
    result = render(engine, [line("Halo")], "F1", tmp_path, FakeJudge(pass_on=99), versions=3)
    assert len(engine.calls) == 3
    assert result["lines"][0]["status"] == "periksa" and "terdengar" in result["lines"][0]["problem"]


def test_emotion_keeps_its_loudness_and_never_clips(tmp_path):
    engine = Fake()
    engine.sample_rate = 16000
    t = np.arange(16000) / 16000
    engine.synthesize = lambda text, voice, speed, emotion: (0.1 * np.sin(2 * np.pi * 150 * t)).astype(np.float32)
    loud, soft = line("Halo"), line("Halo", index=1)
    loud.emotion, soft.emotion = "panik", "takut"
    audio, sr = sf.read(render(engine, [loud, soft], "F1", tmp_path)["audio"])
    half = len(audio) // 3
    assert np.abs(audio).max() <= 0.99 and audio[:half].std() > 1.4 * audio[-half:].std()
