from django.conf import settings
from django.db import models


class Prediction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    match = models.ForeignKey("matches.Match", on_delete=models.CASCADE)
    innings = models.PositiveSmallIntegerField()
    over = models.PositiveSmallIntegerField()
    bucket = models.CharField(max_length=5)          # "0-5", "6-10", "11+"
    points = models.PositiveSmallIntegerField(null=True, blank=True)  # null = not scored yet
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["user", "match", "innings", "over"], name="uniq_prediction_per_over")]
        indexes = [models.Index(fields=["match", "innings", "over"])]