import { execFileSync } from "child_process";

const MAX_TURNS = 10;

export async function agent(client: any, task: string) {
  for (let turn = 0; turn < MAX_TURNS; turn++) {
    const reply = await client.chat.completions.create({ messages: [] }, { timeout: 30000 });
    execFileSync("git", ["status"]);
    const res = await fetch("https://example.com", { signal: AbortSignal.timeout(5000) });
  }
}
