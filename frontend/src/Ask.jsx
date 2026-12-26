import { useRef, useState } from "react";
import { api } from "./api";

const SR = typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);

export default function Ask() {
  const [q, setQ] = useState("");
  const [answer, setAnswer] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [listening, setListening] = useState(false);
  const [speak, setSpeak] = useState(true);
  const rec = useRef(null);

  async function ask(question) {
    if (!question.trim()) return;
    setBusy(true); setErr(""); setAnswer("");
    try {
      const text = (await api("/api/matches/demo/ask", { method: "POST", body: { question } })).answer;
      setAnswer(text);
      if (speak && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(new SpeechSynthesisUtterance(text));
      }
    } catch (e) { setErr(e.message); }
    finally { setBusy(false); }
  }

  function listen() {
    if (!SR) return;
    if (listening) { rec.current?.stop(); return; }
    const r = new SR();
    r.lang = "en-IN";
    r.interimResults = false;
    r.maxAlternatives = 1;
    r.onstart = () => { setListening(true); setErr(""); };
    r.onend = () => setListening(false);
    r.onerror = (e) => {
      setListening(false);
      setErr(e.error === "not-allowed" ? "Microphone permission was denied." : "Could not hear that. Try again.");
    };
    r.onresult = (e) => {
      const said = e.results[0][0].transcript;
      setQ(said);
      ask(said);
    };
    rec.current = r;
    r.start();
  }

  const btn = "rounded px-4 font-semibold focus:outline-none focus:ring-2 focus:ring-emerald-600";

  return (
    <section aria-labelledby="ask-h" className="rounded-xl bg-white p-4 shadow">
      <h2 id="ask-h" className="font-semibold mb-2">Ask the match</h2>
      <form onSubmit={(e) => { e.preventDefault(); ask(q); }} className="flex gap-2">
        <label htmlFor="ask-in" className="sr-only">Your question</label>
        <input id="ask-in" value={q} onChange={(e) => setQ(e.target.value)} maxLength={300}
          className="flex-1 rounded border border-slate-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-600"
          placeholder="Who is the top scorer?" />
        {SR && (
          <button type="button" onClick={listen} aria-pressed={listening}
            aria-label={listening ? "Stop listening" : "Ask by voice"}
            className={`${btn} border border-emerald-700 ${listening ? "bg-red-600 text-white border-red-600" : "text-emerald-800 hover:bg-emerald-50"}`}>
            {listening ? "Stop" : "Mic"}
          </button>
        )}
        <button disabled={busy} className={`${btn} bg-emerald-700 text-white hover:bg-emerald-800 disabled:opacity-60`}>
          {busy ? "…" : "Ask"}
        </button>
      </form>

      <label className="flex items-center gap-2 text-xs text-slate-600 mt-2">
        <input type="checkbox" checked={speak} onChange={(e) => setSpeak(e.target.checked)} />
        Read answers aloud
      </label>

      <p role="status" aria-live="polite" className="text-sm mt-2 min-h-5">
        {listening ? "Listening…" : answer}
      </p>
      <p role="alert" className="text-sm text-red-600">{err}</p>
    </section>
  );
}