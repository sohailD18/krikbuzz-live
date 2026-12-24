import asyncio, json, sys, time
import websockets

URL = sys.argv[1] if len(sys.argv) > 1 else "ws://localhost:8000/ws?matchId=demo&since=999999"
CLIENTS, BALLS = 50, 5


async def client(i, results, connected, ready):
    await asyncio.sleep(i * 0.05)
    async with websockets.connect(URL, open_timeout=30) as ws:
        connected.append(i)
        await ready.wait()
        start = None
        while True:
            msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=30))
            if msg.get("type") != "ball":
                continue
            if start is None:
                start = msg["seq"] + 1      # ignore the ball in flight while syncing
                continue
            if msg["seq"] < start:
                continue
            results.setdefault(msg["seq"], []).append(time.time())
            if len(results) >= BALLS + 1 and msg["seq"] >= start + BALLS:
                return


async def main():
    results, connected = {}, []
    ready = asyncio.Event()
    tasks = [asyncio.create_task(client(i, results, connected, ready)) for i in range(CLIENTS)]
    while len(connected) < CLIENTS and not any(t.done() for t in tasks):
        await asyncio.sleep(0.1)
    ready.set()
    out = await asyncio.gather(*tasks, return_exceptions=True)
    errors = [e for e in out if isinstance(e, Exception)]
    print(f"connected: {len(connected)}/{CLIENTS}, errors: {len(errors)}")
    if errors:
        print("first error:", repr(errors[0]))
    for seq, times in sorted(results.items()):
        print(f"seq {seq}: {len(times)} clients, spread {(max(times)-min(times))*1000:.0f} ms")
    full = {s: t for s, t in results.items() if len(t) == CLIENTS}
    ok = len(full) >= 3 and all(max(t) - min(t) < 1 for t in full.values())
    print("OK" if ok else "FAIL")

asyncio.run(main())
