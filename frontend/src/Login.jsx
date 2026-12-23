import { useState } from "react";
import { api, setSession } from "./api";
import { useStore } from "./store";

export default function Login() {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const setUser = useStore((s) => s.setUser);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const body = mode === "signup" ? form : { email: form.email, password: form.password };
      const r = await api(`/api/auth/${mode}`, { method: "POST", body });
      setSession(r.token, r.user);
      setUser(r.user);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const field = "w-full rounded border border-slate-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-600";

  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-100 p-4">
      <form onSubmit={submit} className="w-full max-w-sm bg-white rounded-xl shadow p-6 space-y-4">
        <h1 className="text-2xl font-bold text-emerald-700">Krikbuzz Live</h1>
        <p className="text-slate-600 text-sm">{mode === "login" ? "Log in to join the match." : "Create your fan account."}</p>

        {mode === "signup" && (
          <div>
            <label htmlFor="name" className="block text-sm font-medium mb-1">Name</label>
            <input id="name" className={field} value={form.name} onChange={set("name")} required autoComplete="name" />
          </div>
        )}
        <div>
          <label htmlFor="email" className="block text-sm font-medium mb-1">Email</label>
          <input id="email" type="email" className={field} value={form.email} onChange={set("email")} required autoComplete="email" />
        </div>
        <div>
          <label htmlFor="password" className="block text-sm font-medium mb-1">Password</label>
          <input id="password" type="password" minLength={8} className={field} value={form.password}
                 onChange={set("password")} required autoComplete={mode === "login" ? "current-password" : "new-password"} />
        </div>

        <p role="alert" className="text-sm text-red-600 min-h-5">{error}</p>

        <button disabled={busy} className="w-full rounded bg-emerald-700 text-white py-2 font-semibold hover:bg-emerald-800 disabled:opacity-60 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-emerald-600">
          {busy ? "Please wait…" : mode === "login" ? "Log in" : "Sign up"}
        </button>
        <button type="button" onClick={() => { setMode(mode === "login" ? "signup" : "login"); setError(""); }}
                className="w-full text-sm text-emerald-700 underline">
          {mode === "login" ? "New here? Create an account" : "Have an account? Log in"}
        </button>
      </form>
    </main>
  );
}