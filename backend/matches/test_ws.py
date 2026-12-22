import pytest
from channels.testing import WebsocketCommunicator
from channels.db import database_sync_to_async

from config.asgi import router
from matches.models import Match
from matches.services import create_next_ball


@pytest.mark.django_db(transaction=True)
@pytest.mark.asyncio
async def test_reconnect_gets_missed_balls_in_order():
    await database_sync_to_async(Match.objects.create)(id="demo", team_a="A", team_b="B")
    for _ in range(5):
        await database_sync_to_async(create_next_ball)("demo")

    comm = WebsocketCommunicator(router, "/ws?matchId=demo&since=2")
    connected, _ = await comm.connect()
    assert connected
    seqs = [(await comm.receive_json_from())["seq"] for _ in range(3)]
    assert seqs == [3, 4, 5]
    await comm.disconnect()


@pytest.mark.django_db(transaction=True)
@pytest.mark.asyncio
async def test_unknown_match_rejected():
    comm = WebsocketCommunicator(router, "/ws?matchId=nope&since=0")
    connected, _ = await comm.connect()
    assert not connected