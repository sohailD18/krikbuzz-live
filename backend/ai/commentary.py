import asyncio
import re

from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer

from matches.models import Ball
from matches.services import group_name
from . import llm

SYSTEM = ("You are a lively cricket commentator. Write ONE short line (max 20 words) about the "
          "delivery described in FACTS. Use only the names and numbers in FACTS. Do not mention "
          "overs, totals, or anything not in FACTS. No hashtags, no quotes.")


def template(b):
    who, bw, runs = b["batter"], b["bowler"], b["runs"]
    if b["wicket"]:
        return f"WICKET! {bw} strikes and {who} has to walk back."
    if b["extraType"] == "wide":
        return f"Wide from {bw}, {b['extras']} extra added."
    if b["extraType"] == "noball":
        return f"No ball from {bw}, {runs + b['extras']} run(s) added."
    if runs == 0:
        return f"Dot ball, {who} defends against {bw}."
    if runs == 4:
        return f"FOUR! {who} finds the boundary off {bw}."
    if runs == 6:
        return f"SIX! {who} sends {bw} into the stands."
    return f"{who} takes {runs} run(s) off {bw}."


def facts(b):
    return (f"batter={b['batter']}; bowler={b['bowler']}; runs_off_bat={b['runs']}; "
            f"extras={b['extras']}; extra_type={b['extraType'] or 'none'}; "
            f"wicket={'yes' if b['wicket'] else 'no'}")


def _consistent(text, b):
    """Reject lines that contradict the ball or contain numbers not in the facts."""
    low = text.lower()
    if "\n" in text or len(text) > 200:
        return False
    allowed = set(re.findall(r"\d+", facts(b)))
    if not set(re.findall(r"\d+", text)) <= allowed:
        return False
    words = set(re.findall(r"[a-z]+", low))
    if "six" in words and b["runs"] != 6:
        return False
    if "four" in words and b["runs"] != 4:
        return False
    if words & {"wicket", "bowled", "caught", "lbw", "dismissed"} and not b["wicket"]:
        return False
    return True


def build(b):
    """Sync. LLM only for notable balls, template otherwise."""
    notable = b["wicket"] or b["runs"] in (4, 6) or b["extras"] > 0
    if notable and llm.provider():
        text = llm.complete(SYSTEM, "FACTS: " + facts(b))
        if text and _consistent(text.strip('"'), b):
            return text.strip('"')
    return template(b)


@sync_to_async
def _save(match_id, seq, text):
    Ball.objects.filter(match_id=match_id, seq=seq).update(commentary=text[:300])


async def commentary_task(b, match_id):
    """Runs after the ball was saved and broadcast, so it can never delay the feed."""
    try:
        text = await asyncio.to_thread(build, b)
        await _save(match_id, b["seq"], text)
        await get_channel_layer().group_send(group_name(match_id), {
            "type": "commentary.event",
            "payload": {"type": "commentary", "matchId": match_id, "seq": b["seq"], "text": text}})
    except Exception:
        import logging
        logging.getLogger(__name__).exception("commentary failed")