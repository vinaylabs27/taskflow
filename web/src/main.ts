import { fetchTasks, type Task } from "./api.js";

function render(tasks: Task[]): void {
  const list = document.getElementById("tasks");
  if (!list) return;
  list.innerHTML = "";
  for (const t of tasks) {
    const li = document.createElement("li");
    li.textContent = `${t.done ? "[x]" : "[ ]"} ${t.title} (${t.priority})`;
    list.appendChild(li);
  }
}

fetchTasks().then(render).catch((err: Error) => {
  document.body.append(`Could not load tasks: ${err.message}`);
});
