export function scoreOf(balls) {
  if (!balls.length) return null;
  const inn = balls[balls.length - 1].innings;
  let runs = 0, wickets = 0, legal = 0;
  for (const b of balls) {
    if (b.innings !== inn) continue;
    runs += b.runs + b.extras;
    if (b.wicket) wickets++;
    if (b.isLegal) legal++;
  }
  return {
    innings: ((inn - 1) % 2) + 1, runs, wickets,
    overs: `${Math.floor(legal / 6)}.${legal % 6}`,
    runRate: legal ? (runs / (legal / 6)).toFixed(2) : "0.00",
  };
}
export const ballLabel = (b) =>
  b.wicket ? "W" : b.extraType === "wide" ? "Wd" : b.extraType === "noball" ? "Nb"
  : String(b.runs + b.extras);