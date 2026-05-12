const state = {
  manifest: [],
  readState: {},
  current: null,
  queue: [],
  history: [],
  filters: {
    readState: "unread",
    topics: new Set(),
    afterDarkOnly: false,
    mixAfterDark: false
  },
  expandedCallouts: new Set(),
  autoReadTimer: null
};

const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: {"Content-Type": "application/json"},
    ...options
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || `Request failed: ${response.status}`);
  }
  return payload;
}

function isRead(joke) {
  return Boolean(state.readState[joke.id]?.read);
}

function topicKey(joke) {
  return joke.topic_path.join(" / ");
}

function buildTopicFilters() {
  const topics = [...new Set(state.manifest.map(topicKey))].sort();
  const container = $("topicFilters");
  container.innerHTML = "";
  for (const topic of topics) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.value = topic;
    input.addEventListener("change", () => {
      if (input.checked) state.filters.topics.add(topic);
      else state.filters.topics.delete(topic);
      rebuildQueue();
      showNext();
    });
    label.append(input, ` ${topic}`);
    container.append(label);
  }
}

function matchesFilters(joke) {
  if (state.filters.afterDarkOnly && !joke.after_dark) return false;
  if (!state.filters.mixAfterDark && !state.filters.afterDarkOnly && joke.after_dark) return false;
  if (state.filters.topics.size && !state.filters.topics.has(topicKey(joke))) return false;
  if (state.filters.readState === "unread" && isRead(joke)) return false;
  if (state.filters.readState === "read" && !isRead(joke)) return false;
  return true;
}

function shuffle(items) {
  const copy = [...items];
  for (let index = copy.length - 1; index > 0; index -= 1) {
    const other = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[other]] = [copy[other], copy[index]];
  }
  return copy;
}

function rebuildQueue() {
  state.queue = shuffle(state.manifest.filter(matchesFilters));
  $("queueStats").textContent = `${state.queue.length} matching jokes`;
}

function renderCallouts(joke) {
  const container = $("callouts");
  container.innerHTML = "";
  joke.callouts.forEach((callout, index) => {
    const item = document.createElement("details");
    item.className = "callout";
    item.open = state.expandedCallouts.has(index);
    item.addEventListener("toggle", () => {
      if (item.open) state.expandedCallouts.add(index);
      else state.expandedCallouts.delete(index);
      updateAllCalloutsButton();
    });
    const summary = document.createElement("summary");
    summary.textContent = callout.title;
    const body = document.createElement("p");
    body.textContent = callout.body;
    item.append(summary, body);
    container.append(item);
  });
  updateAllCalloutsButton();
}

function updateAllCalloutsButton() {
  if (!state.current) return;
  const allOpen = state.current.callouts.length > 0 && state.expandedCallouts.size === state.current.callouts.length;
  $("allCalloutsButton").textContent = allOpen ? "Collapse all" : "Expand all";
}

function renderCurrent() {
  if (!state.current) {
    $("jokeTitle").textContent = "No jokes match these filters";
    $("jokeBody").textContent = "Open Filters and loosen the selected range.";
    $("callouts").innerHTML = "";
    $("statusLine").textContent = "";
    return;
  }
  $("jokeTitle").textContent = state.current.title;
  $("jokeBody").textContent = state.current.body;
  $("statusLine").textContent = isRead(state.current) ? "Read" : "Unread";
  renderCallouts(state.current);
  scheduleAutoRead();
}

function showNext() {
  if (state.current) state.history.push(state.current);
  state.current = state.queue.shift() || null;
  state.expandedCallouts.clear();
  renderCurrent();
  $("queueStats").textContent = `${state.queue.length} queued after current`;
}

function showPrevious() {
  const previous = state.history.pop();
  if (!previous) return;
  if (state.current) state.queue.unshift(state.current);
  state.current = previous;
  state.expandedCallouts.clear();
  renderCurrent();
}

async function setRead(read) {
  if (!state.current) return;
  state.readState = await api("/api/state", {
    method: "POST",
    body: JSON.stringify({id: state.current.id, read})
  });
  $("statusLine").textContent = read ? "Read" : "Unread";
}

function scheduleAutoRead() {
  clearTimeout(state.autoReadTimer);
  if (!state.current || isRead(state.current)) return;
  state.autoReadTimer = setTimeout(() => setRead(true), 2500);
}

async function init() {
  const manifest = await api("/api/manifest");
  state.manifest = manifest.jokes;
  state.readState = await api("/api/state");
  buildTopicFilters();
  rebuildQueue();
  showNext();
}

document.addEventListener("DOMContentLoaded", () => {
  init().catch((error) => {
    $("jokeTitle").textContent = "Reader failed to load";
    $("jokeBody").textContent = error.message;
  });
});
