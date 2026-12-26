# Krikbuzz Live: frontend

React 18 + Vite + Tailwind. State is in Zustand, live data comes from a native WebSocket that reconnects with its last `seq`.

## Run

```bash
npm install
cp .env.example .env     # or create .env with the two variables below
npm run dev              # http://localhost:5173
npm run build && npm run preview   # production build with the service worker (http://localhost:4173)
```

## Environment

| Variable | Example |
|---|---|
| `VITE_API_URL` | `http://localhost:8000` |
| `VITE_WS_URL` | `ws://localhost:8000` (use `wss://` when deployed over HTTPS) |

## Structure

| File | Purpose |
|---|---|
| `src/api.js` | REST client, token handling |
| `src/store.js` | Zustand store, merges history and live balls by `seq`, caches the last scorecard |
| `src/useMatchSocket.js` | WebSocket with backoff, reconnect from `lastSeq`, back-forward cache recovery |
| `src/Scoreboard.jsx`, `BallFeed.jsx` | Live score and ball-by-ball feed |
| `src/Predictions.jsx`, `Leaderboard.jsx` | Over predictions and ranking |
| `src/Chat.jsx`, `Ask.jsx` | Fan chat and Ask the match (with voice) |

Accessibility: semantic landmarks, labelled inputs, `aria-live` regions for the score and feed, visible focus rings.