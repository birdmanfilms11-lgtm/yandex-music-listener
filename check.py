import httpx
from server import *
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
async def check():
    async with httpx.AsyncClient(trust_env=False) as local, streamable_http_client('http://127.0.0.1:8000/mcp',http_client=local) as (r,w,_), ClientSession(r,w) as c:
        await c.initialize()
        assert (await c.call_tool("connection_test",{})).content[0].text=="ok"
        result=await c.call_tool("audio_capability_probe",{})
        a,=result.content
        assert a.type=="audio"
        with wave.open(io.BytesIO(base64.b64decode(a.data))) as audio:
            print(audio.getparams())
asyncio.run(check())
