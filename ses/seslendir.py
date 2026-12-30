"""metin.txt -> ses.mp3 + kelimeler.json (kelime kelime zaman). Kullanım: python seslendir.py [ses] [hız]"""
import asyncio, json, sys, os, edge_tts
B = os.path.dirname(os.path.abspath(__file__))
async def ana():
    m = open(os.path.join(B, "metin.txt"), encoding="utf8").read().strip()
    c = edge_tts.Communicate(m, sys.argv[1] if len(sys.argv) > 1 else "tr-TR-AhmetNeural",
                             rate=sys.argv[2] if len(sys.argv) > 2 else "+14%", boundary="WordBoundary")
    k = []
    with open(os.path.join(B, "ses.mp3"), "wb") as f:
        async for p in c.stream():
            if p["type"] == "audio": f.write(p["data"])
            elif p["type"] == "WordBoundary":
                k.append(dict(k=p["text"], a=round(p["offset"] / 1e7, 3), b=round((p["offset"] + p["duration"]) / 1e7, 3)))
    json.dump(k, open(os.path.join(B, "kelimeler.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print(len(k), "kelime,", k[-1]["b"], "sn")
asyncio.run(ana())
