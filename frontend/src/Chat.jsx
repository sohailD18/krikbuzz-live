import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { useStore } from "./store";

export default function Chat() {
  const chat = useStore((s) => s.chat);
  const setChat = useStore((s) => s.setChat);
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  const [loaded, setLoaded] = useState(false);
  const end = useRef(null);

  useEffect(() => {
    api("/api/matches/demo/chat/recent").then((r) => setChat(r.messages)).catch((e) => setErr(e.message))
      .finally(() => setLoaded(true));
  }, [setChat]);
  useEffect(() => { end.current?.scrollIntoView({ block: "nearest" }); }, [chat]);

  async function send(e) {
    e.preventDefault();
    if (!text.trim()) return;
    setErr("");
    try { await api("/api/matches/demo/chat", { method: "POST", body: { text } }); setText(""); }
    catch (e2) { setErr(e2.status === 422 ? "That message was blocked by moderation." : e2.message); }
  }

  return (
    <section aria-labelledby="chat-h" className="rounded-xl bg-white p-4 shadow h-full flex flex-col min-h-0">
      <h2 id="chat-h" className="font-semibold mb-2">Fan chat</h2>
      <div className="flex-1 min-h-40 overflow-y-auto space-y-1 text-sm border rounded p-2" role="log" aria-live="polite">
        {!loaded ? <p className="text-slate-500">Loading…</p>
          : chat.length === 0 ? <p className="text-slate-500">No messages yet. Say hello!</p>
          : chat.map((m) => <p key={m.id}><span className="font-semibold">{m.user}:</span> {m.text}</p>)}
        <div ref={end} />
      </div>
      <form onSubmit={send} className="flex gap-2 mt-2">
        <label htmlFor="chat-in" className="sr-only">Message</label>
        <input id="chat-in" value={text} onChange={(e) => setText(e.target.value)} maxLength={300}
          className="flex-1 rounded border border-slate-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-600"
          placeholder="Cheer the team on…" />
        <button className="rounded bg-emerald-700 text-white px-4 font-semibold hover:bg-emerald-800 focus:outline-none focus:ring-2 focus:ring-emerald-600">Send</button>
      </form>
      <p role="alert" className="text-sm text-red-600 min-h-5 mt-1">{err}</p>
    </section>
  );
}