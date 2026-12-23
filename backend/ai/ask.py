import re

from django.db.models import Count, Max, Sum

from matches.models import Ball
from matches.scoreboard import scoreboard
from . import llm

REFUSAL = ("I can only answer from this match's stored ball data: score, wickets, run rate, "
           "top scorer, top wicket-taker, boundaries, extras, or a player's runs. "
           "I can't answer that.")

SYSTEM = ("Rewrite FACTS as one friendly sentence. Use ONLY names and numbers that appear in "
          "FACTS. Never add, round or compute numbers.")

IGNORE = {"india", "australia", "krikbuzz", "ipl", "odi", "t20"}


def _intent(q):
    if re.search(r"top (run )?scor|most runs|highest scor|leading (run|bat)|best bat", q):
        return "top_scorer"
    if re.search(r"most wickets|top wicket|best bowl|leading wicket|wicket.?taker", q):
        return "top_bowler"
    if re.search(r"run rate|\brr\b", q):
        return "run_rate"
    if re.search(r"how many wickets|wickets (down|fallen|so far)|\bwickets\b", q):
        return "wickets"
    if re.search(r"sixes|\bsix\b", q):
        return "sixes"
    if re.search(r"fours|\bfour\b|boundar", q):
        return "fours"
    if re.search(r"extras|wides|no.?balls", q):
        return "extras"
    if re.search(r"\bovers?\b", q):
        return "overs"
    if re.search(r"score|total|how many runs|runs", q):
        return "score"
    return None


def answer(match, question):
    """Returns (answer_text, grounded: bool). Every number comes from the database."""
    q = question.lower()
    inn = match.balls.aggregate(m=Max("innings"))["m"]
    if inn is None:
        return "No balls have been bowled yet, so there is nothing to report.", True
    qs = Ball.objects.filter(match=match, innings=inn)
    label = f"innings {((inn - 1) % 2) + 1}"
    batters = set(qs.values_list("batter", flat=True))
    bowlers = set(qs.values_list("bowler", flat=True))
    known = {n.lower() for n in batters | bowlers}

    # a named player we have no data for -> refuse instead of answering about the team
    caps = [w for w in re.findall(r"\b[A-Z][a-z]+\b", question)[1:] if w.lower() not in IGNORE]
    named = [w for w in caps if w.lower() in known]
    unknown = [w for w in caps if w.lower() not in known]
    if unknown and not named:
        return f"I have no data for {unknown[0]} in this match.", True

    intent = _intent(q)
    if named and re.search(r"runs|score|scored", q):
        who = next(b for b in batters if b.lower() == named[0].lower()) if any(
            b.lower() == named[0].lower() for b in batters) else None
        if who is None:
            return f"{named[0]} has not batted in this {label}.", True
        r = qs.filter(batter=who).aggregate(r=Sum("runs"))["r"] or 0
        facts = f"{who} has scored {r} runs in {label}."
    elif intent == "top_scorer":
        rows = list(qs.values("batter").annotate(r=Sum("runs")).order_by("-r", "batter"))
        top = [x for x in rows if x["r"] == rows[0]["r"]]
        names = " and ".join(x["batter"] for x in top)
        facts = f"In {label}, {names} {'lead' if len(top) > 1 else 'leads'} with {rows[0]['r']} runs" \
                f"{' each' if len(top) > 1 else ''}."
    elif intent == "top_bowler":
        rows = list(qs.filter(wicket=True).values("bowler").annotate(w=Count("id")).order_by("-w", "bowler"))
        if not rows:
            return f"No wickets have fallen in {label}.", True
        top = [x for x in rows if x["w"] == rows[0]["w"]]
        names = " and ".join(x["bowler"] for x in top)
        facts = f"In {label}, {names} {'have' if len(top) > 1 else 'has'} taken {rows[0]['w']} wicket(s)" \
                f"{' each' if len(top) > 1 else ''}."
    elif intent in {"score", "wickets", "run_rate", "overs"}:
        sb = scoreboard(qs)
        facts = {
            "score": f"In {label} the score is {sb['runs']} for {sb['wickets']} after {sb['overs']} overs.",
            "wickets": f"{sb['wickets']} wicket(s) have fallen in {label}.",
            "run_rate": f"The run rate in {label} is {sb['runRate']} after {sb['overs']} overs.",
            "overs": f"{sb['overs']} overs have been bowled in {label}.",
        }[intent]
    elif intent == "sixes":
        facts = f"{qs.filter(runs=6).count()} six(es) have been hit in {label}."
    elif intent == "fours":
        facts = f"{qs.filter(runs=4).count()} four(s) have been hit in {label}."
    elif intent == "extras":
        e = qs.aggregate(e=Sum("extras"))["e"] or 0
        facts = f"{e} extra run(s) have been conceded in {label}."
    else:
        return REFUSAL, True

    return _phrase(facts), True


def _phrase(facts):
    """Optionally let the LLM reword the sentence. Reject if it adds any number or name."""
    if llm.provider():
        text = llm.complete(SYSTEM, "FACTS: " + facts, max_tokens=60)
        if text and set(re.findall(r"\d+(?:\.\d+)?", text)) <= set(re.findall(r"\d+(?:\.\d+)?", facts)):
            names = set(re.findall(r"\b[A-Z][a-z]+\b", text))
            if names <= set(re.findall(r"\b[A-Z][a-z]+\b", facts)) | {"The", "It", "That", "So"}:
                return text.strip('"')
    return facts