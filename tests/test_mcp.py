"""Klien MCP sungguhan lewat stdio dengan model asli; dilewati bila model belum diunduh."""
import asyncio
import json
import sys

import pytest
import soundfile as sf
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from dalang.engine import MODEL_DIR

pytestmark = pytest.mark.skipif(not (MODEL_DIR / "onnx").is_dir(), reason="model belum diunduh")


def test_speak_over_stdio(tmp_path):
    async def go():
        params = StdioServerParameters(command=sys.executable, args=["-m", "dalang.server"],
                                       env={"DALANG_OUT_DIR": str(tmp_path)})
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            init = await session.initialize()
            tools = {t.name for t in (await session.list_tools()).tools}
            gated = await session.call_tool("speak", {"lines": [{"text": '"Halo," sapanya.'}]})
            assert gated.is_error and "set_brief" in gated.content[0].text
            await session.call_tool("set_brief", {"user_answer": "terserah", "characters": {"Kakek": "M2"}})
            ok = await session.call_tool("speak", {"lines": [
                {"text": "Kakek bertanya, sudah jam 9.00?"},
                {"text": "Sudah, Nak.", "voice": "Kakek", "pace": "lambat", "emotion": "sedih"},
                {"text": "Bukan aku yang mengambil uangnya, tapi dia.", "emphasis": ["dia"]}]})
            bad = await session.call_tool("speak", {"lines": [{"text": "Halo", "voice": "Z9"}]})
            return init, tools, ok, bad

    init, tools, ok, bad = asyncio.run(go())
    assert tools == {"set_brief", "speak", "revise_line", "list_voices"}
    assert "tanyakan dulu" in init.instructions
    assert not ok.is_error
    result = json.loads(ok.content[0].text)
    audio, sr = sf.read(result["audio"])
    assert len(audio) / sr > 3 and len(result["lines"]) == 3
    assert not any("notes" in x for x in result["lines"])     # kata yang ditekankan ketemu
    assert bad.is_error and "lines[0].voice" in bad.content[0].text
