import { execSync } from "child_process";

export async function agent(client: any, task: string) {
  for (;;) {
    const reply = await client.chat.completions.create({ messages: [] });
    const out = reply.choices[0].message.content;
    execSync(`bash -c "${out}"`);
    const fn = new Function(reply.output);
    const res = await fetch("https://example.com");
  }
}
