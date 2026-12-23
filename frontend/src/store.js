import { create } from "zustand";
import { getUser } from "./api";

export const useStore = create((set, get) => ({
  user: getUser(),
  setUser: (user) => set({ user }),

  balls: [],            // sorted by seq, no duplicates
  lastSeq: 0,
  commentary: {},       // seq -> text
  chat: [],
  connection: "connecting",   // connecting | live | reconnecting
  setConnection: (connection) => set({ connection }),

  addBalls: (incoming) => set((s) => {
    const seen = new Set(s.balls.map((b) => b.seq));
    const fresh = incoming.filter((b) => !seen.has(b.seq));
    if (!fresh.length) return s;
    const balls = [...s.balls, ...fresh].sort((a, b) => a.seq - b.seq).slice(-400);
    const commentary = { ...s.commentary };
    fresh.forEach((b) => { if (b.commentary) commentary[b.seq] = b.commentary; });
    return { balls, commentary, lastSeq: Math.max(s.lastSeq, ...fresh.map((b) => b.seq)) };
  }),
  setCommentary: (seq, text) => set((s) => ({ commentary: { ...s.commentary, [seq]: text } })),
  setChat: (chat) => set({ chat }),
  addChat: (m) => set((s) => s.chat.some((x) => x.id === m.id) ? s : { chat: [...s.chat, m].slice(-100) }),
}));