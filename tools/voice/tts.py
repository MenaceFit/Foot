"""Guide voice (placeholder) with Edge TTS + word timings.
Usage: python tts.py "text" out.mp3 [voice] [rate]
Writes out.mp3 and out.words.json ([{w, s, e}] in seconds)."""
import sys, json, asyncio, os
ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(ca):  # behind the agent proxy: trust its CA
    import certifi
    certifi.where = lambda: ca
import edge_tts

async def main(text, out, voice, rate):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(out, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                words.append({"w": ch["text"], "s": round(s, 3), "e": round(s + ch["duration"] / 1e7, 3)})
    json.dump(words, open(out.rsplit(".", 1)[0] + ".words.json", "w"), ensure_ascii=False, indent=0)
    print(len(words), "words")

a = sys.argv
asyncio.run(main(a[1], a[2], a[3] if len(a) > 3 else "fr-FR-RemyMultilingualNeural", a[4] if len(a) > 4 else "+18%"))
