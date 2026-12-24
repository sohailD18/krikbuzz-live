import { useEffect } from "react";
import { WS, api } from "./api";
import { useStore } from "./store";

export function useMatchSocket(matchId) {
  useEffect(() => {
    let ws, timer, attempt = 0, stopped = false;
    const { addBalls, setCommentary, addChat, setConnection } = useStore.getState();

    function connect() {
      if (stopped) return;
      clearTimeout(timer);
      const since = useStore.getState().lastSeq;      // the reconnect contract
      ws = new WebSocket(`${WS}/ws?matchId=${matchId}&since=${since}`);
      ws.onopen = () => { attempt = 0; setConnection("live"); };
      ws.onmessage = (e) => {
        const m = JSON.parse(e.data);
        if (m.type === "ball") addBalls([m]);
        else if (m.type === "commentary") setCommentary(m.seq, m.text);
        else if (m.type === "chat") addChat(m);
      };
      ws.onclose = () => {
        if (stopped) return;
        setConnection("reconnecting");
        if (document.visibilityState === "hidden") return;   // revive() reconnects on return
        timer = setTimeout(connect, Math.min(1000 * 2 ** attempt++, 10000));
      };
      ws.onerror = () => ws.close();
    }

    // first load: recent history over REST, then the socket continues from lastSeq
    api(`/api/matches/${matchId}`)
      .then((m) => {
        const since = Math.max(0, (m.lastSeq || 0) - 60);
        return api(`/api/matches/${matchId}/balls?since=${since}`);
      })
      .then((r) => addBalls(r.balls))
      .catch(() => {})
      .finally(connect);

    // reconnect when the page returns from the back-forward cache or a hidden tab
    const revive = () => {
      if (stopped) return;
      if (!ws || ws.readyState === WebSocket.CLOSED || ws.readyState === WebSocket.CLOSING) {
        attempt = 0;
        connect();                 // sends the current lastSeq, server replays the gap
      }
    };
    const onPageShow = (e) => { if (e.persisted) revive(); };
    const onVisible = () => { if (document.visibilityState === "visible") revive(); };
    const onPageHide = () => { clearTimeout(timer); ws && ws.close(); };

    window.addEventListener("pageshow", onPageShow);
    window.addEventListener("pagehide", onPageHide);
    document.addEventListener("visibilitychange", onVisible);

    return () => {
      stopped = true;
      clearTimeout(timer);
      ws && ws.close();
      window.removeEventListener("pageshow", onPageShow);
      window.removeEventListener("pagehide", onPageHide);
      document.removeEventListener("visibilitychange", onVisible);
    };
  }, [matchId]);
}