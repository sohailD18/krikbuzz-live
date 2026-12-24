const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
export const WS = import.meta.env.VITE_WS_URL || "ws://localhost:8000";

export function getToken() {
  try { return localStorage.getItem("kb_token"); } catch { return null; }
}
export function setSession(token, user) {
  try {
    if (token) { localStorage.setItem("kb_token", token); localStorage.setItem("kb_user", JSON.stringify(user)); }
    else { localStorage.removeItem("kb_token"); localStorage.removeItem("kb_user"); }
  } catch { /* storage blocked */ }
}
export function getUser() {
  try { return JSON.parse(localStorage.getItem("kb_user")); } catch { return null; }
}

export async function api(path, { method = "GET", body } = {}) {
  const headers = { "Content-Type": "application/json" };
  const t = getToken();
  if (t) headers.Authorization = `Bearer ${t}`;
  let res;
  try {
    res = await fetch(API + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
  } catch {
    throw new Error("Cannot reach the server. Check your connection.");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
      if (res.status === 401 && getToken()) { setSession(null); window.location.reload(); }
    const msg = data.detail
      || Object.values(data).flat().join(" ")
      || `Request failed (${res.status})`;
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }
  return data;
}