import type { StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";

type Key = "window" | "sink1" | "tok1";
interface Book {
  row: number;
  log_ppl: Record<Key, number>;
  R: number;
  show: { log_ppl: Record<Key, string>; R: string; tok1_minus_sink1: string; window_minus_sink1: string; window_minus_tok1: string; attn_token0: string; attn_tokens1_3: string };
}
const NAMES: Record<Key, string> = { window: "Window only", sink1: "Token 0 kept", tok1: "Token 1 kept" };
const NS = "http://www.w3.org/2000/svg";

function shownDiff(b: Book, a: Key, c: Key): string {
  if (a === "tok1" && c === "sink1") return b.show.tok1_minus_sink1;
  if (a === "window" && c === "sink1") return b.show.window_minus_sink1;
  return b.show.window_minus_tok1;
}

function svgEl(name: string, attrs: Record<string, string | number>): SVGElement {
  const n = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  return n;
}

function drawChart(host: HTMLElement, books: Book[], selected: number): void {
  const W = 640, rowH = 30, top = 28, left = 64, right = 24, H = top + books.length * rowH + 28;
  const lo = 2.5, hi = 4.5;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Dot chart of log perplexity for rows 2 to 9 under three cache policies; the selected book is highlighted." });
  for (let t = lo; t <= hi + 1e-9; t += 0.5) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: top - 8, y2: H - 24, class: "grid" }));
    const lab = svgEl("text", { x: x(t), y: H - 8, class: "tick", "text-anchor": "middle" });
    lab.textContent = t.toFixed(1);
    svg.append(lab);
  }
  const axis = svgEl("text", { x: W - right, y: 14, class: "tick", "text-anchor": "end" });
  axis.textContent = "log perplexity, lower is better";
  svg.append(axis);
  books.forEach((b, i) => {
    const y = top + i * rowH + rowH / 2;
    if (b.row === selected) svg.append(svgEl("rect", { x: 0, y: y - rowH / 2, width: W, height: rowH, class: "band" }));
    const lab = svgEl("text", { x: 8, y: y + 4, class: b.row === selected ? "rowlab sel" : "rowlab" });
    lab.textContent = `row ${b.row}`;
    svg.append(lab);
    svg.append(svgEl("line", { x1: x(b.log_ppl.tok1), x2: x(b.log_ppl.window), y1: y, y2: y, class: "span" }));
    (["window", "sink1", "tok1"] as Key[]).forEach((k) => svg.append(svgEl("circle", { cx: x(b.log_ppl[k]), cy: y, r: k === "tok1" ? 4 : 5.5, class: `dot d-${k}` })));
  });
  host.replaceChildren(svg);
}

export function mountInspector(data: StudyData, prefKey: string): void {
  const books = data.books as Book[];
  const prefs = readPrefs(prefKey, { row: 7, cmp: "tok1:sink1" });
  const select = document.querySelector<HTMLSelectElement>("#book")!;
  select.replaceChildren(...books.map((b) => new Option(`PG19 test row ${b.row}`, String(b.row))));
  const valid = books.some((b) => b.row === Number(prefs.row));
  select.value = String(valid ? prefs.row : books[0].row);
  const radios = [...document.querySelectorAll<HTMLInputElement>("input[name=cmp]")];
  const savedCmp = radios.find((r) => r.value === prefs.cmp);
  if (savedCmp) savedCmp.checked = true;

  const current = () => {
    const b = books.find((x) => x.row === Number(select.value))!;
    const [a, c] = (radios.find((r) => r.checked)?.value ?? "tok1:sink1").split(":") as [Key, Key];
    return { b, a, c };
  };

  const render = () => {
    const { b, a, c } = current();
    writePrefs(prefKey, { row: b.row, cmp: `${a}:${c}` });
    document.querySelector("#verdict")!.textContent = `Row ${b.row}: ${NAMES[a]} minus ${NAMES[c].toLowerCase()} is ${shownDiff(b, a, c)} nats of log perplexity. R for this book is ${b.show.R}.`;
    const dl = document.querySelector("#evidence")!;
    const rows: [string, string][] = [
      ["Window only", b.show.log_ppl.window],
      ["Token 0 kept", b.show.log_ppl.sink1],
      ["Token 1 kept", b.show.log_ppl.tok1],
      ["R", b.show.R],
      ["Attention to token 0", b.show.attn_token0],
      ["Attention to tokens 1 to 3", b.show.attn_tokens1_3],
    ];
    dl.replaceChildren(...rows.flatMap(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; return [dt, dd]; }));
    drawChart(document.querySelector("#chart")!, books, b.row);
  };

  select.addEventListener("change", render);
  radios.forEach((r) => r.addEventListener("change", render));
  document.querySelector("#export")!.addEventListener("click", () => {
    const { b, a, c } = current();
    downloadJson(`book-card-row-${b.row}.json`, {
      row: b.row,
      compare: [a, c],
      log_ppl: b.log_ppl,
      difference_nats: b.log_ppl[a] - b.log_ppl[c],
      R: b.R,
      setting: "Pythia-160m, 128-entry KV cache, PG19 test, predictions 129 to 2047, actual local execution",
    }, data, ["C2", "C18", "C19"]);
  });
  render();
}
