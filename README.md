# 🤖 AI Agent (Boot.dev Project)

This is a **toy AI Agent** built as part of the [Boot.dev](https://www.boot.dev) curriculum.  
It’s a simplified version of an “agentic” AI code editor, inspired by tools like **Claude Code** and **Cursor**.

The agent uses **Google’s Gemini API** to read, analyze, and modify code in a local project — specifically, a small calculator app.

---

## 🧠 What the Agent Does

The agent is a CLI tool that can:
1. Accept a natural language coding request (e.g. _"fix the calculator app bug"_)
2. Choose from a predefined set of tools (Python functions) to work on the task:
   - 🗂️ List files in a directory  
   - 📄 Read a file’s contents  
   - ✍️ Write or overwrite a file  
   - 🧮 Run a Python file  
3. Use a **feedback loop** to repeatedly reason and act until the task is complete.

Example usage:
```bash
uv run main.py "fix my calculator app, it's not starting correctly"
```

## 🧩 Project Structure
```
aiagent/
├── calculator/
│   ├── main.py
│   ├── tests.py
│   └── pkg/
│       ├── calculator.py
│       └── render.py
├── functions/
│   ├── get_files_info.py
│   ├── get_file_content.py
│   ├── write_file.py
│   └── run_python_file.py
├── main.py
├── tests.py
├── pyproject.toml
└── README.md
```

## 💼 Tools (Agent Functions)

| Function | Purpose |
|-----------|----------|
| `get_files_info` | Lists files in a directory and their sizes |
| `get_file_content` | Reads and returns file contents (truncated if long) |
| `write_file` | Creates or overwrites a file with provided content |
| `run_python_file` | Executes a Python file with optional arguments |

Each tool is isolated to a **“working directory”** (`./calculator`) to prevent the LLM from accessing system files.


##🪄 How It Works

1. You run the agent with a text prompt.
2. The LLM reads the request and plans which function(s) to call.
3. The Python program executes those functions locally.
4. The results are sent back to the LLM.
5. The loop continues until the model provides a final answer.

This demonstrates the core pattern of AI agents:
`Reason → Act → Observe → Repeat`

## 🧮 Example Project: The Calculator

The calculator is a small CLI app that performs basic arithmetic:
```bash
uv run calculator/main.py "3 + 5 * 2"
```
It also includes an intentional bug that the agent can find and fix automatically.

#### Example Interaction
```bash
uv run calculator/main.py "3 + 7 * 2"
# {"expression": "3 + 7 * 2", "result": 20}

uv run main.py "fix the bug: 3 + 7 * 2 shouldn't be 20"
# - Calling function: get_files_info
# - Calling function: get_file_content
# - Calling function: write_file
# - Calling function: run_python_file
# Final response:
# Great! The calculator now correctly returns 17.
```

## 🚀 Setup & Run

#### Prerequisites

- 🐍 Python 3.10+
- 📦 uv (package & environment manager)
- 🔑 Google AI Studio API key

#### 1️⃣ Clone the Project
```bash
git clone https://github.com/celum47/aiagent.git
cd aiagent
```

#### 2️⃣ Create Virtual Environment
```bash
uv venv
source .venv/bin/activate
```

#### 3️⃣ Install Dependencies
```bash
uv add google-genai==1.12.1
uv add python-dotenv==1.1.0
```

#### 4️⃣ Add Your Gemini API Key
```bash
GEMINI_API_KEY="your_api_key_here"
```

#### 5️⃣ Run the Agent
```bash
uv run main.py "how does the calculator render results?"
```

## 🧑‍💻 Tech Stack
- 🐍 Python 3.11+
- 🤖 Google Gemini API (google-genai)
- 🧩 python-dotenv for environment variables
- ⚙️ uv for dependency and environment management

## 🔁 Agent Loop
The agent runs in a loop of up to 20 iterations:
1. Calls Gemini with the full conversation (messages)
2. Gemini decides which function(s) to call
3. Functions are executed locally
4. The result is added back into the conversation
5. The loop continues until Gemini provides a final text answer

## ⚠️ Disclaimer
This project is for educational purposes only.
It demonstrates the concepts behind agentic AI systems but is not sandboxed or production-secure.

Do not expose it to untrusted inputs or run it in production environments.

## 🏁 Learning Goals

- Understand multi-directory Python project structure
- Learn how LLMs interact with tools through function calls
- Build a simple feedback loop between code and an AI model
- Practice backend and functional programming principles

## 🧾 Example Output
```bash
(aiagent) $ uv run main.py "how does the calculator render results?"
 - Calling function: get_files_info
 - Calling function: get_file_content
Final response:
Alright, I've examined the code in `main.py`. Here's how the calculator renders results to the console:

- **print(to_print):** The output is produced using the `print()` function.
- **format_json_output(expression, result):** Before printing, results are formatted as JSON.
- **Error handling:** Errors are caught and printed as messages.

So the calculator formats and prints its results cleanly using JSON.
```

## 🧠 Credits
Built while learning backend development with
➡️ Boot.dev
