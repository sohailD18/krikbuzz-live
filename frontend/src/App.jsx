import { useState } from "react";
import Login from "./Login";
import Scoreboard from "./Scoreboard";
import BallFeed from "./BallFeed";
import Predictions from "./Predictions";
import Leaderboard from "./Leaderboard";
import Chat from "./Chat";
import Ask from "./Ask";
import { setSession } from "./api";
import { useStore } from "./store";
import { useMatchSocket } from "./useMatchSocket";

const TABS = [["feed", "Live"], ["predict", "Predict"], ["chat", "Chat"], ["ask", "Ask"]];

function Match() {
  useMatchSocket("demo");
  const [tab, setTab] = useState("feed");
  const user = useStore((s) => s.user);
  const setUser = useStore((s) => s.setUser);
  const logout = () => { setSession(null); setUser(null); };

  const col = "min-h-0 flex-col gap-4";
  return (
    <div className="h-dvh flex flex-col bg-slate-100">
      <header className="max-w-7xl w-full mx-auto px-3 sm:px-4 pt-3 pb-2 flex items-center justify-between">
        <h1 className="text-lg sm:text-xl font-bold text-emerald-700">Krikbuzz Live</h1>
        <div className="text-xs sm:text-sm text-slate-700 flex items-center gap-3">
          <span className="truncate max-w-32 sm:max-w-none">{user.name} ({user.role})</span>
          <button onClick={logout} className="underline text-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-600 rounded">Log out</button>
        </div>
      </header>

      <div className="max-w-7xl w-full mx-auto px-3 sm:px-4">
        <Scoreboard />
      </div>

      <main className="flex-1 min-h-0 max-w-7xl w-full mx-auto p-3 sm:p-4 lg:grid lg:grid-cols-3 lg:gap-4">
        <div className={`${tab === "feed" ? "flex" : "hidden"} lg:flex ${col} h-full`}>
          <BallFeed />
        </div>

        <div className={`${tab === "predict" ? "flex" : "hidden"} lg:flex ${col} h-full overflow-y-auto`}>
          <Predictions />
          <Leaderboard />
        </div>

        <div className={`${tab === "chat" || tab === "ask" ? "flex" : "hidden"} lg:flex ${col} h-full`}>
          <div className={`${tab === "chat" ? "flex" : "hidden"} lg:flex flex-col flex-1 min-h-0`}>
            <Chat />
          </div>
          <div className={`${tab === "ask" ? "block" : "hidden"} lg:block`}>
            <Ask />
          </div>
        </div>
      </main>

      <nav aria-label="Sections" className="lg:hidden bg-white border-t border-slate-200 grid grid-cols-4 h-14 pb-[env(safe-area-inset-bottom)]">
        {TABS.map(([id, label]) => (
          <button key={id} onClick={() => setTab(id)} aria-current={tab === id ? "page" : undefined}
            className={`py-3 text-sm font-semibold focus:outline-none focus:ring-2 focus:ring-inset focus:ring-emerald-600 ${tab === id ? "text-emerald-700 border-t-2 border-emerald-700 -mt-px" : "text-slate-700"}`}>
            {label}
          </button>
        ))}
      </nav>
    </div>
  );
}

export default function App() {
  const user = useStore((s) => s.user);
  return user ? <Match /> : <Login />;
}