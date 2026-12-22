import asyncio, json, sys, time
import websockets

URL = sys.argv[1] if len(sys.argv) > 1 else "ws://localhost:8000/ws?matchId=demo&since=999999"
CLIENTS, BALLS = 50, 5


async def client(i, results, connected):
    async with websockets.connect(URL) as ws:
        connected.append(i)
        for _ in range(BALLS):
            msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=20))
            results.setdefault(msg["seq"], []).append(time.time())


async def main():
    results, connected = {}, []
    out = await asyncio.gather(*(client(i, results, connected) for i in range(CLIENTS)),
                               return_exceptions=True)
    errors = [e for e in out if isinstance(e, Exception)]
    print(f"connected: {len(connected)}/{CLIENTS}, errors: {len(errors)}")
    if errors:
        print("first error:", repr(errors[0]))
    for seq, times in sorted(results.items()):
        print(f"seq {seq}: {len(times)} clients, spread {(max(times)-min(times))*1000:.0f} ms")
    full = {s: t for s, t in results.items() if len(t) == CLIENTS}
    ok = bool(full) and all(max(t) - min(t) < 1 for t in full.values())
    print("OK" if ok else "FAIL")

asyncio.run(main())
