export interface Task {
  id: number;
  title: string;
  done: boolean;
  due_date: string | null;
  tags: string[];
}

export async function fetchTasks(base = "http://localhost:8000"): Promise<Task[]> {
  const res = await fetch(`${base}/tasks`);
  if (!res.ok) {
    throw new Error(`Request failed: ${res.status}`);
  }
  return (await res.json()) as Task[];
}
