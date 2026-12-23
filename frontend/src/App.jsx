import Login from "./Login";
import Scoreboard from "./Scoreboard";
import BallFeed from "./BallFeed";
import { useStore } from "./store";
import { useMatchSocket } from "./useMatchSocket";

function Match() {
  useMatchSocket("demo");
  return (
    <main className="max-w-xl mx-auto p-4 space-y-4 bg-slate-100 min-h-screen">
      <Scoreboard />
      <BallFeed />
    </main>
  );
}

export default function App() {
  const user = useStore((s) => s.user);
  return user ? <Match /> : <Login />;
}