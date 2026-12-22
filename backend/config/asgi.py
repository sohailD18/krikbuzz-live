import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_asgi = get_asgi_application()          # must run before importing app code

from channels.routing import ProtocolTypeRouter, URLRouter   # noqa: E402
from matches.routing import websocket_urlpatterns             # noqa: E402
from matches import simulator                                 # noqa: E402

router = ProtocolTypeRouter({
    "http": django_asgi,
    "websocket": URLRouter(websocket_urlpatterns),
})

async def application(scope, receive, send):
    if scope["type"] == "lifespan":
        while True:
            msg = await receive()
            if msg["type"] == "lifespan.startup":
                simulator.start("demo")
                await send({"type": "lifespan.startup.complete"})
            elif msg["type"] == "lifespan.shutdown":
                await send({"type": "lifespan.shutdown.complete"})
                return
    else:
        simulator.start("demo")      # no-op if already running
        await router(scope, receive, send)