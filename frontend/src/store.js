import { create } from "zustand";
import { getUser } from "./api";

const KEY = "kb_cache";
const load = () => {
  try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; }
};
export const save = (balls, commentary) => {
  try {
    localStorage.setItem(KEY, JSON.stringify({ balls: balls.slice(-60), commentary }));
  } catch { /* storage full or blocked */ }
};
const cached = load();

export const useStore = create((set) => ({
  user: getUser(),
  setUser: (user) => set({ user }),

  balls: cached.balls || [],      // sorted by seq, no duplicates
  lastSeq: cached.balls?.length ? Math.max(...cached.balls.map((b) => b.seq)) : 0,
  commentary: cached.commentary || {},   // seq -> text
  chat: [],
  connection: "connecting",       // connecting | live | reconnecting
  setConnection: (connection) => set({ connection }),

  addBalls: (incoming) => set((s) => {
    const seen = new Set(s.balls.map((b) => b.seq));
    const fresh = incoming.filter((b) => !seen.has(b.seq));
    if (!fresh.length) return s;
    const balls = [...s.balls, ...fresh].sort((a, b) => a.seq - b.seq).slice(-400);
    const commentary = { ...s.commentary };
    fresh.forEach((b) => { if (b.commentary) commentary[b.seq] = b.commentary; });
    const next = { balls, commentary, lastSeq: Math.max(s.lastSeq, ...fresh.map((b) => b.seq)) };
    save(balls, commentary);
    return next;
  }),
  setCommentary: (seq, text) => set((s) => {
    const commentary = { ...s.commentary, [seq]: text };
    save(s.balls, commentary);
    return { commentary };
  }),
  setChat: (chat) => set({ chat }),
  addChat: (m) => set((s) => s.chat.some((x) => x.id === m.id) ? s : { chat: [...s.chat, m].slice(-100) }),
}));

// keep every tab in sync with the stored login (login or logout in one tab updates the others)
if (typeof window !== "undefined") {
  window.addEventListener("storage", (e) => {
    if (e.key === "kb_user" || e.key === "kb_token") {
      useStore.getState().setUser(getUser());
    }
  });
}