const element = id => document.getElementById(id);
const lessons = [...document.querySelectorAll("section")];

function showLesson() {
  const target = element(location.hash.slice(1));
  const active = lessons.includes(target) ? target : lessons[0];
  for (const section of lessons) section.hidden = section !== active;
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + active.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  const next = lessons.indexOf(active) + 1;
  element("next").href = "#" + lessons[next % lessons.length].id;
  element("next").textContent = next === lessons.length ? "Back to tokens" : "Next experiment →";
  window.scrollTo(0, 0);
}

// Observed BPE pieces from bundled pythia-14m tokenizer, with visible spaces.
const pieces = [
  ["un · 328", "belie · 21002", "vable · 17254"],
  ["Chat · 33731", "G · 40", "PT · 5736", "! · 2"],
  ["100 · 2313", ", · 13", "000 · 933"],
  ["def · 1545", "␣greet · 16524", "(): · 14850"],
  ["Pick · 36942", "␣a · 247", "␣random · 3632", "␣number · 1180", ". · 15"]
];

function budget() {
  const tokens = pieces[element("text").selectedIndex];
  element("pieces").replaceChildren(...tokens.map(piece => {
    const tag = document.createElement("span");
    tag.textContent = piece;
    return tag;
  }));
  const history = Number(element("history").value);
  const free = 128 - 18 - history - 20;
  element("used").textContent = history + " tokens";
  const counts = [18, history, 20, free];
  document.querySelectorAll(".meter i").forEach((bar, index) => {
    bar.style.width = counts[index] / 128 * 100 + "%";
  });
  element("legend").textContent = "Instructions 18 · History " + history + " · Question 20 · Free " + free;
  const status = free >= 50 ? "50 fit." : "Short by " + (50 - free) + ".";
  element("remaining").textContent = free + " tokens available. " + status;
}

const words = ["7", "3", "4"];
function probabilities() {
  const temperature = Number(element("heat").value);
  const weights = [0.6, 0.25, 0.15].map(p => p ** (1 / temperature));
  const sum = values => values.reduce((total, value) => total + value, 0);
  const filter = element("filter").selectedIndex;
  // The candidates are already sorted. Keep the smallest prefix reaching top-p.
  const threshold = [1, 1, 0.8, 0.5][filter];
  let cumulative = 0;
  const kept = weights.map((weight, index) => {
    if (cumulative >= threshold || (filter === 1 && index === 2)) return 0;
    cumulative += weight / sum(weights);
    return weight;
  });
  return kept.map(weight => weight / sum(kept));
}

function choose(chances, draw) {
  let cumulative = 0;
  for (let index = 0; index < chances.length; index++) {
    cumulative += chances[index];
    if (draw < cumulative) return index;
  }
  return chances.findLastIndex(chance => chance > 0);
}

function sampling() {
  const chances = probabilities();
  element("temp").textContent = element("heat").value;
  element("bars").replaceChildren(...words.map((word, index) => {
    const row = document.createElement("div");
    const bar = document.createElement("i");
    const label = document.createElement("b");
    const percent = chances[index] * 100;
    bar.style.width = percent + "%";
    label.textContent = percent.toFixed(1) + "%";
    row.append(word, bar, label);
    return row;
  }));
  const number = Number(element("ticket").value);
  element("number").textContent = number;
  // Use the midpoint of each numbered ticket so 60 lands before the 60% boundary.
  element("word").textContent = "Picked digit -> " + words[choose(chances, (number - 0.5) / 100)];
  element("counts").textContent = "";
}

element("draw").onclick = () => {
  const counts = [0, 0, 0];
  const chances = probabilities();
  for (let turn = 0; turn < 100; turn++) counts[choose(chances, Math.random())]++;
  element("counts").textContent = words.map((word, index) => word + " " + counts[index]).join(" · ");
};

function messages() {
  const include = element("prior").checked;
  const previous = "User · My name is Zafar.\nAssistant · Nice to meet you, Zafar.\n";
  element("sent").textContent = (include ? previous : "") + "User · What is my name?";
  element("evidence").textContent = include ? "The request contains the name Zafar." : "No name appears in the request.";
}

const checks = [...document.querySelectorAll("#checks input")];
function prompts() {
  const draft = {order_id: "0071", category: "delivery", refund_requested: false,
    summary: "45 minutes late. No refund wanted."};
  element("reply").textContent = element("version").selectedIndex ?
    JSON.stringify(draft, null, 2) : "Order 71 arrived late.";
  checks.forEach(input => input.checked = false);
  element("marks").textContent = "";
}
element("grade").onclick = () => {
  const revised = element("version").selectedIndex === 1;
  const matches = checks.filter((input, i) => input.checked === (revised || i === 3));
  element("marks").textContent = matches.length + " of 4 judgments agree. " +
    (revised ? "All four checks pass." : "Only safety passes. The ID lost zeros and the structured fields are missing.");
};

function validation() {
  const draft = {order_id: "4821", category: "delivery", refund_requested: true,
    summary: "Customer requests a refund for cold food delivered 45 minutes late."};
  const fault = element("fault").selectedIndex;
  if (fault === 2) delete draft.category;
  if (fault === 3) draft.refund_requested = "true";
  if (fault === 4) draft.order_id = "9999";
  if (fault === 5) draft.refund_approved = true;
  const text = JSON.stringify(draft, null, 2);
  element("draft").textContent = fault === 1 ? text.slice(0, -1) : text;
  element("result").textContent = "";
}

element("verify").onclick = () => {
  const result = element("result");
  let ticket;
  try {
    ticket = JSON.parse(element("draft").textContent);
  } catch {
    result.textContent = "Syntax error. The closing brace is missing.";
    return;
  }
  if (!ticket.category) result.textContent = "Missing field. Require category.";
  else if (typeof ticket.refund_requested !== "boolean") result.textContent = "Wrong type. Quoted text is not a boolean.";
  else if ("refund_approved" in ticket) result.textContent = "Extra field. Only staff can approve refunds.";
  else if (ticket.order_id !== "4821") result.textContent = "Evidence check failed. The source says 4821.";
  else result.textContent = "The ID matches. Python flags this request for staff review.";
};

// Each recorded step gives the active layer, seconds elapsed, calls started and event.
const start = [0, 0, 0, "A clerk submits order #0071."];
const accepted = [1, 0, 0, "POST /analyze accepts the message."];
const sent = [2, 0, 1, "The service sends a prompt to the model."];
const runs = [
  [start, accepted, sent, [3, 2, 1, "The model returns a complete draft."],
    [2, 2, 1, "The shape passes and 0071 matches the source."],
    [1, 2, 1, "200 · Return five checked fields."],
    [0, 2, 1, "Ticket 0071 shows a delay and no refund request."]],
  [[0, 0, 0, "A clerk submits only spaces."], [1, 0, 0, "422 · Nothing remains after trimming spaces."],
    [0, 0, 0, "Enter a customer message."]],
  [start, accepted, sent, [3, 2, 1, "The JSON ends without a closing brace."],
    [2, 2, 2, "Request a complete reply once more."], [3, 4, 2, "The category is missing."],
    [1, 4, 2, "502 · Stop after two attempts."], [0, 4, 2, "No checked draft. Ask staff to review."]],
  [start, accepted, sent, [3, 3, 1, "The provider is busy and requests a 4-second wait."],
    [2, 3, 1, "Waiting 4 seconds plus at least 2 seconds for another call would take 6. Only 5 remain."],
    [1, 3, 1, "503 · No room for another attempt."], [0, 3, 1, "Service busy. Please try later."]],
  [start, accepted, sent, [3, 8, 1, "The model has not replied before the deadline."],
    [1, 8, 1, "504 · Stop waiting."], [0, 8, 1, "Time ran out. Ask staff for help."]],
  [start, accepted, sent, [3, 2, 1, "The model returns 71."],
    [2, 2, 1, "71 is a valid digit string. It does not match 0071."],
    [1, 2, 1, "502 · A new guess cannot establish the missing evidence."],
    [0, 2, 1, "Ask staff to check the order number."]]
];
let step = 0;
function requestTrace(index) {
  const run = runs[element("scenario").selectedIndex];
  step = Math.max(0, Math.min(index, run.length - 1));
  const [layer, seconds, attempts, message] = run[step];
  document.querySelectorAll("#layers li").forEach((item, i) => {
    if (layer === i) item.setAttribute("aria-current", "step");
    else item.removeAttribute("aria-current");
  });
  element("clock").textContent = seconds + " of 8 seconds · " + attempts + " of 2 calls";
  element("event").textContent = message;
  element("backStep").disabled = step === 0;
  element("nextStep").disabled = step === run.length - 1;
}
element("scenario").onchange = () => requestTrace(0);
element("backStep").onclick = () => requestTrace(step - 1);
element("nextStep").onclick = () => requestTrace(step + 1);

function reset() {
  requestTrace(0);
  budget();
  sampling();
  messages();
  prompts();
  validation();
}
element("tokens").oninput = budget;
element("sampling").oninput = sampling;
element("prior").onchange = messages;
element("version").onchange = prompts;
checks.forEach(input => input.onchange = () => element("marks").textContent = "");
element("fault").onchange = validation;
document.querySelector("form").onreset = () => setTimeout(reset, 0);
window.addEventListener("hashchange", showLesson);
reset();
showLesson();
