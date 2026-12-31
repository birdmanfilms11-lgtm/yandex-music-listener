import os, io, base64, math, wave, secrets, struct
from typing import Literal
from functools import lru_cache
from mcp.server.fastmcp import FastMCP
from mcp.types import AudioContent, ToolAnnotations
from starlette.responses import PlainTextResponse

mcp = FastMCP("Listener test", host="0.0.0.0", port=int(os.getenv("PORT","8000")), stateless_http=True, json_response=True)
safe = ToolAnnotations(readOnlyHint=True, openWorldHint=False)

@mcp.custom_route("/", methods=["GET"])
async def health(request):
    return PlainTextResponse("Listener test online")

@mcp.tool(annotations=safe)
def connection_test() -> str:
    """Check connectivity only."""
    return "ok"

@lru_cache(maxsize=2)
def pulse(frequency: int) -> bytes:
    samples = [int(12000 * math.sin(math.tau * frequency * i / 16000)
                   * min(1, i / 100, (3999 - i) / 100)) for i in range(4000)]
    return struct.pack("<4000h", *samples)


@mcp.tool(annotations=safe, structured_output=False)
def audio_capability_probe(seconds: Literal[0, 10, 30, 60, 180] = 0) -> AudioContent:
    """Return a WAV test. Default: five tones. Longer tests use one pulse per second."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setparams((1, 2, 16000, 0, "NONE", "NONE"))
        gap = bytes(24000 if seconds else 4000)
        for _ in range(seconds or 5):
            w.writeframesraw(pulse(secrets.choice([350, 1100])) + gap)
    return AudioContent(type="audio", mimeType="audio/wav",
                        data=base64.b64encode(buf.getvalue()).decode())


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
