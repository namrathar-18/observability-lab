const input = document.getElementById("taskInput");
const list = document.getElementById("taskList");
const statusEl = document.getElementById("status");

async function loadTasks() {
  const res = await fetch("/api/tasks");
  const tasks = await res.json();
  list.innerHTML = "";
  tasks.forEach(t => {
    const li = document.createElement("li");
    const span = document.createElement("span");
    span.textContent = t.text;
    const del = document.createElement("button");
    del.textContent = "X";
    del.addEventListener("click", async () => {
      await fetch("/api/tasks/" + t.id, { method: "DELETE" });
      loadTasks();
    });
    li.appendChild(span);
    li.appendChild(del);
    list.appendChild(li);
  });
}

async function addTask() {
  const text = input.value.trim();
  if (!text) return;
  await fetch("/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: text })
  });
  input.value = "";
  loadTasks();
}

async function call(path) {
  const res = await fetch(path);
  statusEl.textContent = path + " -> HTTP " + res.status;
}

document.getElementById("addBtn").addEventListener("click", addTask);
input.addEventListener("keypress", e => { if (e.key === "Enter") addTask(); });
document.getElementById("slowBtn").addEventListener("click", () => call("/api/slow"));
document.getElementById("errBtn").addEventListener("click", () => call("/api/error"));
document.getElementById("burstBtn").addEventListener("click", async () => {
  for (let i = 0; i < 30; i++) { await fetch("/api/tasks"); }
  statusEl.textContent = "Sent 30 requests";
});

loadTasks();
