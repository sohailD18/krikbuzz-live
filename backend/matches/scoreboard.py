def format_overs(legal_balls: int) -> str:
    return f"{legal_balls // 6}.{legal_balls % 6}"


def scoreboard(balls, innings=None):
    """balls: iterable of Ball. Overs count legal balls only."""
    runs = wickets = legal = 0
    for b in balls:
        if innings is not None and b.innings != innings:
            continue
        runs += b.runs + b.extras
        wickets += 1 if b.wicket else 0
        legal += 1 if b.is_legal else 0
    rr = round(runs / (legal / 6), 2) if legal else 0.0
    return {"runs": runs, "wickets": wickets, "legalBalls": legal,
            "overs": format_overs(legal), "runRate": rr}