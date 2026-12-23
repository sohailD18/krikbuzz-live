from django.conf import settings
from django.db import models


class ChatMessage(models.Model):
    match = models.ForeignKey("matches.Match", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["match", "id"])]

    def to_dict(self):
        return {"type": "chat", "id": self.id, "matchId": self.match_id,
                "user": self.user.name, "text": self.text,
                "at": self.created_at.isoformat()}