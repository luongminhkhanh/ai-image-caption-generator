const $ = (id) => document.getElementById(id);
const fileInput = $("file"), dropzone = $("dropzone"), preview = $("preview");
const runBtn = $("run"), flow = $("flow");
const steps = [...document.querySelectorAll(".step")];
let currentFile = null, modelsReady = false, timer = null;

// ---- Trạng thái mô hình ----
async function pollStatus() {
  const badge = $("model-status");
  try {
    const s = await (await fetch("/api/status")).json();
    if (s.error) { badge.textContent = "Lỗi tải mô hình"; badge.className = "badge fail"; badge.title = s.error; return; }
    if (s.ready) {
      modelsReady = true;
      badge.textContent = "Mô hình sẵn sàng"; badge.className = "badge ready";
      badge.title = `${s.models.captioning} · ${s.models.translation}`;
      updateButton(); return;
    }
  } catch (_) { /* server chưa sẵn sàng */ }
  setTimeout(pollStatus, 2000);
}
pollStatus();

function updateButton() { runBtn.disabled = !(currentFile && modelsReady); }

// ---- Chọn / kéo thả ảnh ----
function setFile(file) {
  if (!file) return;
  if (!["image/jpeg", "image/png"].includes(file.type)) { showError("Chỉ hỗ trợ ảnh JPG hoặc PNG."); return; }
  currentFile = file;
  preview.src = URL.createObjectURL(file);
  preview.hidden = false; $("drop-hint").hidden = true;
  hideError(); $("result").hidden = true; resetSteps();
  updateButton();
}
fileInput.addEventListener("change", () => setFile(fileInput.files[0]));
["dragenter", "dragover"].forEach((e) => dropzone.addEventListener(e, (ev) => { ev.preventDefault(); dropzone.classList.add("drag"); }));
["dragleave", "drop"].forEach((e) => dropzone.addEventListener(e, (ev) => { ev.preventDefault(); dropzone.classList.remove("drag"); }));
dropzone.addEventListener("drop", (ev) => setFile(ev.dataTransfer.files[0]));

// ---- Hiệu ứng các bước ----
function resetSteps() {
  clearInterval(timer); flow.classList.remove("running");
  steps.forEach((s) => { s.classList.remove("active", "done"); s.querySelector("small").textContent = ""; });
}
function animateSteps() {
  resetSteps(); flow.classList.add("running");
  let i = 0;
  steps[0].classList.add("done");
  steps[1].classList.add("active");
  // Giả lập tiến trình trong khi chờ server (bước 3 – BLIP – lâu nhất).
  timer = setInterval(() => {
    if (i < 2) { steps[i + 1].classList.replace("active", "done"); i++; steps[i + 1].classList.add("active"); }
  }, 900);
}

async function run() {
  if (!currentFile) return;
  hideError(); $("result").hidden = true;
  runBtn.disabled = true; runBtn.textContent = "Đang xử lý…";
  animateSteps();

  const form = new FormData();
  form.append("image", currentFile);
  form.append("language", $("language").value);
  form.append("alternatives", $("alternatives").value);

  try {
    const res = await fetch("/api/caption", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Lỗi không xác định");
    showResult(data);
  } catch (err) {
    resetSteps(); showError(err.message);
  } finally {
    runBtn.textContent = "Tạo mô tả"; updateButton();
  }
}
runBtn.addEventListener("click", run);

function showResult(data) {
  clearInterval(timer); flow.classList.remove("running");
  data.steps.forEach((st, i) => {
    steps[i].classList.remove("active"); steps[i].classList.add("done");
    steps[i].querySelector("small").textContent = st.ms ? `${st.detail} · ${st.ms} ms` : st.detail;
  });

  $("description").textContent = data.description;
  const en = data.result.english.description;
  $("english").textContent = data.language === "vi" ? `EN: ${en}` : "";
  const alts = (data.result.vietnamese || data.result.english).alternatives;
  $("alts").innerHTML = "";
  alts.forEach((a) => { const li = document.createElement("li"); li.textContent = a; $("alts").appendChild(li); });
  $("alts-wrap").hidden = alts.length === 0;
  $("total").textContent = `Tổng thời gian xử lý: ${(data.total_ms / 1000).toFixed(2)} giây · ${data.models.captioning}`;
  $("result").hidden = false;
}

$("copy").addEventListener("click", async () => {
  await navigator.clipboard.writeText($("description").textContent);
  $("copy").textContent = "Đã chép ✓"; setTimeout(() => ($("copy").textContent = "Sao chép"), 1500);
});

function showError(msg) { $("error").textContent = msg; $("error").hidden = false; }
function hideError() { $("error").hidden = true; }
