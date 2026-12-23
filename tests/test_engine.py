import supertonic

from dalang.engine import Supertonic


def test_model_is_loaded_once(tmp_path, monkeypatch):
    (tmp_path / "onnx").mkdir()
    loads = []
    monkeypatch.setattr(supertonic, "TTS", lambda **kw: loads.append(kw) or type("T", (), {"sample_rate": 1})())
    engine = Supertonic(tmp_path)
    assert engine.sample_rate == engine.sample_rate == 1 and len(loads) == 1


def test_cheerful_line_uses_another_style_but_keeps_the_voice_pitch():
    import numpy as np
    import pytest

    from dalang.dsp import median_pitch
    from dalang.engine import MODEL_DIR, NETRAL

    if not (MODEL_DIR / "onnx").is_dir():
        pytest.skip("model belum diunduh")
    engine = Supertonic()
    for voice in ("F1", "M3"):
        usual = median_pitch(engine.synthesize(NETRAL, voice, 1.05), engine.sample_rate)
        y = engine.synthesize("Keluar dari rumahku sekarang juga!", voice, 1.05, "senang")
        assert np.abs(y).max() > 0.05
        assert median_pitch(y, engine.sample_rate) == pytest.approx(usual, rel=0.12)
    assert not np.allclose(engine._cheerful("M3").ttl, engine._tts.get_voice_style("M3").ttl)
