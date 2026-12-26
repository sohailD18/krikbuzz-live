import { useStore } from "./store";
import { scoreOf, ballLabel } from "./scoring";

const BADGE = {
  live: ["Live", "bg-emerald-100 text-emerald-800"],
  connecting: ["Connecting…", "bg-amber-100 text-amber-800"],
  reconnecting: ["Reconnecting…", "bg-red-100 text-red-800"],
};

const chip = (b) =>
  b.wicket ? "bg-red-600 text-white"
  : b.runs === 6 ? "bg-purple-600 text-white"
  : b.runs === 4 ? "bg-white text-emerald-800"
  : !b.isLegal ? "bg-amber-200 text-amber-900"
  : "bg-emerald-700 text-white";

export default function Scoreboard() {
  const balls = useStore((s) => s.balls);
  const connection = useStore((s) => s.connection);
  const sb = scoreOf(balls);
  const [label, cls] = BADGE[connection];
  const online = typeof navigator === "undefined" ? true : navigator.onLine;
  const last = balls[balls.length - 1];
  const thisOver = last
    ? balls.filter((b) => b.innings === last.innings && b.over === last.over)
    : [];

  return (
    <section
      aria-labelledby="sb-h"
      className="rounded-xl bg-gradient-to-br from-emerald-800 to-emerald-900 text-white p-3 sm:p-4 shadow"
    >
      <div className="flex items-center justify-between">
        <h2 id="sb-h" className="text-xs sm:text-sm uppercase tracking-wide text-emerald-100">
          India vs Australia
        </h2>
        <span role="status" className={`text-xs font-semibold px-2 py-1 rounded-full ${cls}`}>
          {label}
        </span>
      </div>

      <p
        aria-hidden={connection === "live"}
        className={`mt-2 text-xs rounded px-2 py-1 min-h-6 ${
          connection !== "live" ? "bg-white/15" : "invisible"
        }`}
      >
        {online
          ? "Reconnecting. Showing the last known score."
          : "You are offline. Showing the last saved scorecard."}
      </p>

      {!sb ? (
        <div className="mt-2 min-h-[3.75rem] flex items-center">
          <p className="text-lg">Waiting for the first ball…</p>
        </div>
      ) : (
        <div className="mt-2 flex items-end justify-between gap-3 min-h-[3.75rem]">
          <div aria-live="polite" aria-atomic="true">
            <p className="text-4xl sm:text-5xl font-bold tabular-nums leading-none">
              {sb.runs}/{sb.wickets}
            </p>
            <p className="mt-1 text-xs sm:text-sm text-emerald-50">
              Innings {sb.innings} · {sb.overs} ov · RR {sb.runRate}
            </p>
          </div>
          <div className="flex gap-1 justify-end h-7 overflow-hidden" aria-label="This over">
            {thisOver.map((b) => (
              <span
                key={b.seq}
                className={`w-7 h-7 rounded-full text-xs font-bold flex items-center justify-center ${chip(b)}`}
              >
                {ballLabel(b)}
              </span>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}