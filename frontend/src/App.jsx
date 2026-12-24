import Login from "./Login";
import Scoreboard from "./Scoreboard";
import BallFeed from "./BallFeed";
import Predictions from "./Predictions";
import Leaderboard from "./Leaderboard";
import Chat from "./Chat";
import Ask from "./Ask";
import { api, setSession } from "./api";
import { useStore } from "./store";
import { useMatchSocket } from "./useMatchSocket";

function Match() {
  useMatchSocket("demo");
  const user = useStore((s) => s.user);
  const setUser = useStore((s) => s.setUser);
  const logout = () => { setSession(null); setUser(null); };

  return (
    <div className="bg-slate-100 min-h-screen">
      <header className="max-w-3xl mx-auto px-4 pt-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-emerald-700">Krikbuzz Live</h1>
        <div className="text-sm">
          {user.name} ({user.role}){" "}
          <button onClick={logout} className="underline text-emerald-700 ml-2">Log out</button>
        </div>
      </header>
      <main className="max-w-3xl mx-auto p-4 grid gap-4 md:grid-cols-2">
        <div className="md:col-span-2"><Scoreboard /></div>
        <BallFeed />
        <div className="space-y-4">
          <Predictions />
          <Leaderboard />
        </div>
        <Chat />
        <Ask />
      </main>
    </div>
  );
}

export default function App() {
  const user = useStore((s) => s.user);
  return user ? <Match /> : <Login />;
}