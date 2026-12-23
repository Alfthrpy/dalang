"""Unduh rekaman manusia bertranskrip (FLEURS id_id validation, CC BY 4.0) ke models/kalibrasi."""
import json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
out = Path(__file__).resolve().parent.parent / "models/kalibrasi"
out.mkdir(parents=True, exist_ok=True)
url = "https://datasets-server.huggingface.co/rows?dataset=google/fleurs&config=id_id&split=validation&offset=0&length=24"
rows = [r["row"] for r in json.load(urllib.request.urlopen(url, timeout=30))["rows"]]
def get(i):
    urllib.request.urlretrieve(rows[i]["audio"][0]["src"], out / f"{i:02d}.wav")
    return {"file": f"{i:02d}.wav", "text": rows[i]["transcription"]}
with ThreadPoolExecutor(6) as pool:
    (out / "teks.json").write_text(json.dumps(list(pool.map(get, range(len(rows)))), ensure_ascii=False, indent=1))
print(len(rows), "rekaman")
