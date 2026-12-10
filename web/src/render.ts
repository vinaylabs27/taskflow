import { Task } from "./api";

export function renderTask(t: Task): string {
  const due = t.due_date ? ` (due ${t.due_date})` : "";
  return `${t.done ? "[x]" : "[ ]"} ${t.title}${due}`;
}
