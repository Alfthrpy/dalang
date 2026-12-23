"""Kebutuhan user. speak menolak naskah berperan sebelum ini terisi, agar agen bertanya dulu."""
import re

QUESTIONS = {
    "purpose": "Audionya dipakai untuk apa (cerita, iklan, penjelasan)?",
    "mood": "Suasananya bagaimana (tegang, hangat, lucu, atau terserah)?",
    "characters": "Tokoh dibacakan dengan suara berbeda, atau cukup satu narator?",
}
QUOTE = re.compile(r'"[^"]*\w[^"]*"|“[^”]*”')


class Brief:
    def __init__(self):
        self.data: dict | None = None

    def set(self, user_answer: str, **fields) -> dict:
        if not user_answer.strip():
            return {"tersimpan": False, "questions": list(QUESTIONS.values()),
                    "next": "Tanyakan ke user, tunggu jawabannya, lalu panggil set_brief lagi."}
        self.data = (self.data or {}) | {k: v for k, v in fields.items() if v} | {"user_answer": user_answer}
        missing = [] if "terserah" in user_answer.lower() else [q for k, q in QUESTIONS.items() if k not in self.data]
        return {"tersimpan": True, "brief": self.data} | ({"questions": missing} if missing else {})

    def voice_of(self, name: str | None) -> str | None:
        """Nama tokoh di brief -> suara."""
        return (self.data or {}).get("characters", {}).get(name, name)

    def require(self, lines, narrator: str) -> None:
        acted = any(QUOTE.search(x.text) or x.emotion or (x.voice and x.voice != narrator) for x in lines)
        if acted and self.data is None:
            raise ValueError(
                "Belum dibuat: naskah ini punya dialog atau peran, dan kebutuhan user belum dicatat.\n"
                "1. Kirim pesan ke user berisi pertanyaan ini, lalu BERHENTI dan tunggu jawabannya:\n- "
                + "\n- ".join(QUESTIONS.values())
                + "\n2. Panggil set_brief dengan user_answer berisi kata-kata user sendiri, lalu speak lagi."
                "\nJangan mengarang jawaban. Bila user sudah menjelaskannya di pesan sebelumnya, langsung set_brief.")
