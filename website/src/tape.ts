import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

// Schematic cache tape: STREAM tokens of text, a pinned start slot and a WINDOW of recent tokens.
const STREAM = 48;
const WINDOW = 14;
const STEPS = 8;
const NS = "http://www.w3.org/2000/svg";
type Pin = "none" | "0" | "1";

function el(name: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

export function mountTape(prefKey: string): void {
  const host = document.querySelector<HTMLElement>("#tape")!;
  const state = readPrefs(prefKey, { pin: "0" as Pin });
  let pin: Pin = (["none", "0", "1"] as const).includes(state.pin as Pin) ? (state.pin as Pin) : "0";
  let step = 0;
  const cell = 12, gap = 2, w = STREAM * (cell + gap);
  const svg = el("svg", { viewBox: `0 0 ${w} 56`, role: "img", "aria-labelledby": "tape-title" });
  const title = el("title", { id: "tape-title" });
  svg.append(title);
  const stream = el("g", {});
  svg.append(stream);
  host.append(svg);

  const draw = () => {
    const head = Math.round(WINDOW + 4 + (step * (STREAM - WINDOW - 4)) / (STEPS - 1));
    stream.replaceChildren();
    for (let i = 0; i < STREAM; i++) {
      const inWindow = i < head && i >= head - WINDOW;
      const pinned = pin !== "none" && i === Number(pin);
      const evicted = i < head && !inWindow && !pinned;
      const cls = pinned ? `slot pinned pin-${pin}` : inWindow ? "slot window" : evicted ? "slot evicted" : "slot future";
      stream.append(el("rect", { x: i * (cell + gap), y: 20, width: cell, height: 32, rx: 2, class: cls }));
    }
    const what = pin === "none" ? "no start token is kept" : `token ${pin} is pinned`;
    title.textContent = `Cache schematic, step ${step + 1} of ${STEPS}: ${what}, and the window holds the most recent tokens.`;
    document.querySelectorAll<HTMLButtonElement>("[data-pin]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.pin === pin)));
  };

  const stateText = document.querySelector<HTMLElement>("#playstate")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const playback = new Playback(STEPS, 500, (i) => { step = i; draw(); }, (s) => {
    stateText.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : "Play";
  });
  playBtn.addEventListener("click", () => (playBtn.textContent === "Pause" ? playback.pause() : playback.play()));
  document.querySelector("#reset")!.addEventListener("click", () => playback.reset());
  document.querySelectorAll<HTMLButtonElement>("[data-pin]").forEach((b) => b.addEventListener("click", () => {
    pin = b.dataset.pin as Pin;
    writePrefs(prefKey, { pin });
    draw();
  }));

  const applyMotion = () => {
    const reduced = reducedMotion.matches;
    playBtn.hidden = reduced;
    document.querySelector<HTMLElement>("#reset")!.hidden = reduced;
    stateText.hidden = reduced;
    if (reduced) { playback.pause(); playback.jump(STEPS - 1); }
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
  draw();
}
