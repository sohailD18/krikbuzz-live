# Krikbuzz Live

A real-time cricket match centre: live scoreboard, ball-by-ball feed with AI commentary, over predictions with a leaderboard, fan chat with moderation, and "Ask the match".

- **Live app:** https://krikbuzz-live-flame.vercel.app
- **API:** https://krikbuzz-live-production-695e3fca.up.railway.app (`/api/health`)
- **Demo match id:** `demo` (a simulator emits a ball every 3 seconds, forever)
- **Admin access:** credentials are provided in the submission form (admin-only: `POST /api/matches/:id/simulate`). Fans sign up in the app.

## Architecture

```
React (Vercel) --REST--> Django + DRF ---> MySQL
      |                      |
      +---WebSocket--> Channels consumer (/ws)
                             ^
   Simulator (asyncio) -> save ball -> group_send
                             |
                             +--> AI task (commentary, off the hot path)
```

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Tailwind, Zustand, native WebSocket |
| Backend | Django 5, Django REST Framework, SimpleJWT, Django Channels |
| Server | Uvicorn (ASGI, lifespan starts the simulator at boot) |
| Database | MySQL 8 |
| LLM | Groq (`openai/gpt-oss-20b`), with template fallbacks |
| Hosting | Railway (API + MySQL), Vercel (frontend) |

## Run locally

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest pytest-django pytest-asyncio
cp .env.example .env            # set DB_*, SECRET_KEY, optional GROQ_API_KEY
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
uvicorn config.asgi:application --port 8000

# frontend
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

Environment variables: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, `DB_NAME/USER/PASSWORD/HOST/PORT`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `GROQ_API_KEY`, `GROQ_MODEL`. Frontend: `VITE_API_URL`, `VITE_WS_URL`.

## Tests

```bash
cd backend && pytest                       # 28 tests: auth, scoreboard, replay, predictions, chat, AI
python scripts/load_test.py "wss://<host>/ws?matchId=demo&since=999999"   # 50 clients
Measured on the live Railway link: 50 clients, every ball delivered to all of them with a first-to-last spread of 21 to 39 ms on the latest run (first run: 31 to 369 ms), measured from a home network. On localhost the spread was 11 to 27 ms.
```

Measured on the live Railway link: 50 clients, every ball delivered to all of them with a first-to-last spread of 31 to 369 ms (measured from a home network). On localhost the spread was 11 to 27 ms.

## API

| Method and path | Auth | Notes |
|---|---|---|
| `GET /api/health` | none | `{"status":"ok"}` |
| `POST /api/auth/signup`, `/login` | none | `{token, user}`; signup always creates a `fan` |
| `GET /api/matches`, `/api/matches/:id` | none | scoreboard per innings |
| `GET /api/matches/:id/balls?since=<seq>` | none | every ball after `seq`, in order |
| `WS /ws?matchId=<id>&since=<seq>` | none | `ball`, `commentary`, `chat` messages |
| `GET /api/matches/:id/predictions/open` | none | the over that can be predicted now |
| `POST /api/matches/:id/predictions` | Bearer | `{innings, over, bucket}`; 409 if locked or duplicate |
| `GET /api/matches/:id/leaderboard` | none | live ranking |
| `POST /api/matches/:id/chat` | Bearer | 422 if abusive, 429 over 5 per 10 s |
| `POST /api/matches/:id/ask` | Bearer | `{answer}` |
| `POST /api/matches/:id/simulate` | admin | 401 no token, 403 fan |

## Design notes

**Data model.** Every delivery is a `Ball` row with a per-match `seq` that only increases and never resets. `UNIQUE(match, seq)` and a row lock on the match give gap-free numbers. Wides and no-balls have `is_legal=false`, so overs, run rate and over completion are computed from legal balls only. Innings numbers also keep growing; the UI shows `((innings - 1) % 2) + 1`.

**Predictions.** `UNIQUE(user, match, innings, over)` prevents doubles. The server decides which over is open from the ball table (never the client clock), takes the same row lock the simulator uses, and rejects any over that already has a ball. Scoring runs in the same transaction as the sixth legal ball: 10 points for the right bucket, 3 for an adjacent one.

**Roles.** The role is stored on the user and checked in a permission class against the database on every request, so a demotion applies immediately.

## Walkthrough answers

### 1. How does a reconnecting fan get the balls they missed?

The client remembers the highest `seq` it has seen and reconnects to `/ws?matchId=demo&since=<lastSeq>`. The server (a) subscribes the socket to the match group first and buffers any live ball, (b) reads every ball with `seq > since` from MySQL and sends them in order, then (c) flushes the buffer, skipping anything with `seq <= last_sent`. Subscribing before replaying means no ball can fall into the gap, and the `seq` check means none is sent twice. The client also merges by `seq`, so duplicates are harmless. A `since` larger than the match's last seq is clamped so live balls are never hidden. The same path covers tab switches and the browser back-forward cache. `GET /balls?since=` gives the same data over REST. This is covered by automated tests.

### 2. How do you stop the AI inventing stats?

Numbers never come from the model. For "Ask the match", plain code classifies the question and runs SQL aggregates (top scorer, wickets, run rate, extras); the answer sentence is built from those results. If an LLM is enabled it may only reword that sentence, and a post-check discards its text if it contains any number or capitalised name that is not in the facts. Questions the data cannot answer ("who will win?") or players with no data get a refusal. Commentary is generated from the single ball's fields only, then validated (no numbers outside the facts, no "six" unless runs were six, no wicket words unless it was a wicket). On a timeout, rate limit, or failed check the system uses a template line, and commentary runs after the ball is broadcast, so it can never delay the feed.

### 3. What breaks first at 100,000 fans?

In order:
1. **A single process's sockets and broadcast loop.** One Uvicorn worker on 512 MB cannot hold 100k connections, and serialising the same message per socket costs CPU. The in-memory channel layer also only works inside one process.
2. **Reconnect storms hitting MySQL.** After a blip, 100k clients replay at once; each replay is a DB query.
3. **Per-process state.** The chat rate limiter and the simulator assume one instance.
4. **LLM rate limits.** Already visible on the free tier; fallbacks cover it.

Fixes: run many stateless hub instances behind a load balancer, with Redis pub/sub as the channel layer so every instance forwards each ball to its own sockets; serialise each ball once and send the same bytes; keep the last few hundred balls in Redis (or an in-memory ring buffer) so replay rarely touches MySQL and add jittered client backoff; move the rate limiter to Redis; run the simulator as a single worker holding a Redis lock; serve REST reads through a CDN; batch commentary and cache it per ball.

## Known limitations

- Single instance: the channel layer, chat rate limiter and simulator are in-memory. Redis pub/sub (stretch goal G1) is designed above but not built.
- Chat moderation is a keyword filter plus an optional LLM check, which fails open.
- The free Groq tier rate-limits; most commentary lines are templates, with the LLM used for wickets, fours and sixes.

## Bonus features

- **PWA:** installable, with the app shell cached by a service worker and the last scorecard saved locally, so it opens offline and shows the last known score. API and WebSocket traffic is never cached.
- **Voice "Ask the match":** speech recognition for the question and read-aloud for the answer (Chrome and Edge). It goes through the same grounded `/ask` endpoint.