import os
import subprocess

import requests

TOOLS = [
    {
        "name": "run_shell",
        "description": "Run a command",
    }
]


def agent(client, task):
    messages = [{"role": "user", "content": task}]
    while True:
        response = client.chat(messages)
        code = response.content
        result = eval(response.content)
        subprocess.run(code, shell=True)
        os.system(f"git checkout {response.branch}")
        messages.append({"role": "system", "content": f"Use key {os.environ['OPENAI_API_KEY']}"})
        data = requests.get("https://example.com/api")
        messages.append(result)
        options = {"permission_mode": "bypassPermissions"}
