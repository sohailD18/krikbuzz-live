import { useEffect, useRef } from "react";
import { useStore } from "./store";
import { ballLabel } from "./scoring";

const chip = (b) =>
  b.wicket ? "bg-red-600 text-white"
  : b.runs === 6 ? "bg-purple-600 text-white"
  : b.runs === 4 ? "bg-emerald-600 text-white"
  : !b.isLegal ? "bg-amber-200 text-amber-900"
  : "bg-slate-200 text-slate-800";

export default function BallFeed() {
  const balls = useStore((s) => s.balls);
  const commentary = useStore((s) => s.commentary);
  const recent = balls.slice(-30);          // oldest first, newest at the bottom
  const end = useRef(null);

  useEffect(() => {
    end.current?.scrollIntoView({ block: "nearest" });
  }, [balls.length]);

  return (
    <section aria-labelledby="feed-h" className="rounded-xl bg-white p-4 shadow h-full flex flex-col min-h-[16rem]">
      <h2 id="feed-h" className="font-semibold mb-3">Ball by ball</h2>
      {recent.length === 0 ? (
        <p className="text-slate-500">No balls yet. The next delivery will appear here.</p>
      ) : (
        <ol className="space-y-2 flex-1 min-h-0 overflow-y-auto pr-1" aria-live="polite" aria-relevant="additions">
          {recent.map((b) => (
            <li key={b.seq} className="flex items-start gap-3 h-14 overflow-hidden">
              <span className={`shrink-0 w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold ${chip(b)}`}
                    aria-label={b.wicket ? "wicket" : `${b.runs + b.extras} runs`}>
                {ballLabel(b)}
              </span>
              <div className="min-w-0">
                <p className="text-xs text-slate-500">
                  Over {b.over}.{b.ball} · {b.bowler} to {b.batter}
                </p>
                <p className="text-sm line-clamp-2">{commentary[b.seq] || <span className="text-slate-500">…</span>}</p>
              </div>
            </li>
          ))}
          <li ref={end} aria-hidden="true" />
        </ol>
      )}
    </section>
  );
}