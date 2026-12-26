# Architecture

## Overview
React SPA (Vercel) talks to a Django + DRF API and a Django Channels WebSocket hub (Railway, Uvicorn), backed by MySQL. One asyncio simulator task drives the always-live `demo` match.

## Data flow for one ball
1. Simulator calls `create_next_ball` in one DB transaction with a row lock on the match, so `seq` is unique and gap-free.
2. If it is the 6th legal ball, predictions for that over are scored in the same transaction.
3. The ball is broadcast to the match group (`group_send`); each socket forwards it.
4. Commentary runs afterwards as a separate task (LLM for wickets, fours and sixes, template otherwise) and is sent as a `commentary` message. It never blocks the feed.

## Reconnect replay
Client sends `since=<lastSeq>`. Server subscribes to the group first and buffers live balls, replays `seq > since` from MySQL in order, then flushes the buffer skipping seqs already sent. `since` is clamped to the match's last seq.

## Key decisions
- `seq` never resets and innings numbers keep growing, so old clients can always resume.
- Overs use legal balls only (`is_legal`).
- Predictions: `UNIQUE(user, match, innings, over)`; the open over is computed from the ball table under the same lock as the simulator.
- Roles are checked in the database on every request.
- AI grounding: SQL computes numbers; the LLM may only reword; a post-check rejects new numbers or names; unanswerable questions are refused.

## Scaling and limits
Single instance: in-memory channel layer, chat rate limiter and simulator. At 100k fans, use many hub instances with Redis pub/sub, a Redis ring buffer for replay, a Redis rate limiter, a single simulator holding a lock, and a CDN for reads.

## Not built
Redis pub/sub across two instances (G1) and the AI innings summary (G2).