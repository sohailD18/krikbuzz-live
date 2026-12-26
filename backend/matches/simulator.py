import asyncio
import logging

from .services import broadcast_ball, create_next_ball_async
from ai.commentary import commentary_task

log = logging.getLogger(__name__)
INTERVAL = 2.0
_task = None
_bg = set()

import time

async def run_forever(match_id="demo"):
    while True:
        started = time.monotonic()
        try:
            ball = await create_next_ball_async(match_id)
            await broadcast_ball(ball.to_dict(), match_id)
            d = ball.to_dict()
            t = asyncio.create_task(commentary_task(d, match_id))
            _bg.add(t)
            t.add_done_callback(_bg.discard)
            log.info("ball seq=%s", ball.seq)
        except Exception:
            log.exception("simulator tick failed")
        log.info("tick took %.2fs", time.monotonic() - started)
        await asyncio.sleep(max(0.0, INTERVAL - (time.monotonic() - started)))


def start(match_id="demo"):
    global _task
    if _task is None or _task.done():
        _task = asyncio.get_running_loop().create_task(run_forever(match_id))
    return _task