# ai/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response

from matches.views import _match_or_404
from .ask import answer


@api_view(["POST"])
def ask(request, match_id):
    m = _match_or_404(match_id)
    q = str(request.data.get("question", "")).strip()
    if not q or len(q) > 300:
        return Response({"detail": "question must be 1 to 300 characters."}, status=400)
    text, _ = answer(m, q)
    return Response({"answer": text})