import asyncio
import logging

from .services import broadcast_ball, create_next_ball_async

log = logging.getLogger(__name__)
INTERVAL = 3.0
_task = None


async def run_forever(match_id="demo"):
    while True:
        try:
            ball = await create_next_ball_async(match_id)
            await broadcast_ball(ball.to_dict(), match_id)
            log.info("ball seq=%s", ball.seq)
        except Exception:
            log.exception("simulator tick failed")
        await asyncio.sleep(INTERVAL)


def start(match_id="demo"):
    global _task
    if _task is None or _task.done():
        _task = asyncio.get_running_loop().create_task(run_forever(match_id))
    return _task