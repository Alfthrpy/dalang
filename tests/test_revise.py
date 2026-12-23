import json
import os

import numpy as np
import pytest
import soundfile as sf

from dalang import server, store
from tests_support import Fake


@pytest.fixture
def fake(tmp_path, monkeypatch):
    engine = Fake()
    engine.voices = lambda: {"F1": "", "M2": ""}
    monkeypatch.setattr(server, "engine", engine)
    monkeypatch.setattr(server, "OUT_DIR", tmp_path)
    monkeypatch.setattr(server.judge, "available", lambda: False)
    monkeypatch.setattr(server, "VERSIONS", 0)
    monkeypatch.setattr(server.brief, "data", {"user_answer": "terserah"})
    return engine


def speak():
    return server.speak([server.Line(text="Satu."), server.Line(text='"Dua!" kata Raka.', voice="M2"),
                         server.Line(text="Tiga.")])


def test_only_the_revised_line_is_resynthesized_and_old_render_stays(fake):
    first = speak()
    fake.calls.clear()
    second = server.revise_line(first["render_id"], 1, {"pace": "cepat"})
    assert [c[:2] for c in fake.calls] == [('"Dua!"', "M2"), ("kata Raka.", "F1")]
    assert second["render_id"] != first["render_id"] and os.path.exists(first["audio"])
    assert sf.info(second["audio"]).frames == sf.info(first["audio"]).frames
    assert [x["index"] for x in second["lines"]] == [1]


def test_revising_twice_keeps_earlier_changes(fake):
    a = server.revise_line(speak()["render_id"], 0, {"voice": "M2"})
    b = server.revise_line(a["render_id"], 2, {"pace": "lambat"})
    assert store.load(server.OUT_DIR, b["render_id"])[0]["lines"][0]["voice"] == "M2"


@pytest.mark.parametrize("args,part", [
    (("r_00000000", 0, {}), "tidak ada"),
    (("../etc", 0, {}), "tidak ada"),
    ((None, 9, {}), "punya baris 0-2"),
    ((None, 0, {"voice": "Z9"}), '"Z9" tidak ada'),
    ((None, 0, {"text": None}), "tidak boleh dikosongkan"),
])
def test_errors_say_how_to_fix(fake, args, part):
    render_id, index, changes = args
    real = speak()["render_id"]
    with pytest.raises(Exception) as error:
        server.revise_line(render_id or real, index, changes)
    assert part in str(error.value)


def test_only_recent_renders_are_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "KEEP", 2)
    for i in range(4):
        rid = f"r_{i:08d}"
        (tmp_path / f"{rid}.wav").touch()
        store.save(tmp_path, rid, {}, [np.zeros(2)], [{"index": 0}], 1)
        os.utime(tmp_path / f"{rid}.json", ns=(i, i))
    assert sorted(p.name for p in tmp_path.glob("*.wav")) == ["r_00000002.wav", "r_00000003.wav"]
