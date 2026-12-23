from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from matches.services import group_name
from matches.views import _match_or_404
from .models import ChatMessage
from .moderation import is_abusive, llm_flags
from .ratelimit import allow


@api_view(["POST"])
def post_chat(request, match_id):
    m = _match_or_404(match_id)
    text = str(request.data.get("text", "")).strip()
    if not text or len(text) > 300:
        return Response({"detail": "text must be 1 to 300 characters."}, status=400)
    if not allow(request.user.id):
        return Response({"detail": "Slow down: max 5 messages per 10 seconds."}, status=429)
    if is_abusive(text) or llm_flags(text):
        return Response({"detail": "Message blocked by moderation."}, status=422)
    msg = ChatMessage.objects.create(match=m, user=request.user, text=text)
    async_to_sync(get_channel_layer().group_send)(
        group_name(match_id), {"type": "chat.event", "payload": msg.to_dict()})
    return Response(msg.to_dict(), status=201)


@api_view(["GET"])
@permission_classes([AllowAny])
def recent_chat(request, match_id):
    _match_or_404(match_id)
    qs = ChatMessage.objects.filter(match_id=match_id).select_related("user").order_by("-id")[:50]
    return Response({"messages": [m.to_dict() for m in reversed(list(qs))]})