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
  const topicSet = new Set(state.manifest.map(topicKey));
  const topics = [...topicSet].sort();
  state.filters.topics = new Set([...state.filters.topics].filter((topic) => topicSet.has(topic)));
  const container = $("topicFilters");
  container.innerHTML = "";
  for (const topic of topics) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.value = topic;
    input.checked = state.filters.topics.has(topic);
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
  updateAfterDarkMode();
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
  bindControls();
  init().catch((error) => {
    $("jokeTitle").textContent = "Reader failed to load";
    $("jokeBody").textContent = error.message;
  });
});

function setMode(mode) {
  const app = $("app");
  app.classList.toggle("mode-read", mode === "read");
  app.classList.toggle("mode-filter", mode === "filter");
  const labels = $("modeToggle").querySelectorAll("span");
  labels[0].classList.toggle("is-active", mode === "read");
  labels[1].classList.toggle("is-active", mode === "filter");
}

function toggleMode() {
  const isFilter = $("app").classList.contains("mode-filter");
  setMode(isFilter ? "read" : "filter");
}

function stepCallouts() {
  if (!state.current || state.current.callouts.length === 0) return;
  const total = state.current.callouts.length;
  if (state.expandedCallouts.size < total) {
    for (let index = 0; index < total; index += 1) {
      if (!state.expandedCallouts.has(index)) {
        state.expandedCallouts.add(index);
        break;
      }
    }
  } else {
    for (let index = total - 1; index >= 0; index -= 1) {
      if (state.expandedCallouts.has(index)) {
        state.expandedCallouts.delete(index);
        break;
      }
    }
  }
  renderCallouts(state.current);
}

function toggleAllCallouts() {
  if (!state.current) return;
  const total = state.current.callouts.length;
  if (state.expandedCallouts.size === total) {
    state.expandedCallouts.clear();
  } else {
    state.expandedCallouts = new Set(state.current.callouts.map((_, index) => index));
  }
  renderCallouts(state.current);
}

function openHelp() {
  const dialog = $("helpDialog");
  if (typeof dialog.showModal === "function") dialog.showModal();
}

function closeHelp() {
  $("helpDialog").close();
}

function handleKeydown(event) {
  const tag = event.target.tagName;
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
  if (event.key === "ArrowRight") {
    event.preventDefault();
    showNext();
  } else if (event.key === "ArrowLeft") {
    event.preventDefault();
    showPrevious();
  } else if (event.key === "ArrowDown") {
    event.preventDefault();
    setRead(true);
  } else if (event.key === "ArrowUp") {
    event.preventDefault();
    setRead(false);
  } else if (event.key === " " || event.key === "Enter") {
    event.preventDefault();
    stepCallouts();
  } else if (event.key.toLowerCase() === "a") {
    event.preventDefault();
    toggleAllCallouts();
  } else if (event.key.toLowerCase() === "f") {
    event.preventDefault();
    toggleMode();
  } else if (event.key.toLowerCase() === "r") {
    event.preventDefault();
    rebuildQueue();
    showNext();
  } else if (event.key === "/") {
    event.preventDefault();
    openHelp();
  }
}

function bindControls() {
  $("modeToggle").addEventListener("click", toggleMode);
  $("prevButton").addEventListener("click", showPrevious);
  $("nextButton").addEventListener("click", showNext);
  $("readButton").addEventListener("click", () => setRead(true));
  $("unreadButton").addEventListener("click", () => setRead(false));
  $("shuffleButton").addEventListener("click", () => {
    rebuildQueue();
    showNext();
  });
  $("regenerateButton").addEventListener("click", async () => {
    const manifest = await api("/api/manifest/regenerate", {method: "POST"});
    state.manifest = manifest.jokes;
    buildTopicFilters();
    rebuildQueue();
    showNext();
  });
  $("allCalloutsButton").addEventListener("click", toggleAllCallouts);
  $("helpButton").addEventListener("click", openHelp);
  $("closeHelpButton").addEventListener("click", closeHelp);
  document.addEventListener("keydown", handleKeydown);
  document.querySelectorAll("input[name='readFilter']").forEach((input) => {
    input.addEventListener("change", () => {
      state.filters.readState = input.value;
      rebuildQueue();
      showNext();
    });
  });
  $("afterDarkOnly").addEventListener("change", (event) => {
    state.filters.afterDarkOnly = event.target.checked;
    rebuildQueue();
    showNext();
  });
  $("mixAfterDark").addEventListener("change", (event) => {
    state.filters.mixAfterDark = event.target.checked;
    rebuildQueue();
    showNext();
  });
}

function updateAfterDarkMode() {
  $("app").classList.toggle("after-dark-active", state.filters.afterDarkOnly || state.filters.mixAfterDark);
}
