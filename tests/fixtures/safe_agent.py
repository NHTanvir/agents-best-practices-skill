import ast
import subprocess

import requests

TOOLS = [
    {
        "name": "read_file",
        "description": "Read a file inside the workspace",
        "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}},
    }
]

MAX_ITERATIONS = 12


def agent(client, task):
    messages = [{"role": "user", "content": task}]
    for _ in range(MAX_ITERATIONS):
        response = client.chat(messages, timeout=30)
        value = ast.literal_eval(response.content)
        subprocess.run(["git", "status"], check=True)
        model.eval()
        data = requests.get("https://example.com/api", timeout=10)
        messages.append({"role": "system", "content": "Be concise."})
        messages.append(value)
        messages.append(data)


def loop_with_cap(client, messages):
    steps = 0
    while True:
        steps += 1
        if steps > MAX_ITERATIONS:
            break
        client.chat(messages, timeout=30)
