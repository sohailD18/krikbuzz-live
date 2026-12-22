from django.db import models


class Match(models.Model):
    id = models.CharField(primary_key=True, max_length=50)   # "demo"
    team_a = models.CharField(max_length=50)
    team_b = models.CharField(max_length=50)
    status = models.CharField(max_length=20, default="live")  # live / finished
    max_overs = models.PositiveSmallIntegerField(default=5)   # short demo innings
    last_seq = models.PositiveIntegerField(default=0)         # per-match counter

    def __str__(self):
        return f"{self.team_a} vs {self.team_b}"


class Ball(models.Model):
    EXTRAS = [("", "None"), ("wide", "Wide"), ("noball", "No ball"),
              ("bye", "Bye"), ("legbye", "Leg bye")]

    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="balls")
    seq = models.PositiveIntegerField()
    innings = models.PositiveSmallIntegerField()
    over = models.PositiveSmallIntegerField()            # 0-based over number
    ball_in_over = models.PositiveSmallIntegerField()    # legal-ball index, 1..6
    batter = models.CharField(max_length=50)
    bowler = models.CharField(max_length=50)
    runs = models.PositiveSmallIntegerField(default=0)   # runs off the bat
    extras = models.PositiveSmallIntegerField(default=0) # extra runs
    extra_type = models.CharField(max_length=10, choices=EXTRAS, blank=True, default="")
    is_legal = models.BooleanField(default=True)         # False for wide/no-ball
    wicket = models.BooleanField(default=False)
    commentary = models.CharField(max_length=300, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["match", "seq"], name="uniq_match_seq")]
        indexes = [models.Index(fields=["match", "innings", "over"])]
        ordering = ["seq"]

    @property
    def total(self):
        return self.runs + self.extras

    def to_dict(self):
        return {
            "type": "ball", "matchId": self.match_id, "seq": self.seq,
            "innings": self.innings, "over": self.over, "ball": self.ball_in_over,
            "batter": self.batter, "bowler": self.bowler,
            "runs": self.runs, "extras": self.extras, "extraType": self.extra_type,
            "isLegal": self.is_legal, "wicket": self.wicket,
            "commentary": self.commentary,
        }