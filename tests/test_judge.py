import numpy as np
import pytest

from dalang.normalize import normalize
from dalang.judge import cer, defects

SR = 1000


def tone(seconds, level=0.3):
    return (level * np.sin(np.arange(int(seconds * SR)) * 0.7)).astype(np.float32)


def test_cer_ignores_case_punctuation_spacing_and_number_spelling():
    assert cer("Sudah jam 9.00, dimana?", "sudah jam sembilan di mana") == 0


def test_cer_counts_wrong_words():
    assert cer("hati-hati di jalan", "hati di jalan") > 0.2
    assert cer("selamat pagi", "") == 1


@pytest.mark.parametrize("audio,text,problem", [
    (tone(2), "kalimat yang panjangnya wajar", None),
    (np.zeros(2 * SR, np.float32), "kalimat yang panjangnya wajar", "senyap"),
    (np.clip(tone(2, 3.0), -1, 1), "kalimat yang panjangnya wajar", "clipping"),
    (np.concatenate([tone(.8), np.zeros(2 * SR), tone(.8)]), "kalimat yang panjangnya wajar", "jeda janggal"),
    (tone(.4), "kalimat ini terlalu panjang untuk audio sependek itu, jelas terpotong", "terlalu pendek"),
    (tone(9), "pendek sekali", "terlalu panjang"),
])
def test_defects(audio, text, problem):
    found = defects(audio, SR, text)
    assert found == [] if problem is None else any(problem in d for d in found)


def test_resample_keeps_pitch_and_level():
    from dalang.judge import to16k
    t = np.arange(44100) / 44100
    y = to16k(np.sin(2 * np.pi * 440 * t).astype(np.float32), 44100)
    assert len(y) == 16000 and np.abs(np.fft.rfft(y)).argmax() == 440
    assert np.abs(y).max() == pytest.approx(1, abs=0.01)


def test_judge_flags_wrong_words_truncation_and_clipping():
    """Dengan model asli: audio benar lolos, salah kata, terpotong, dan clipping ditandai."""
    from dalang.engine import MODEL_DIR, Supertonic
    from dalang.judge import Judge
    judge = Judge()
    if not judge.available() or not (MODEL_DIR / "onnx").is_dir():
        pytest.skip("model belum diunduh")
    engine, text = Supertonic(), "Kami berjalan pelan menuju rumah sebelum hujan turun."
    np.random.seed(1)
    x, sr = engine.synthesize(text, "F1", 1.05), engine.sample_rate
    assert judge.check(x, sr, [text])[0] == []
    assert any("terdengar" in p for p in judge.check(x, sr, ["Ayah membeli sepeda baru di pasar kemarin."])[0])
    assert judge.check(x[: len(x) // 3], sr, [text])[0]
    assert "clipping" in judge.check(np.clip(x * 20, -1, 1), sr, [text])[0]


@pytest.mark.parametrize("second,flagged", [("jawab kakek", False), ("jauh apakah", True)])
def test_second_listener_overrules_false_alarm(tmp_path, second, flagged):
    from dalang.judge import Judge
    for name in ("a", "b"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "model.bin").touch()
    judge = Judge(tmp_path / "a", tmp_path / "b")
    def transcribe_all(clips, model_dir):
        heard = "jauh apakah" if model_dir.name == "a" else second
        return [[(heard, 0, 1)] for _ in clips]
    judge.transcribe_all = transcribe_all
    assert bool(judge.check(tone(1), SR, ["jawab Kakek."])[0]) is flagged


def test_acronym_spelling_is_not_an_error():
    said = normalize("Bikin NPWP dulu.")
    for heard in ("Bikin NPWP dulu", "bikin npwp dulu", "Bikin en pewepe dulu"):
        assert cer(said, heard) == 0
    assert cer(said, "Bikin NPBP dulu") > 0
