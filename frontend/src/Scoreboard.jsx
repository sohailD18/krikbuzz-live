import { useStore } from "./store";
import { scoreOf } from "./scoring";

const BADGE = {
  live: ["Live", "bg-emerald-100 text-emerald-800"],
  connecting: ["Connecting…", "bg-amber-100 text-amber-800"],
  reconnecting: ["Reconnecting…", "bg-red-100 text-red-800"],
};

export default function Scoreboard() {
  const balls = useStore((s) => s.balls);
  const connection = useStore((s) => s.connection);
  const sb = scoreOf(balls);
  const [label, cls] = BADGE[connection];
  const online = typeof navigator === "undefined" ? true : navigator.onLine;

  return (
    <section aria-labelledby="sb-h" className="rounded-xl bg-emerald-800 text-white p-4 shadow">
      <div className="flex items-center justify-between">
        <h2 id="sb-h" className="text-sm uppercase tracking-wide opacity-80">India vs Australia</h2>
        <span role="status" className={`text-xs font-semibold px-2 py-1 rounded-full ${cls}`}>{label}</span>
      </div>

      {connection !== "live" && (
        <p className="mt-2 text-xs bg-white/15 rounded px-2 py-1">
          {online
            ? "Reconnecting. Showing the last known score."
            : "You are offline. Showing the last saved scorecard."}
        </p>
      )}

      {!sb ? (
        <p className="mt-4 text-lg">Waiting for the first ball…</p>
      ) : (
        <div aria-live="polite" aria-atomic="true" className="mt-2">
          <p className="text-5xl font-bold tabular-nums">{sb.runs}/{sb.wickets}</p>
          <p className="mt-1 text-sm opacity-90">
            Innings {sb.innings} · {sb.overs} overs · Run rate {sb.runRate}
          </p>
        </div>
      )}
    </section>
  );
}