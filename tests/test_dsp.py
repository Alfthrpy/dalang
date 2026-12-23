import numpy as np
import pytest

from dalang.dsp import EMOTIONS, shape

SR = 16000
t = np.arange(SR) / SR
VOICE = (0.1 * sum(np.sin(2 * np.pi * 150 * k * t) / k for k in range(1, 8))).astype(np.float32)


def pitch(x):
    f = x[int(.3 * len(x)):][:2048]
    ac = np.fft.irfft(np.abs(np.fft.rfft(f, 4096)) ** 2)
    lo, hi = SR // 400, SR // 70
    return SR / (lo + ac[lo:hi].argmax())


def test_neutral_without_emphasis_is_untouched():
    assert shape(VOICE, SR) is VOICE


@pytest.mark.parametrize("emotion", [e for e in EMOTIONS if EMOTIONS[e]])
def test_each_emotion_changes_length_and_level_as_declared(emotion):
    y, style = shape(VOICE, SR, emotion), EMOTIONS[emotion]
    assert len(y) / len(VOICE) == pytest.approx(style["stretch"], rel=0.03)
    assert np.std(y) / np.std(VOICE) == pytest.approx(style["gain"], rel=0.25)


def test_shift_raises_pitch():
    assert pitch(shape(VOICE, SR, "panik")) > pitch(VOICE) * 1.15


def test_emphasis_only_changes_the_word():
    y = shape(VOICE, SR, spans=[(0.4, 0.6)])
    assert len(y) / len(VOICE) == pytest.approx(1.04, abs=0.02)        # 0,2 dtk x 20%
    rms = lambda a: np.sqrt(np.mean(a ** 2))
    assert rms(y[int(.45 * SR):int(.55 * SR)]) > 1.2 * rms(y[int(.1 * SR):int(.3 * SR)])
