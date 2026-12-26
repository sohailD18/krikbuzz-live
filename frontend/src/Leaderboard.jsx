import { useEffect, useState } from "react";
import { api } from "./api";

export default function Leaderboard() {
  const [rows, setRows] = useState(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    const load = () => api("/api/matches/demo/leaderboard").then((r) => { setRows(r.leaderboard); setErr(""); })
      .catch((e) => setErr(e.message));
    load();
    const t = setInterval(load, 5000);
    return () => clearInterval(t);
  }, []);

  return (
    <section aria-labelledby="lb-h" className="rounded-xl bg-white p-4 shadow min-h-40">
      <h2 id="lb-h" className="font-semibold mb-2">Leaderboard</h2>
      {err && <p role="alert" className="text-sm text-red-600">{err}</p>}
      {rows === null && !err ? <p className="text-slate-500">Loading…</p>
        : rows && rows.length === 0 ? <p className="text-slate-500">No scores yet. Predict an over to get on the board.</p>
        : rows && (
          <ol className="space-y-1 text-sm">
            {rows.slice(0, 10).map((r) => (
              <li key={r.userId} className="flex justify-between">
                <span>{r.rank}. {r.name}</span>
                <span className="font-semibold">{r.points} pts</span>
              </li>
            ))}
          </ol>
        )}
    </section>
  );
}