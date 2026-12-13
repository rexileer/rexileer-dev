// Fixed sample data. No requests, personal data, booking, or persistence.
export const SAMPLE = Object.freeze({
  priorEnds: 660, inbound: 30, opens: 660, closes: 840,
  duration: 90, nextStarts: 900, outbound: 45,
});
export const SLOTS = Object.freeze([660, 720, 795]);
export const SHORT_WINDOW = Object.freeze({ ...SAMPLE, closes: 765 });

export function validStartWindow(sample = SAMPLE) {
  const first = Math.max(sample.priorEnds + sample.inbound, sample.opens);
  const last = Math.min(sample.closes - sample.duration, sample.nextStarts - sample.outbound - sample.duration);
  return { first, last, possible: first <= last };
}

export function checkSlot(start, sample = SAMPLE) {
  if (!Number.isInteger(start) || start < 0 || start >= 1440) return null;
  const earliest = sample.priorEnds + sample.inbound;
  const end = start + sample.duration;
  const nextArrival = end + sample.outbound;
  const reserve = sample.nextStarts - nextArrival;
  const issues = [];
  if (start < earliest) issues.push("travel-in");
  if (start < sample.opens) issues.push("opens");
  if (end > sample.closes) issues.push("closes");
  if (reserve < 0) issues.push("travel-out");
  return { start, end, earliest, nextArrival, reserve, issues, ok: issues.length === 0 };
}

export function nearestSlot(start, sample = SAMPLE, slots = SLOTS) {
  if (!Number.isInteger(start)) return null;
  return slots.filter((value) => checkSlot(value, sample)?.ok)
    .sort((a, b) => Math.abs(a - start) - Math.abs(b - start) || a - b)[0] ?? null;
}

const clock = (mins) =>
  String(Math.floor(mins / 60)).padStart(2, "0") + ":" + String(mins % 60).padStart(2, "0");
const minutes = (n) => n < 60 ? n + " мин" : Math.floor(n / 60) + " ч" + (n % 60 ? " " + n % 60 + " мин" : "");

export function mountDispatch(root) {
  const get = (name) => root.querySelector("#" + name);
  const fieldset = root.querySelector("[data-dispatch-choices]");
  const choices = [...fieldset.querySelectorAll('input[name="start"]')];
  const offer = get("try");
  const reset = get("reset");
  const narrow = get("short-window");
  let sample = SAMPLE;
  let startTime = SLOTS[0];
  const x = (t) => 46 + (Math.max(660, Math.min(t, 945)) - 660) * 554 / 285;
  const reasons = {
    "travel-in": (r) => `Бригада освободится в ${clock(sample.priorEnds)} и с учётом дороги приедет только в ${clock(r.earliest)}.`,
    opens: () => `Окно визита начинается в ${clock(sample.opens)}.`,
    closes: (r) => `Визит закончится на ${minutes(r.end - sample.closes)} позже окончания окна в ${clock(sample.closes)}.`,
    "travel-out": (r) => `К следующему выезду бригада приедет в ${clock(r.nextArrival)} с опозданием на ${minutes(-r.reserve)}.`,
  };
  function setBar(name, start, end) {
    const bar = get(name);
    bar.setAttribute("x", x(start).toFixed(2));
    bar.setAttribute("width", (x(end) - x(start)).toFixed(2));
  }
  function render(start) {
    const result = checkSlot(start, sample);
    if (!result) return;
    get("result").dataset.state = get("board").dataset.state = result.ok ? "ok" : "blocked";
    get("verdict").textContent = clock(result.start) + (result.ok ? " подходит" : " не подходит");
    get("window").textContent = "Визит: " + clock(result.start) + "–" + clock(result.end);
    const arrival = get("arrival");
    arrival.hidden = !result.ok;
    arrival.textContent = result.ok ? "К следующему выезду бригада приедет в " + clock(result.nextArrival) + "." : "";
    const lines = result.ok ? [result.reserve
      ? `До следующего выезда останется ${minutes(result.reserve)}.`
      : "Бригада успеет к следующему выезду ровно к началу."] : result.issues.map((code) => reasons[code](result));
    get("reasons").replaceChildren(...lines.map((line) => {
      const item = root.ownerDocument.createElement("li");
      item.textContent = line;
      return item;
    }));
    const { first, last, possible } = validStartWindow(sample);
    get("feasible").textContent = possible
      ? first === last
        ? `С учётом всех условий начать можно ровно в ${clock(first)}.`
        : `С учётом всех условий можно начать с ${clock(first)} до ${clock(last)}.`
      : `Подходящего времени нет: начать можно не раньше ${clock(first)}, а нужно не позже ${clock(last)}.`;
    const suggestion = nearestSlot(start, sample);
    offer.hidden = result.ok || suggestion === null;
    offer.textContent = suggestion === null ? "" : "Выбрать " + clock(suggestion);
    offer.dataset.start = suggestion ?? "";
    setBar("customer", sample.opens, sample.closes);
    setBar("inbound", sample.priorEnds, result.earliest);
    setBar("visit", result.start, result.end);
    setBar("outbound", result.end, result.nextArrival);
    get("arrival-point").setAttribute("cx", x(result.nextArrival).toFixed(2));
    reset.disabled = start === SLOTS[0];
  }
  function select(start, moveFocus = false) {
    const option = choices.find((choice) => Number(choice.value) === start);
    if (!option) return;
    option.checked = true;
    startTime = start;
    // Focus before hiding the invoking button so keyboard users stay in the flow.
    if (moveFocus) option.focus();
    render(start);
  }
  for (const option of choices) {
    option.addEventListener("change", () => { if (option.checked) select(Number(option.value)); });
  }
  offer.addEventListener("click", () => select(Number(offer.dataset.start), true));
  reset.addEventListener("click", () => select(SLOTS[0], true));
  narrow.addEventListener("change", () => {
    sample = narrow.checked ? SHORT_WINDOW : SAMPLE;
    get("customer-window").textContent = clock(sample.opens) + "–" + clock(sample.closes);
    render(startTime);
  });
  narrow.checked = false;
  get("scenario").hidden = false;
  fieldset.disabled = false;
  select(SLOTS[0]);
}

if (typeof document !== "undefined") {
  const demo = document.querySelector("[data-dispatch-demo]");
  if (demo) mountDispatch(demo);
}
