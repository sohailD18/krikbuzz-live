from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .models import Ball, Match
from .services import group_name


@database_sync_to_async
def balls_after(match_id, since):
    return [b.to_dict() for b in Ball.objects.filter(match_id=match_id, seq__gt=since).order_by("seq")[:1000]]


@database_sync_to_async
def get_last_seq(match_id):
    return Match.objects.filter(pk=match_id).values_list("last_seq", flat=True).first()


class MatchConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        q = parse_qs(self.scope["query_string"].decode())
        self.match_id = (q.get("matchId") or [""])[0]
        try:
            since = int((q.get("since") or ["0"])[0])
        except ValueError:
            since = 0

        last_seq = await get_last_seq(self.match_id)
        if last_seq is None:
            await self.close(code=4404)
            return
        since = min(since, last_seq)      # a "future" since can't hide live balls

        self.group = group_name(self.match_id)
        self.replaying = True
        self.buffer = []
        self.last_sent = since

        # 1) subscribe first so no live ball can fall in the gap
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

        # 2) replay everything after `since`, in order
        for b in await balls_after(self.match_id, since):
            await self.send_json(b)
            self.last_sent = b["seq"]

        # 3) flush buffered live balls, skipping anything already sent
        self.replaying = False
        for b in sorted(self.buffer, key=lambda x: x["seq"]):
            if b["seq"] > self.last_sent:
                await self.send_json(b)
                self.last_sent = b["seq"]
        self.buffer = []

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def ball_event(self, event):
        b = event["payload"]
        if self.replaying:
            self.buffer.append(b)
        elif b["seq"] > self.last_sent:
            await self.send_json(b)
            self.last_sent = b["seq"]

    async def commentary_event(self, event):   # used in Phase 6
        await self.send_json(event["payload"])
        
    async def chat_event(self, event):
        await self.send_json(event["payload"])