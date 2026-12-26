import { useEffect, useState } from "react";
import { api } from "./api";

const BUCKETS = ["0-5", "6-10", "11+"];

export default function Predictions() {
  const [open, setOpen] = useState(null);
  const [mine, setMine] = useState([]);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      const [o, m] = await Promise.all([
        api("/api/matches/demo/predictions/open"),
        api("/api/matches/demo/predictions/mine"),
      ]);
      setOpen(o);
      setMine(m.predictions);
    } catch (e) { setMsg(e.message); }
  }

  useEffect(() => { load(); const t = setInterval(load, 6000); return () => clearInterval(t); }, []);

  async function pick(bucket) {
    setBusy(true); setMsg("");
    try {
      await api("/api/matches/demo/predictions", {
        method: "POST", body: { innings: open.innings, over: open.over, bucket },
      });
      setMsg(`Locked in ${bucket} for the next over.`);
      load();
    } catch (e) { setMsg(e.message); }
    finally { setBusy(false); }
  }

  const done = open && mine.some((p) => p.innings === open.innings && p.over === open.over);

  return (
    <section aria-labelledby="pred-h" className="rounded-xl bg-white p-4 shadow min-h-40">
      <h2 id="pred-h" className="font-semibold mb-1">Predict the next over</h2>
      {!open ? <p className="text-slate-500">Loading…</p> : (
        <>
          <p className="text-sm text-slate-600 mb-3">Runs in the next over:</p>
          <div className="flex gap-2" role="group" aria-label="Runs bucket">
            {BUCKETS.map((b) => (
              <button key={b} disabled={busy || done} onClick={() => pick(b)}
                className="flex-1 rounded border border-emerald-700 py-2 font-semibold text-emerald-800 hover:bg-emerald-50 disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-emerald-600">
                {b}
              </button>
            ))}
          </div>
          {done && <p className="text-sm text-slate-600 mt-2">You have predicted this over.</p>}
        </>
      )}
      <p role="status" className="text-sm mt-2 min-h-5 text-slate-700">{msg}</p>
      {mine.length > 0 && (
        <ul className="mt-2 text-sm space-y-1">
          {mine.slice(0, 5).map((p, i) => (
            <li key={i} className="flex justify-between">
              <span>Over {p.over}: {p.bucket}</span>
              <span className="font-semibold">{p.points == null ? "pending" : `${p.points} pts`}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}