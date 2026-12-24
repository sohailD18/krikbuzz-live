import { useState } from "react";
import { api } from "./api";

export default function Ask() {
  const [q, setQ] = useState("");
  const [answer, setAnswer] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    if (!q.trim()) return;
    setBusy(true); setErr(""); setAnswer("");
    try { setAnswer((await api("/api/matches/demo/ask", { method: "POST", body: { question: q } })).answer); }
    catch (e2) { setErr(e2.message); }
    finally { setBusy(false); }
  }

  return (
    <section aria-labelledby="ask-h" className="rounded-xl bg-white p-4 shadow">
      <h2 id="ask-h" className="font-semibold mb-2">Ask the match</h2>
      <form onSubmit={submit} className="flex gap-2">
        <label htmlFor="ask-in" className="sr-only">Your question</label>
        <input id="ask-in" value={q} onChange={(e) => setQ(e.target.value)} maxLength={300}
          className="flex-1 rounded border border-slate-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-600"
          placeholder="Who is the top scorer?" />
        <button disabled={busy} className="rounded bg-emerald-700 text-white px-4 font-semibold hover:bg-emerald-800 disabled:opacity-60 focus:outline-none focus:ring-2 focus:ring-emerald-600">
          {busy ? "…" : "Ask"}
        </button>
      </form>
      <p role="status" aria-live="polite" className="text-sm mt-2 min-h-5">{answer}</p>
      <p role="alert" className="text-sm text-red-600">{err}</p>
    </section>
  );
}