const state = {
  topics: [],
  assets: [],
  mode: "projects",
  outputMode: "projects",
  projectStatus: { status: "idle", tasks: [], events: [] },
  assetStatus: { status: "idle", tasks: [], events: [] },
  statusTimer: null,
};

const $ = (selector) => document.querySelector(selector);

function setText(selector, value) {
  const node = $(selector);
  if (node) node.textContent = value;
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const contentType = response.headers.get("content-type") || "";
  if (!response.ok) {
    if (contentType.includes("application/json")) {
      const error = await response.json();
      throw new Error(error.error || response.statusText);
    }
    throw new Error(response.statusText);
  }
  if (contentType.includes("application/json")) return response.json();
  return response.text();
}

function statusClass(status) {
  if (status === "completed") return "completed";
  if (status === "running") return "running";
  if (status === "failed") return "failed";
  return "";
}

function activeStatus() {
  return state.mode === "assets" ? state.assetStatus : state.projectStatus;
}

function renderTasks() {
  const grid = $("#topic-grid");
  const data = activeStatus();
  const source = data.tasks?.length
    ? data.tasks
    : state.mode === "assets"
      ? state.assets.map((asset) => ({ name: asset.name, status: "pending", artifact_status: "pending" }))
      : state.topics.map((name) => ({
          name,
          status: "pending",
          database_status: "pending",
          backend_status: "pending",
        }));

  grid.innerHTML = source
    .map((task) => {
      const warnings = [
        ...(task.database_warnings || []),
        ...(task.backend_warnings || []),
        ...(task.warnings || []),
        ...(task.errors || []),
      ];
      const lines = state.mode === "assets"
        ? renderTaskLine("artifact.md", task.artifact_status || task.status)
        : `${renderTaskLine("database.sql", task.database_status)}${renderTaskLine("backend_core.md", task.backend_status)}`;
      return `
        <article class="topic-card ${statusClass(task.status)}">
          <p class="topic-name">${task.name}</p>
          ${lines}
          ${warnings.length ? `<p class="warning-line">${warnings.slice(0, 2).join(" / ")}</p>` : ""}
        </article>
      `;
    })
    .join("");
}

function renderTaskLine(label, status) {
  const cls = statusClass(status);
  return `
    <div class="task-row">
      <span class="pill ${cls}">${status || "pending"}</span>
      <div>
        <div class="mini-track"><div class="mini-fill ${cls}"></div></div>
        <small>${label}</small>
      </div>
    </div>
  `;
}

function renderEvents() {
  const log = $("#event-log");
  const events = activeStatus().events || [];
  log.innerHTML = events
    .slice()
    .reverse()
    .slice(0, 80)
    .map((event) => {
      const time = event.ts ? new Date(event.ts).toLocaleTimeString() : "--";
      const topic = event.topic ? `[${event.topic}] ` : "";
      return `
        <div class="log-line ${event.level}">
          <span>${time}</span>
          <span class="log-level">${event.level}</span>
          <span>${topic}${event.message}</span>
        </div>
      `;
    })
    .join("");
}

function renderRun() {
  const data = activeStatus();
  const totals = data.totals || { topics: state.mode === "assets" ? state.assets.length : state.topics.length, completed: 0, failed: 0, running: 0 };
  const status = data.status || "idle";
  const percent = totals.topics ? Math.round((totals.completed / totals.topics) * 100) : 0;

  setText("#queue-title", state.mode === "assets" ? "组件资产缓存线" : "十题并发生产线");
  setText("#run-status", status);
  setText("#run-completed", `${totals.completed} / ${totals.topics}`);
  setText("#run-failed", String(totals.failed));
  $("#progress-bar").style.width = `${percent}%`;

  const chip = $("#activity-chip");
  chip.textContent = totals.running > 0 ? `${totals.running} running` : status;
  chip.className = `status-chip ${status === "running" ? "running" : ""}`;

  $("#start-btn").disabled = state.projectStatus.status === "running";
  $("#stop-btn").disabled = state.projectStatus.status !== "running";
  $("#start-assets-btn").disabled = state.assetStatus.status === "running";
  $("#stop-assets-btn").disabled = state.assetStatus.status !== "running";

  $("#projects-view-btn").classList.toggle("active", state.mode === "projects");
  $("#assets-view-btn").classList.toggle("active", state.mode === "assets");
  $("#project-output-btn").classList.toggle("active", state.outputMode === "projects");
  $("#asset-output-btn").classList.toggle("active", state.outputMode === "assets");

  renderTasks();
  renderEvents();
}

async function loadConfig() {
  const config = await api("/api/config");
  setText("#cfg-model", config.model);
  setText("#cfg-base", config.base_url);
  setText("#cfg-concurrency", config.concurrency);
  setText("#cfg-key", config.has_api_key ? "ready" : "missing");
}

async function loadTopics() {
  const data = await api("/api/topics");
  state.topics = data.topics || [];
}

async function loadAssetSpecs() {
  const data = await api("/api/assets/specs");
  state.assets = data.assets || [];
}

async function loadStatus() {
  const [projectStatus, assetStatus] = await Promise.all([
    api("/api/status"),
    api("/api/assets/status"),
  ]);
  state.projectStatus = projectStatus;
  state.assetStatus = assetStatus;
  renderRun();
  if (projectStatus.status !== "running" && assetStatus.status !== "running") {
    loadOutputs();
  }
}

async function loadOutputs() {
  const path = state.outputMode === "assets" ? "/api/assets/outputs" : "/api/outputs";
  const data = await api(path);
  const list = $("#output-list");
  const outputs = data.outputs || [];
  if (!outputs.length) {
    list.innerHTML = `<div class="output-item"><div class="output-head">暂无输出</div></div>`;
    return;
  }
  list.innerHTML = outputs
    .map(
      (item) => `
        <div class="output-item">
          <div class="output-head">${item.dir_name}</div>
          ${item.files
            .map(
              (file) => `
                <button class="file-row" type="button" data-dir="${item.dir_name}" data-file="${file.name}">
                  <span>${file.name}</span>
                  <span>${formatSize(file.size)}</span>
                </button>
              `
            )
            .join("")}
        </div>
      `
    )
    .join("");
}

function formatSize(size) {
  if (size < 1024) return `${size} B`;
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
  return `${(size / 1024 / 1024).toFixed(1)} MB`;
}

async function startBatch() {
  try {
    state.mode = "projects";
    await api("/api/start", { method: "POST", body: JSON.stringify({}) });
    await loadStatus();
  } catch (error) {
    alert(error.message);
  }
}

async function startAssets() {
  try {
    state.mode = "assets";
    state.outputMode = "assets";
    await api("/api/assets/start", { method: "POST", body: JSON.stringify({}) });
    await loadStatus();
  } catch (error) {
    alert(error.message);
  }
}

async function stopBatch() {
  await api("/api/stop", { method: "POST", body: JSON.stringify({}) });
  await loadStatus();
}

async function stopAssets() {
  await api("/api/assets/stop", { method: "POST", body: JSON.stringify({}) });
  await loadStatus();
}

async function previewFile(dir, file) {
  const path = state.outputMode === "assets"
    ? `/api/assets/file?slug=${encodeURIComponent(dir)}&file=${encodeURIComponent(file)}`
    : `/api/file?topic=${encodeURIComponent(dir)}&file=${encodeURIComponent(file)}`;
  const content = await api(path);
  $("#preview-title").textContent = file;
  $("#preview-box").textContent = content;
}

function bindEvents() {
  $("#start-btn").addEventListener("click", startBatch);
  $("#start-assets-btn").addEventListener("click", startAssets);
  $("#stop-btn").addEventListener("click", stopBatch);
  $("#stop-assets-btn").addEventListener("click", stopAssets);
  $("#refresh-output-btn").addEventListener("click", loadOutputs);
  $("#projects-view-btn").addEventListener("click", () => {
    state.mode = "projects";
    renderRun();
  });
  $("#assets-view-btn").addEventListener("click", () => {
    state.mode = "assets";
    renderRun();
  });
  $("#project-output-btn").addEventListener("click", () => {
    state.outputMode = "projects";
    loadOutputs();
    renderRun();
  });
  $("#asset-output-btn").addEventListener("click", () => {
    state.outputMode = "assets";
    loadOutputs();
    renderRun();
  });
  $("#output-list").addEventListener("click", (event) => {
    const row = event.target.closest(".file-row");
    if (!row) return;
    previewFile(row.dataset.dir, row.dataset.file);
  });
}

async function boot() {
  bindEvents();
  await Promise.all([loadConfig(), loadTopics(), loadAssetSpecs()]);
  await loadOutputs();
  await loadStatus();
  state.statusTimer = setInterval(loadStatus, 2000);
}

boot().catch((error) => {
  $("#preview-box").textContent = error.message;
});
