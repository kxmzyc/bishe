const state = {
  topics: [],
  assets: [],
  exportProjects: [],
  orders: [],
  orderChecks: {},
  jobs: [],
  mode: "projects",
  outputMode: "projects",
  activeTab: "generation",
  projectStatus: { status: "idle", tasks: [], events: [] },
  assetStatus: { status: "idle", tasks: [], events: [] },
  quickExport: { status: "idle", result: null, error: "" },
  basicCustomize: { status: "idle", result: null, error: "" },
  uiStyle: { status: "idle", result: null, error: "" },
  newPipeline: { status: "idle", result: null, error: "" },
  statusTimer: null,
  jobPollers: {},
};

const PIPELINE_STEPS = [
  ["topic_received", "题目已接收"],
  ["slug_created", "项目标识已生成"],
  ["template_selected", "模板已选择"],
  ["project_copied", "项目文件已复制"],
  ["metadata_replaced", "元信息已替换"],
  ["backend_prepared", "后端已准备"],
  ["frontend_prepared", "前端已准备"],
  ["backend_compile", "后端编译"],
  ["delivery_summary", "交付摘要已写入"],
];

const STATUS_LABELS = {
  idle: "空闲",
  queued: "排队中",
  running: "运行中",
  completed: "已完成",
  success: "成功",
  failed: "失败",
  pending: "待处理",
  missing: "缺失",
  blocked: "需处理",
  passed: "可交付",
  unknown: "未知",
};

const KIND_LABELS = {
  quick_export: "快速导出",
  basic_customize: "基础定制",
  ui_style_customize: "界面定制",
  new_project_pipeline: "新项目流水线",
  new_project_pipeline_real: "真实生成流水线",
};

const $ = (selector) => document.querySelector(selector);

function setText(selector, value) {
  const node = $(selector);
  if (node) node.textContent = value;
}

function setValue(selector, value) {
  const node = $(selector);
  if (node) node.value = value ?? "";
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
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
  if (status === "completed" || status === "success") return "completed";
  if (status === "running" || status === "queued") return "running";
  if (status === "failed" || status === "blocked") return "failed";
  return "";
}

function statusLabel(status) {
  return STATUS_LABELS[status] || status || "--";
}

function kindLabel(kind) {
  return KIND_LABELS[kind] || kind || "--";
}

function buildLabel(status) {
  if (!status || status === "missing") return "未记录";
  return statusLabel(status);
}

function boolLabel(value) {
  return value ? "是" : "否";
}

function activeStatus() {
  return state.mode === "assets" ? state.assetStatus : state.projectStatus;
}

function renderTasks() {
  const grid = $("#topic-grid");
  if (!grid) return;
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
          <p class="topic-name">${escapeHtml(task.name)}</p>
          ${lines}
          ${warnings.length ? `<p class="warning-line">${escapeHtml(warnings.slice(0, 2).join(" / "))}</p>` : ""}
        </article>
      `;
    })
    .join("");
}

function renderTaskLine(label, status) {
  const cls = statusClass(status);
  return `
    <div class="task-row">
      <span class="pill ${cls}">${escapeHtml(statusLabel(status || "pending"))}</span>
      <div>
        <div class="mini-track"><div class="mini-fill ${cls}"></div></div>
        <small>${escapeHtml(label)}</small>
      </div>
    </div>
  `;
}

function renderEvents() {
  const log = $("#event-log");
  if (!log) return;
  const events = activeStatus().events || [];
  log.innerHTML = events
    .slice()
    .reverse()
    .slice(0, 80)
    .map((event) => {
      const time = event.ts ? new Date(event.ts).toLocaleTimeString() : "--";
      const topic = event.topic ? `[${event.topic}] ` : "";
      return `
        <div class="log-line ${escapeHtml(event.level)}">
          <span>${escapeHtml(time)}</span>
          <span class="log-level">${escapeHtml(event.level)}</span>
          <span>${escapeHtml(topic + event.message)}</span>
        </div>
      `;
    })
    .join("");
}

function renderRun() {
  const data = activeStatus();
  const totals = data.totals || {
    topics: state.mode === "assets" ? state.assets.length : state.topics.length,
    completed: 0,
    failed: 0,
    running: 0,
  };
  const status = data.status || "idle";
  const percent = totals.topics ? Math.round((totals.completed / totals.topics) * 100) : 0;

  setText("#queue-title", state.mode === "assets" ? "组件资产缓存线" : "十题并发生产线");
  setText("#run-status", statusLabel(status));
  setText("#run-completed", `${totals.completed} / ${totals.topics}`);
  setText("#run-failed", String(totals.failed));
  const progressBar = $("#progress-bar");
  if (progressBar) progressBar.style.width = `${percent}%`;

  const chip = $("#activity-chip");
  if (chip) {
    chip.textContent = totals.running > 0 ? `${totals.running} 个运行中` : statusLabel(status);
    chip.className = `status-chip ${status === "running" ? "running" : ""}`;
  }

  const startBtn = $("#start-btn");
  const stopBtn = $("#stop-btn");
  const startAssetsBtn = $("#start-assets-btn");
  const stopAssetsBtn = $("#stop-assets-btn");
  if (startBtn) startBtn.disabled = state.projectStatus.status === "running";
  if (stopBtn) stopBtn.disabled = state.projectStatus.status !== "running";
  if (startAssetsBtn) startAssetsBtn.disabled = state.assetStatus.status === "running";
  if (stopAssetsBtn) stopAssetsBtn.disabled = state.assetStatus.status !== "running";

  $("#projects-view-btn")?.classList.toggle("active", state.mode === "projects");
  $("#assets-view-btn")?.classList.toggle("active", state.mode === "assets");
  $("#project-output-btn")?.classList.toggle("active", state.outputMode === "projects");
  $("#asset-output-btn")?.classList.toggle("active", state.outputMode === "assets");

  renderTasks();
  renderEvents();
}

function renderTabs() {
  $("#generation-tab-btn")?.classList.toggle("active", state.activeTab === "generation");
  $("#order-export-tab-btn")?.classList.toggle("active", state.activeTab === "export");
  $("#generation-tab")?.classList.toggle("active", state.activeTab === "generation");
  $("#order-export-tab")?.classList.toggle("active", state.activeTab === "export");
}

function setActiveTab(tab) {
  state.activeTab = tab;
  renderTabs();
}

async function loadConfig() {
  const config = await api("/api/config");
  setText("#cfg-model", config.model);
  setText("#cfg-base", config.base_url);
  setText("#cfg-concurrency", config.concurrency);
  setText("#cfg-key", config.has_api_key ? "已配置" : "未配置");
  setValue("#api-base-url", config.base_url);
  setValue("#api-model", config.model);
  setValue("#api-concurrency", config.concurrency);
  setValue("#api-timeout", config.request_timeout);
  setValue("#api-retries", config.max_retries);
  setValue("#api-port", config.port);
  setValue("#api-key", "");
  setText("#api-key-hint", config.api_key_hint || "未配置");
}

async function saveApiConfig(event) {
  event.preventDefault();
  const submit = $("#api-config-submit");
  const message = $("#api-config-message");
  const payload = {
    base_url: $("#api-base-url")?.value || "",
    model: $("#api-model")?.value || "",
    api_key: $("#api-key")?.value || "",
    concurrency: $("#api-concurrency")?.value || "",
    request_timeout: $("#api-timeout")?.value || "",
    max_retries: $("#api-retries")?.value || "",
    port: $("#api-port")?.value || "",
  };

  if (submit) submit.disabled = true;
  if (message) {
    message.textContent = "正在保存配置...";
    message.className = "config-message";
  }

  try {
    const result = await api("/api/config", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const config = result.config || {};
    setText("#cfg-model", config.model);
    setText("#cfg-base", config.base_url);
    setText("#cfg-concurrency", config.concurrency);
    setText("#cfg-key", config.has_api_key ? "已配置" : "未配置");
    setText("#api-key-hint", config.api_key_hint || "未配置");
    setValue("#api-key", "");
    if (message) {
      message.textContent = `已保存。当前服务已使用新配置；端口 ${config.port} 会在下次启动时生效。`;
      message.className = "config-message success";
    }
  } catch (error) {
    if (message) {
      message.textContent = `保存失败：${error.message}`;
      message.className = "config-message error";
    }
  } finally {
    if (submit) submit.disabled = false;
  }
}

async function loadTopics() {
  const data = await api("/api/topics");
  state.topics = data.topics || [];
}

async function loadAssetSpecs() {
  const data = await api("/api/assets/specs");
  state.assets = data.assets || [];
}

async function loadConsoleProjects() {
  const data = await api("/api/projects");
  state.exportProjects = data.projects || [];
  renderExportProjects();
}

async function loadOrders() {
  const data = await api("/api/orders?limit=50");
  state.orders = data.orders || [];
  await loadOrderChecks();
  renderOrders();
}

async function loadJobs() {
  const data = await api("/api/jobs?limit=25");
  state.jobs = data.jobs || [];
  renderJobs();
}

async function loadOrderChecks() {
  const entries = await Promise.all(
    state.orders.map(async (order) => {
      try {
        const check = await api(`/api/orders/${encodeURIComponent(order.order_id)}/delivery-check`);
        return [order.order_id, check];
      } catch (error) {
        return [order.order_id, { status: "blocked", status_label: "验收失败", failure_reason: error.message }];
      }
    })
  );
  state.orderChecks = Object.fromEntries(entries);
}

async function refreshOrderCheck(orderId) {
  if (!orderId) return;
  state.orderChecks[orderId] = { status: "pending", status_label: "检查中" };
  renderOrders();
  try {
    state.orderChecks[orderId] = await api(`/api/orders/${encodeURIComponent(orderId)}/delivery-check`);
  } catch (error) {
    state.orderChecks[orderId] = { status: "blocked", status_label: "验收失败", failure_reason: error.message };
  }
  renderOrders();
}

function renderExportProjects() {
  const selects = [$("#export-project"), $("#customize-project"), $("#ui-style-project"), $("#pipeline-template")].filter(Boolean);
  if (!selects.length) return;
  if (!state.exportProjects.length) {
    selects.forEach((select) => {
      select.innerHTML = `<option value="">暂无可用项目</option>`;
      select.disabled = true;
    });
    return;
  }
  const options = state.exportProjects
    .map((project) => {
      const label = `${project.slug} · ${project.tables || 0} 张表 · 后端 ${buildLabel(project.backend_build)} · 前端 ${buildLabel(project.frontend_build)}`;
      const selected = project.slug === "online_exam_system" ? " selected" : "";
      return `<option value="${escapeHtml(project.slug)}"${selected}>${escapeHtml(label)}</option>`;
    })
    .join("");
  selects.forEach((select) => {
    select.disabled = false;
    select.innerHTML = options;
  });
}

function renderOrders() {
  const list = $("#order-list");
  if (!list) return;
  if (!state.orders.length) {
    list.innerHTML = `<div class="output-item"><div class="output-head">暂无订单</div></div>`;
    return;
  }
  list.innerHTML = state.orders
    .map((order) => {
      const check = state.orderChecks[order.order_id] || {};
      const checkClass = check.status === "passed" ? "completed" : "failed";
      const missingDocs = check.missing_docs || [];
      const missingRuntime = check.missing_runtime || [];
      const docsText = `${check.present_docs_count ?? "--"} / ${check.expected_docs_count ?? "--"}`;
      const reason = check.failure_reason || "";
      return `
        <article class="order-item ${statusClass(order.status)} ${checkClass}">
          <div class="order-main">
            <strong>${escapeHtml(order.title || order.order_id)}</strong>
            <span>${escapeHtml(order.order_id)} · ${escapeHtml(order.created_at || "")}</span>
            <div class="delivery-line">
              <span class="check-chip ${checkClass}">${escapeHtml(check.status_label || "检查中")}</span>
              <span>可运行：${escapeHtml(boolLabel(Boolean(check.runnable)))}</span>
              <span>文档：${escapeHtml(docsText)}</span>
              <span>后端：${escapeHtml(buildLabel(check.build_status?.backend))}</span>
              <span>前端：${escapeHtml(buildLabel(check.build_status?.frontend))}</span>
            </div>
            ${reason ? `<p class="delivery-warning">${escapeHtml(reason)}</p>` : ""}
            ${missingDocs.length || missingRuntime.length ? `
              <p class="delivery-missing">
                缺失：${escapeHtml([...missingRuntime, ...missingDocs].slice(0, 6).join("、"))}
              </p>
            ` : ""}
          </div>
          <div class="order-side">
            <span>${escapeHtml(kindLabel(order.kind))}</span>
            <span>${escapeHtml(statusLabel(order.status))} · ${formatSize(order.zip_size || 0)}</span>
          </div>
          <div class="order-actions">
            <a class="order-download" href="${escapeHtml(order.download_url || "#")}" download>下载交付包</a>
            <button class="mini-btn delivery-check-btn" type="button" data-order-id="${escapeHtml(order.order_id)}">重新检查</button>
          </div>
        </article>
      `;
    })
    .join("");
}

function renderJobs() {
  const list = $("#job-list");
  if (!list) return;
  if (!state.jobs.length) {
    list.innerHTML = `<div class="output-item"><div class="output-head">暂无异步任务</div></div>`;
    return;
  }
  list.innerHTML = state.jobs
    .map((job) => {
      const result = job.result || {};
      const downloadUrl = job.order_download_url || result.order_download_url || result.order?.download_url || "";
      return `
        <article class="job-item ${statusClass(job.status)}">
          <div class="job-main">
            <strong>${escapeHtml(kindLabel(job.kind) || job.job_id)}</strong>
            <span>${escapeHtml(job.job_id)} · ${escapeHtml(job.created_at || "")}</span>
            ${job.error ? `<p>${escapeHtml(job.error)}</p>` : ""}
          </div>
          <div class="order-meta">${escapeHtml(statusLabel(job.status))}</div>
          <div class="order-meta">${escapeHtml(job.order_id || result.order_id || "--")}</div>
          ${downloadUrl ? `<a class="order-download" href="${escapeHtml(downloadUrl)}" download>下载</a>` : `<span class="order-meta">--</span>`}
        </article>
      `;
    })
    .join("");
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
  if (!list) return;
  const outputs = data.outputs || [];
  if (!outputs.length) {
    list.innerHTML = `<div class="output-item"><div class="output-head">暂无输出</div></div>`;
    return;
  }
  list.innerHTML = outputs
    .map(
      (item) => `
        <div class="output-item">
          <div class="output-head">${escapeHtml(item.dir_name)}</div>
          ${item.files
            .map(
              (file) => `
                <button class="file-row" type="button" data-dir="${escapeHtml(item.dir_name)}" data-file="${escapeHtml(file.name)}">
                  <span>${escapeHtml(file.name)}</span>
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
  setText("#preview-title", file);
  setText("#preview-box", content);
}

function renderQuickExportStatus() {
  const box = $("#export-status");
  const chip = $("#export-status-chip");
  if (!box || !chip) return;

  if (state.quickExport.status === "queued" || state.quickExport.status === "running") {
    chip.textContent = state.quickExport.status === "queued" ? "排队中" : "打包中";
    chip.className = "status-chip running";
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>${state.quickExport.status === "queued" ? "任务已排队" : "正在创建 zip"}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.quickExport.job?.job_id || "--")}</strong>
      </div>
      <div class="status-row">
        <span>产物</span>
        <strong>请稍候</strong>
      </div>
    `;
    return;
  }

  if (state.quickExport.status === "failed") {
    chip.textContent = "失败";
    chip.className = "status-chip failed";
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>失败</strong>
      </div>
      <div class="status-row">
        <span>原因</span>
        <strong>${escapeHtml(state.quickExport.error)}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.quickExport.job?.job_id || "--")}</strong>
      </div>
    `;
    return;
  }

  if (state.quickExport.status === "completed" && state.quickExport.result) {
    const result = state.quickExport.result;
    chip.textContent = "已完成";
    chip.className = "status-chip completed";
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>已完成</strong>
      </div>
      <div class="status-row">
        <span>产物</span>
        <strong>${escapeHtml(result.zip_name)} (${formatSize(result.zip_size)})</strong>
      </div>
      <div class="status-row">
        <span>文件数</span>
        <strong>${result.packaged_file_count} 个文件</strong>
      </div>
      <div class="status-row">
        <span>订单</span>
        <strong>${escapeHtml(result.order_id || "--")}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.quickExport.job?.job_id || "--")}</strong>
      </div>
      <a id="export-download-link" class="download-link" href="${escapeHtml(result.download_url)}" download>下载旧版 zip</a>
      ${result.order_download_url ? `<a class="download-link" href="${escapeHtml(result.order_download_url)}" download>下载统一交付包</a>` : ""}
    `;
    return;
  }

  chip.textContent = "待提交";
  chip.className = "status-chip";
  box.innerHTML = `
    <div class="status-row">
      <span>状态</span>
      <strong>等待提交</strong>
    </div>
    <div class="status-row">
      <span>产物</span>
      <strong>--</strong>
    </div>
    <a id="export-download-link" class="download-link hidden" href="#">下载 zip</a>
  `;
}

function renderBasicCustomizeStatus() {
  const box = $("#customize-status");
  if (!box) return;

  if (state.basicCustomize.status === "queued" || state.basicCustomize.status === "running") {
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>${state.basicCustomize.status === "queued" ? "任务已排队" : "正在创建定制目录"}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.basicCustomize.job?.job_id || "--")}</strong>
      </div>
      <div class="status-row">
        <span>目录</span>
        <strong>请稍候</strong>
      </div>
    `;
    return;
  }

  if (state.basicCustomize.status === "failed") {
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>失败</strong>
      </div>
      <div class="status-row">
        <span>原因</span>
        <strong>${escapeHtml(state.basicCustomize.error)}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.basicCustomize.job?.job_id || "--")}</strong>
      </div>
    `;
    return;
  }

  if (state.basicCustomize.status === "completed" && state.basicCustomize.result) {
    const result = state.basicCustomize.result;
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>已完成</strong>
      </div>
      <div class="status-row">
        <span>目录</span>
        <strong>${escapeHtml(result.output_dir)}</strong>
      </div>
      <div class="status-row">
        <span>项目名</span>
        <strong>${escapeHtml(result.project_name)}</strong>
      </div>
      <div class="status-row">
        <span>主题色</span>
        <strong>${escapeHtml(result.theme_color)}</strong>
      </div>
      <div class="status-row">
        <span>替换次数</span>
        <strong>${result.text_replacements}</strong>
      </div>
      <div class="status-row">
        <span>订单</span>
        <strong>${escapeHtml(result.order_id || "--")}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.basicCustomize.job?.job_id || "--")}</strong>
      </div>
      ${result.order_download_url ? `<a class="download-link" href="${escapeHtml(result.order_download_url)}" download>下载统一交付包</a>` : ""}
    `;
    return;
  }

  box.innerHTML = `
    <div class="status-row">
      <span>状态</span>
      <strong>等待提交</strong>
    </div>
    <div class="status-row">
      <span>目录</span>
      <strong>--</strong>
    </div>
  `;
}

function renderUiStyleStatus() {
  const box = $("#ui-style-status");
  if (!box) return;

  if (state.uiStyle.status === "queued" || state.uiStyle.status === "running") {
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>${state.uiStyle.status === "queued" ? "任务已排队" : "正在创建界面定制目录"}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.uiStyle.job?.job_id || "--")}</strong>
      </div>
      <div class="status-row">
        <span>目录</span>
        <strong>请稍候</strong>
      </div>
    `;
    return;
  }

  if (state.uiStyle.status === "failed") {
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>失败</strong>
      </div>
      <div class="status-row">
        <span>原因</span>
        <strong>${escapeHtml(state.uiStyle.error)}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.uiStyle.job?.job_id || "--")}</strong>
      </div>
    `;
    return;
  }

  if (state.uiStyle.status === "completed" && state.uiStyle.result) {
    const result = state.uiStyle.result;
    box.innerHTML = `
      <div class="status-row">
        <span>状态</span>
        <strong>已完成</strong>
      </div>
      <div class="status-row">
        <span>目录</span>
        <strong>${escapeHtml(result.output_dir)}</strong>
      </div>
      <div class="status-row">
        <span>布局</span>
        <strong>${escapeHtml(result.layout_template)}</strong>
      </div>
      <div class="status-row">
        <span>登录页</span>
        <strong>${escapeHtml(result.login_template)}</strong>
      </div>
      <div class="status-row">
        <span>改动文件</span>
        <strong>${result.changed_files.length} 个文件</strong>
      </div>
      <div class="status-row">
        <span>订单</span>
        <strong>${escapeHtml(result.order_id || "--")}</strong>
      </div>
      <div class="status-row">
        <span>任务</span>
        <strong>${escapeHtml(state.uiStyle.job?.job_id || "--")}</strong>
      </div>
      ${result.order_download_url ? `<a class="download-link" href="${escapeHtml(result.order_download_url)}" download>下载统一交付包</a>` : ""}
    `;
    return;
  }

  box.innerHTML = `
    <div class="status-row">
      <span>状态</span>
      <strong>等待提交</strong>
    </div>
    <div class="status-row">
      <span>目录</span>
      <strong>--</strong>
    </div>
  `;
}

function pipelineStatuses() {
  if (state.newPipeline.result?.statuses?.length) return state.newPipeline.result.statuses;
  return PIPELINE_STEPS.map(([key, label]) => ({
    key,
    label,
    status: ["queued", "running"].includes(state.newPipeline.status) && key === "topic_received" ? "running" : "pending",
    detail: "",
  }));
}

function renderPipelineStatus() {
  const list = $("#pipeline-status-list");
  if (!list) return;
  const resultBox = $("#pipeline-result");
  if (state.newPipeline.status === "failed" && !state.newPipeline.result) {
    list.innerHTML = `
      <article class="pipeline-status-item failed">
        <span>失败</span>
        <strong>流水线失败</strong>
        <p>${escapeHtml(state.newPipeline.error)}</p>
      </article>
    `;
    if (resultBox) {
      resultBox.innerHTML = `
        <div class="status-row">
          <span>任务</span>
          <strong>${escapeHtml(state.newPipeline.job?.job_id || "--")}</strong>
        </div>
        <div class="status-row">
          <span>错误</span>
          <strong>${escapeHtml(state.newPipeline.error)}</strong>
        </div>
      `;
    }
    return;
  }
  list.innerHTML = pipelineStatuses()
    .map((item) => `
      <article class="pipeline-status-item ${statusClass(item.status)}">
        <span>${escapeHtml(statusLabel(item.status))}</span>
        <strong>${escapeHtml(item.label)}</strong>
        <p>${escapeHtml(item.detail || item.key)}</p>
      </article>
    `)
    .join("");

  if (!resultBox) return;
  const job = state.newPipeline.job || {};
  const result = state.newPipeline.result || {};
  const downloadUrl = job.order_download_url || result.order_download_url || result.order?.download_url || "";
  if (state.newPipeline.status === "idle") {
    resultBox.innerHTML = "";
    return;
  }
  resultBox.innerHTML = `
    <div class="status-row">
      <span>任务</span>
      <strong>${escapeHtml(job.job_id || "--")}</strong>
    </div>
    <div class="status-row">
      <span>状态</span>
      <strong>${escapeHtml(statusLabel(state.newPipeline.status))}</strong>
    </div>
    ${state.newPipeline.error ? `
      <div class="status-row">
        <span>错误</span>
        <strong>${escapeHtml(state.newPipeline.error)}</strong>
      </div>
    ` : ""}
    ${downloadUrl ? `<a class="download-link" href="${escapeHtml(downloadUrl)}" download>下载统一交付包</a>` : ""}
  `;
}

function updateOperationFromJob(key, job) {
  const result = job.result || null;
  state[key] = {
    status: job.status || "queued",
    result,
    error: job.error || "",
    job,
  };
}

function clearJobPoller(key) {
  if (!state.jobPollers[key]) return;
  clearTimeout(state.jobPollers[key]);
  delete state.jobPollers[key];
}

async function pollJob(key, jobId, submit, renderFn) {
  clearJobPoller(key);
  const tick = async () => {
    try {
      const job = await api(`/api/jobs/${encodeURIComponent(jobId)}`);
      updateOperationFromJob(key, job);
      renderFn();
      await loadJobs();
      if (job.status === "completed" || job.status === "failed") {
        if (submit) submit.disabled = false;
        await loadOrders();
        return;
      }
      state.jobPollers[key] = setTimeout(tick, 1500);
    } catch (error) {
      state[key] = { status: "failed", result: null, error: error.message, job: { job_id: jobId } };
      if (submit) submit.disabled = false;
      renderFn();
    }
  };
  state.jobPollers[key] = setTimeout(tick, 700);
}

async function submitOrderJob({ key, endpoint, payload, submit, renderFn }) {
  clearJobPoller(key);
  state[key] = { status: "queued", result: null, error: "", job: null };
  if (submit) submit.disabled = true;
  renderFn();
  try {
    const job = await api(endpoint, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    updateOperationFromJob(key, job);
    renderFn();
    await loadJobs();
    await pollJob(key, job.job_id, submit, renderFn);
  } catch (error) {
    state[key] = { status: "failed", result: null, error: error.message, job: null };
    if (submit) submit.disabled = false;
    renderFn();
  }
}

async function submitQuickExport(event) {
  event.preventDefault();
  const submit = $("#quick-export-submit");
  const payload = {
    project_slug: $("#export-project")?.value || "",
    customer_name: $("#export-customer")?.value || "",
    project_name: $("#export-project-name")?.value || "",
    contact: $("#export-contact")?.value || "",
    notes: $("#export-notes")?.value || "",
  };

  await submitOrderJob({
    key: "quickExport",
    endpoint: "/api/jobs/quick-export",
    payload,
    submit,
    renderFn: renderQuickExportStatus,
  });
}

async function submitBasicCustomize(event) {
  event.preventDefault();
  const submit = $("#basic-customize-submit");
  const payload = {
    project_slug: $("#customize-project")?.value || "",
    project_name: $("#customize-project-name")?.value || "",
    theme_color: $("#customize-theme-color")?.value || "",
  };

  await submitOrderJob({
    key: "basicCustomize",
    endpoint: "/api/jobs/basic-customize",
    payload,
    submit,
    renderFn: renderBasicCustomizeStatus,
  });
}

async function submitUiStyle(event) {
  event.preventDefault();
  const submit = $("#ui-style-submit");
  const payload = {
    project_slug: $("#ui-style-project")?.value || "",
    project_name: $("#ui-style-project-name")?.value || "",
    theme_color: $("#ui-style-theme-color")?.value || "",
    layout_template: $("#ui-layout-template")?.value || "",
    login_template: $("#ui-login-template")?.value || "",
  };

  await submitOrderJob({
    key: "uiStyle",
    endpoint: "/api/jobs/ui-style-customize",
    payload,
    submit,
    renderFn: renderUiStyleStatus,
  });
}

async function submitNewProjectPipeline(event) {
  event.preventDefault();
  const submit = $("#new-project-submit");
  const payload = {
    topic: $("#pipeline-topic")?.value || "",
    template_slug: $("#pipeline-template")?.value || "online_exam_system",
    pipeline_mode: $("#pipeline-mode")?.value || "template_copy",
  };

  await submitOrderJob({
    key: "newPipeline",
    endpoint: "/api/jobs/new-project-pipeline",
    payload,
    submit,
    renderFn: renderPipelineStatus,
  });
}

function bindEvents() {
  $("#generation-tab-btn")?.addEventListener("click", () => setActiveTab("generation"));
  $("#order-export-tab-btn")?.addEventListener("click", () => setActiveTab("export"));
  $("#start-btn")?.addEventListener("click", startBatch);
  $("#start-assets-btn")?.addEventListener("click", startAssets);
  $("#stop-btn")?.addEventListener("click", stopBatch);
  $("#stop-assets-btn")?.addEventListener("click", stopAssets);
  $("#refresh-output-btn")?.addEventListener("click", loadOutputs);
  $("#projects-view-btn")?.addEventListener("click", () => {
    state.mode = "projects";
    renderRun();
  });
  $("#assets-view-btn")?.addEventListener("click", () => {
    state.mode = "assets";
    renderRun();
  });
  $("#project-output-btn")?.addEventListener("click", () => {
    state.outputMode = "projects";
    loadOutputs();
    renderRun();
  });
  $("#asset-output-btn")?.addEventListener("click", () => {
    state.outputMode = "assets";
    loadOutputs();
    renderRun();
  });
  $("#output-list")?.addEventListener("click", (event) => {
    const row = event.target.closest(".file-row");
    if (!row) return;
    previewFile(row.dataset.dir, row.dataset.file);
  });
  $("#api-config-form")?.addEventListener("submit", saveApiConfig);
  $("#order-list")?.addEventListener("click", (event) => {
    const button = event.target.closest(".delivery-check-btn");
    if (!button) return;
    refreshOrderCheck(button.dataset.orderId);
  });
  $("#quick-export-form")?.addEventListener("submit", submitQuickExport);
  $("#basic-customize-form")?.addEventListener("submit", submitBasicCustomize);
  $("#ui-style-form")?.addEventListener("submit", submitUiStyle);
  $("#new-project-form")?.addEventListener("submit", submitNewProjectPipeline);
  $("#refresh-orders-btn")?.addEventListener("click", loadOrders);
  $("#refresh-jobs-btn")?.addEventListener("click", loadJobs);
}

async function boot() {
  bindEvents();
  renderTabs();
  renderQuickExportStatus();
  renderBasicCustomizeStatus();
  renderUiStyleStatus();
  renderPipelineStatus();
  await Promise.all([loadConfig(), loadTopics(), loadAssetSpecs(), loadConsoleProjects(), loadOrders(), loadJobs()]);
  await loadOutputs();
  await loadStatus();
  state.statusTimer = setInterval(loadStatus, 2000);
}

boot().catch((error) => {
  setText("#preview-box", error.message);
  state.quickExport = { status: "failed", result: null, error: error.message };
  renderQuickExportStatus();
  state.basicCustomize = { status: "failed", result: null, error: error.message };
  renderBasicCustomizeStatus();
  state.uiStyle = { status: "failed", result: null, error: error.message };
  renderUiStyleStatus();
  state.newPipeline = { status: "failed", result: null, error: error.message };
  renderPipelineStatus();
});
