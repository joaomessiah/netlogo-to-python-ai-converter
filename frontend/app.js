const API_BASE_URL = "http://127.0.0.1:8000";

// ── DOM refs ─────────────────────────────────────────────────────────────────

const statusBox        = document.getElementById("status");
const downloadLink     = document.getElementById("downloadLink");
const logPanel         = document.getElementById("logPanel");
const logBody          = document.getElementById("logBody");
const logStatusText    = document.getElementById("logStatusText");
const logHeaderSpinner = document.getElementById("logHeaderSpinner");

// NASSA tab
const nassaPanel   = document.getElementById("nassaPanel");
const convertForm  = document.getElementById("convertForm");
const submitButton = document.getElementById("submitButton");

// Quick Convert tab
const quickPanel        = document.getElementById("quickPanel");
const quickForm         = document.getElementById("quickForm");
const quickSubmitButton = document.getElementById("quickSubmitButton");
const dropZone          = document.getElementById("dropZone");
const fileInput         = document.getElementById("fileInput");
const fileChip          = document.getElementById("fileChip");
const fileNameEl        = document.getElementById("fileName");
const clearFileBtn      = document.getElementById("clearFile");

let selectedFile = null;

// ── Tab switching ─────────────────────────────────────────────────────────────

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => {
      t.classList.remove("tab--active");
      t.setAttribute("aria-selected", "false");
    });
    tab.classList.add("tab--active");
    tab.setAttribute("aria-selected", "true");

    const isNassa = tab.dataset.tab === "nassa";
    nassaPanel.classList.toggle("hidden", !isNassa);
    quickPanel.classList.toggle("hidden", isNassa);

    // Reset shared UI on tab switch
    closeLog();
    statusBox.classList.add("hidden");
    hideDownload();
  });
});

// ── Drag-and-drop / file selection ───────────────────────────────────────────

function selectFile(file) {
  if (!file.name.toLowerCase().endsWith(".nlogo")) {
    showStatus("Please upload a .nlogo file.", true);
    return;
  }
  selectedFile = file;
  fileNameEl.textContent = file.name;
  dropZone.classList.add("hidden");
  fileChip.classList.remove("hidden");
  quickSubmitButton.disabled = false;
  statusBox.classList.add("hidden");
}

function clearFile() {
  selectedFile = null;
  fileInput.value = "";
  fileChip.classList.add("hidden");
  dropZone.classList.remove("hidden");
  quickSubmitButton.disabled = true;
}

// Click on drop zone opens file browser
dropZone.addEventListener("click", () => fileInput.click());
dropZone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") fileInput.click();
});

fileInput.addEventListener("change", (e) => {
  if (e.target.files[0]) selectFile(e.target.files[0]);
});

clearFileBtn.addEventListener("click", clearFile);

// Drag events
dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("drop-zone--over");
});
["dragleave", "dragend"].forEach((evt) =>
  dropZone.addEventListener(evt, () => dropZone.classList.remove("drop-zone--over"))
);
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("drop-zone--over");
  const file = e.dataTransfer.files[0];
  if (file) selectFile(file);
});

// ── Log panel helpers ─────────────────────────────────────────────────────────

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function appendLogLine(message, state = "pending") {
  const line = document.createElement("div");
  line.className = `log-line log-line--${state}`;

  const icon = document.createElement("span");
  icon.className = "log-icon";
  if (state === "pending") {
    icon.innerHTML = '<span class="log-spin"></span>';
  } else if (state === "done" || state === "success") {
    icon.textContent = "✓";
  } else {
    icon.textContent = "✗";
  }

  const text = document.createElement("span");
  text.className = "log-text";
  text.textContent = message;

  line.appendChild(icon);
  line.appendChild(text);
  logBody.appendChild(line);
  logBody.scrollTop = logBody.scrollHeight;
  return line;
}

function markLineDone(line) {
  line.className = "log-line log-line--done";
  line.querySelector(".log-icon").innerHTML = "✓";
}

function markLineError(line) {
  line.className = "log-line log-line--error";
  line.querySelector(".log-icon").innerHTML = "✗";
}

function openLog() {
  logBody.innerHTML = "";
  logStatusText.textContent = "Running…";
  logHeaderSpinner.classList.remove("done");
  logPanel.classList.remove("hidden");
}

function closeLog() {
  logPanel.classList.add("hidden");
}

function finishLog() {
  logStatusText.textContent = "Complete";
  logHeaderSpinner.classList.add("done");
}

// ── Status / download helpers ─────────────────────────────────────────────────

function showStatus(message, isError = false) {
  statusBox.textContent = message;
  statusBox.classList.remove("hidden");
  statusBox.classList.toggle("error", isError);
}

function hideDownload() {
  downloadLink.classList.add("hidden");
  downloadLink.removeAttribute("href");
  downloadLink.textContent = "Download";
}

// ── Shared SSE stream reader ──────────────────────────────────────────────────

async function readSSEStream(response) {
  const reader  = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer    = "";
  let activeLine = null;

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop(); // keep incomplete trailing chunk

    for (const part of parts) {
      const trimmed = part.trim();
      if (!trimmed.startsWith("data: ")) continue;

      const evt = JSON.parse(trimmed.slice(6));

      if (evt.type === "status") {
        if (activeLine) markLineDone(activeLine);
        activeLine = appendLogLine(evt.message, "pending");

      } else if (evt.type === "done") {
        if (activeLine) markLineDone(activeLine);
        appendLogLine("Complete!", "success");
        finishLog();
        return evt;

      } else if (evt.type === "error") {
        if (activeLine) markLineError(activeLine);
        appendLogLine(evt.message, "error");
        finishLog();
        throw new Error(evt.message);
      }
    }
  }
}

// ── NASSA form submit ─────────────────────────────────────────────────────────

convertForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideDownload();
  statusBox.classList.add("hidden");

  const payload = {
    full_name:   document.getElementById("fullName").value.trim(),
    email:       document.getElementById("email").value.trim(),
    module_link: document.getElementById("moduleLink").value.trim(),
    surname:     document.getElementById("surname").value.trim(),
    orcid:       document.getElementById("orcid").value.trim(),
  };

  submitButton.disabled    = true;
  submitButton.textContent = "Generating…";
  openLog();

  try {
    const response = await fetch(`${API_BASE_URL}/convert/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${response.status}`);
    }

    const result = await readSSEStream(response);
    showStatus(`${result.message}  Module: ${result.module_id}`);
    downloadLink.textContent = "Download ZIP";
    downloadLink.href = `${API_BASE_URL}${result.download_url}`;
    downloadLink.classList.remove("hidden");
  } catch (error) {
    showStatus(error.message, true);
  } finally {
    submitButton.disabled    = false;
    submitButton.textContent = "Generate Python implementation";
  }
});

// ── Quick Convert form submit ─────────────────────────────────────────────────

quickForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!selectedFile) return;

  hideDownload();
  statusBox.classList.add("hidden");

  const formData = new FormData();
  formData.append("file", selectedFile);

  quickSubmitButton.disabled    = true;
  quickSubmitButton.textContent = "Converting…";
  openLog();

  try {
    const response = await fetch(`${API_BASE_URL}/quick/stream`, {
      method: "POST",
      body: formData,
      // No Content-Type header — browser sets multipart boundary automatically
    });
    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${response.status}`);
    }

    const result = await readSSEStream(response);
    showStatus(result.message || "Python script generated successfully.");
    downloadLink.textContent = `Download ${result.filename}`;
    downloadLink.href = `${API_BASE_URL}${result.download_url}`;
    downloadLink.classList.remove("hidden");
  } catch (error) {
    showStatus(error.message, true);
  } finally {
    quickSubmitButton.disabled    = false;
    quickSubmitButton.textContent = "Convert to Python";
  }
});
