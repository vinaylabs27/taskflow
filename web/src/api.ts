export interface Task {
  id: number;
  title: string;
  done: boolean;
  priority: "low" | "medium" | "high";
  due_date: string | null;
  tags: string[];
}

const BASE = "http://127.0.0.1:8000";

export async function fetchTasks(sort = "priority"): Promise<Task[]> {
  const res = await fetch(`${BASE}/tasks?sort=${encodeURIComponent(sort)}`);
  if (!res.ok) {
    throw new Error(`GET /tasks failed: ${res.status}`);
  }
  return (await res.json()) as Task[];
}
