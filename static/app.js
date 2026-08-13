const state = {
  token: localStorage.getItem("token") || null,
  role: localStorage.getItem("role") || null,
  username: localStorage.getItem("username") || null,
  sessionId: null,
};

const $ = (id) => document.getElementById(id);

function authHeaders() {
  return { Authorization: `Bearer ${state.token}` };
}

async function api(path, options = {}) {
  const res = await fetch(path, options);
  let body = null;
  try { body = await res.json(); } catch (_) { /* no body */ }
  if (!res.ok) {
    const detail = body && body.detail ? formatDetail(body.detail) : `Request failed (${res.status})`;
    throw new Error(detail);
  }
  return body;
}

function formatDetail(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((d) => d.msg || JSON.stringify(d)).join("; ");
  return JSON.stringify(detail);
}

// ---------- View switching ----------

function render() {
  const loggedIn = !!state.token;
  $("auth-view").classList.toggle("hidden", loggedIn);
  $("player-view").classList.toggle("hidden", !loggedIn);
  $("admin-view").classList.toggle("hidden", !loggedIn || state.role !== "ADMIN");

  $("who").innerHTML = loggedIn
    ? `${state.username} (${state.role}) <button id="logout-btn">Log out</button>`
    : "";
  if (loggedIn) $("logout-btn").addEventListener("click", logout);

  if (loggedIn && state.role === "ADMIN") loadUserList();
}

function logout() {
  state.token = null;
  state.role = null;
  state.username = null;
  state.sessionId = null;
  localStorage.removeItem("token");
  localStorage.removeItem("role");
  localStorage.removeItem("username");
  $("board").innerHTML = "";
  $("guess-form").classList.add("hidden");
  render();
}

// ---------- Auth tabs ----------

$("tab-login").addEventListener("click", () => switchTab("login"));
$("tab-register").addEventListener("click", () => switchTab("register"));

function switchTab(which) {
  $("tab-login").classList.toggle("active", which === "login");
  $("tab-register").classList.toggle("active", which === "register");
  $("login-form").classList.toggle("hidden", which !== "login");
  $("register-form").classList.toggle("hidden", which !== "register");
}

// ---------- Register ----------

$("register-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("register-error").textContent = "";
  $("register-success").textContent = "";
  try {
    await api("/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username: $("register-username").value,
        password: $("register-password").value,
      }),
    });
    $("register-success").textContent = "Registered! You can log in now.";
    $("register-form").reset();
    switchTab("login");
  } catch (err) {
    $("register-error").textContent = err.message;
  }
});

// ---------- Login ----------

$("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("login-error").textContent = "";
  try {
    const form = new URLSearchParams();
    form.set("username", $("login-username").value);
    form.set("password", $("login-password").value);
    const data = await api("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
    state.token = data.access_token;
    state.role = data.role;
    state.username = data.username;
    localStorage.setItem("token", state.token);
    localStorage.setItem("role", state.role);
    localStorage.setItem("username", state.username);
    $("login-form").reset();
    render();
  } catch (err) {
    $("login-error").textContent = err.message;
  }
});

// ---------- Gameplay ----------

$("start-game-btn").addEventListener("click", async () => {
  $("game-error").textContent = "";
  try {
    const data = await api("/game/start", { method: "POST", headers: authHeaders() });
    state.sessionId = data.session_id;
    drawBoard(data);
    $("guess-form").classList.remove("hidden");
  } catch (err) {
    $("game-error").textContent = err.message;
  }
});

$("guess-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("game-error").textContent = "";
  const guess = $("guess-input").value.trim().toUpperCase();
  if (guess.length !== 5) {
    $("game-error").textContent = "Enter a 5-letter word.";
    return;
  }
  try {
    const data = await api(`/game/${state.sessionId}/guess`, {
      method: "POST",
      headers: { ...authHeaders(), "Content-Type": "application/json" },
      body: JSON.stringify({ guess }),
    });
    $("guess-input").value = "";
    drawBoard(data);
    if (data.status === "WON") {
      $("guess-form").classList.add("hidden");
      showModal("win");
    } else if (data.status === "LOST") {
      $("guess-form").classList.add("hidden");
      showModal("lose", data.guesses.length ? "" : "");
    }
  } catch (err) {
    $("game-error").textContent = err.message;
  }
});

function drawBoard(gameState) {
  const board = $("board");
  board.innerHTML = "";
  gameState.guesses.forEach((g) => {
    const row = document.createElement("div");
    row.className = "guess-row";
    for (let i = 0; i < 5; i++) {
      const tile = document.createElement("div");
      tile.className = `tile ${g.feedback[i]}`;
      tile.textContent = g.guess_word[i];
      row.appendChild(tile);
    }
    board.appendChild(row);
  });
  const remaining = gameState.max_guesses - gameState.guesses.length;
  $("attempts-left").textContent =
    gameState.status === "IN_PROGRESS" ? `Guesses left: ${remaining}` : "";
}

function showModal(kind) {
  const templateId = kind === "win" ? "win-modal-template" : "lose-modal-template";
  const template = $(templateId);
  const node = template.content.cloneNode(true);
  const modal = node.querySelector(".modal");
  document.body.appendChild(node);
  document.querySelector(".modal .modal-ok").addEventListener("click", () => {
    modal.remove();
  });
}

// ---------- Admin ----------

async function loadUserList() {
  try {
    const users = await api("/admin/users", { headers: authHeaders() });
    const select = $("user-select");
    select.innerHTML = users
      .map((u) => `<option value="${u.id}">${u.username}</option>`)
      .join("");
  } catch (err) {
    // Non-admins never reach here since the section is hidden.
  }
}

$("daily-report-btn").addEventListener("click", async () => {
  const date = $("daily-date").value;
  if (!date) return;
  try {
    const data = await api(`/admin/report/daily?report_date=${date}`, { headers: authHeaders() });
    $("daily-report-result").innerHTML = `
      <p><strong>${data.num_users}</strong> user(s) played on ${data.report_date}.</p>
      <p><strong>${data.correct_guesses}</strong> correct guess(es) that day.</p>`;
  } catch (err) {
    $("daily-report-result").textContent = err.message;
  }
});

$("user-report-btn").addEventListener("click", async () => {
  const userId = $("user-select").value;
  if (!userId) return;
  try {
    const rows = await api(`/admin/report/user/${userId}`, { headers: authHeaders() });
    const tbody = document.querySelector("#user-report-table tbody");
    tbody.innerHTML = rows
      .map((r) => `<tr><td>${r.game_date}</td><td>${r.words_tried}</td><td>${r.correct_guesses}</td></tr>`)
      .join("");
    $("user-report-table").classList.remove("hidden");
  } catch (err) {
    document.querySelector("#user-report-table tbody").innerHTML = "";
  }
});

render();
