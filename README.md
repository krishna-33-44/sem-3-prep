# sem3-prep: a study hub with a local AI assistant

A single-page revision hub for S.Y.B.Com Semester 3, with a built-in study assistant that runs
fully on my own laptop. No cloud, no API keys, no internet needed for the assistant.

I built this to prepare for my B.Com exams. Rather than only rereading notes, I wanted a hub
I could quiz myself with and ask questions when a topic didn't make sense. Building it also
taught me how to connect a web page to a local AI model.

## What's in this folder

```
sem3-prep/
├── start_hub.bat                      one double-click to start everything
├── server.py                          small helper that connects the hub to the AI model
└── SYBCom_Sem3_Study_Platform.html    the study hub itself (notes, quizzes, progress)
```

## What the hub does

- Subject notes and revision material for Semester 3 (Principles of Management, Income Tax,
  Micro Economics for Business, Corporate Accounting, HRM, Practical Accounting and Reporting
  with GST, and Indian Knowledge System).
- Progress and notes are saved in the browser, so they stay between sessions.
- **Ask AI** button (bottom right): opens a study assistant panel that answers doubts.
  - Quick buttons: *Explain simply*, *Key points*, *Quiz me*, *5-mark answer*, *Example*.
  - It reads the page you're on. Select a paragraph first and it explains that exact text.
  - A green dot shows when the AI is ready.

## How it was built

1. **The hub** is one self-contained HTML file: styles, data and scripts together, no
   frameworks and no server needed to view it.
2. **The AI assistant** was added to the hub as a separate panel (styles and script injected
   before `</body>`). It sends the question, the selected text or page text, and the last few
   messages to the helper, then streams the answer back into the panel. It follows the hub's
   own colours and fonts, in dark and light mode.
3. **The helper (`server.py`)** uses only Python's standard library, so nothing needs installing
   with pip. It listens on `127.0.0.1:8002` (local machine only), checks whether the model is
   running, and forwards each question to the model with a study-assistant system prompt. The
   prompt asks for short, exam-oriented answers and tells the model to say when it's not sure.
4. **The launcher (`start_hub.bat`)** does everything in order:
   - starts the Qwen model server (llama.cpp) if it isn't already running,
   - starts the helper,
   - waits until both respond,
   - opens the hub in the browser.
   Closing the two minimised windows stops everything.

## The AI model

- **Model:** Qwen3.5 0.8B, instruction-tuned, Q4_K_M quantisation (about 533 MB).
- **Runner:** llama.cpp `llama-server`, a Windows CPU build, serving an OpenAI-style API on port 8081.
- **Why this one:** it's small enough for an 8 GB, CPU-only laptop and still gives readable answers.
  Replies are slower than on a GPU, and simple explanations and quizzes work better than tricky
  calculations.

## Setup

1. Install Python 3 (from python.org, tick "Add python.exe to PATH").
2. Install llama.cpp: download the Windows CPU `llama-b####-bin-win-cpu-x64.zip` from
   the llama.cpp releases page and extract it to `C:\llm\llama.cpp\`.
3. Download the model `Qwen3.5-0.8B-Q4_K_M.gguf` (from the `unsloth/Qwen3.5-0.8B-GGUF` page on
   Hugging Face) into `C:\llm\models\`.
4. Keep the three files in this folder together, then double-click `start_hub.bat`.

If your llama.cpp or model is somewhere else, edit the two `set` lines at the top of
`start_hub.bat`.

## Using a different AI model

The hub doesn't care which model answers. It only talks to a llama.cpp server on port 8081,
so any GGUF model works if you change one file path. Think of the model as swappable.

**1. Pick a model that fits your RAM** (rough guide, Q4_K_M quantisation):

| Model size | File size | RAM needed | Good for |
| --- | --- | --- | --- |
| 0.8B | about 0.5 GB | about 1 GB | slow laptops, quick answers |
| 2B | about 1.2 GB | about 3 GB | everyday revision (a good default) |
| 4B | about 2.6 GB | about 4.5 GB | better explanations and maths, slower |

Close other apps first for anything above 2B. Search the model name plus `GGUF` on Hugging Face,
and download the file ending in `Q4_K_M.gguf`.

**2. Save the file** in `C:\llm\models\`, for example `Qwen3.5-2B-Q4_K_M.gguf`.

**3. Point the launcher at it.** Open `start_hub.bat` in Notepad and change the `MODEL` line:
```
set "MODEL=C:\llm\models\Qwen3.5-2B-Q4_K_M.gguf"
```

**4. Restart with the new model.** Close the old *Qwen model* window first, because a running
server keeps the old model loaded. Then double-click `start_hub.bat` again.

**Other things to change, if you want:**
- **Longer answers or more context:** the `-c 4096` in the launcher sets the context size. Lower it
  (for example `-c 2048`) to save RAM on weak machines.
- **Study-assistant behaviour:** edit the `SYSTEM` text at the top of `server.py`. It sets the tone,
  the subjects and the "say when unsure" rule. Keep it short; small models follow short instructions best.
- **Answer length and creativity:** the `max_tokens` and `temperature` values in `llama_chat`
  in `server.py`. Lower temperature (around 0.3) gives steadier answers; higher gives more variety.
- **Using a different port** (if 8081 is busy): change it in the launcher and in `LLAMA` in `server.py`.

**Any other runner:** Ollama or LM Studio also serve an OpenAI-style API. If you use one, point
`LLAMA` in `server.py` at its address, and make sure its chat endpoint is `/v1/chat/completions`.
The launcher's model-start step can then be skipped.

**Quick check that the model works** (before opening the hub): open
`http://127.0.0.1:8081/health` in a browser. It should say `ok`.

## Troubleshooting

- **"AI offline" in the panel:** the model is still loading (give it a minute), or the Qwen window
  closed. Double-click `start_hub.bat` again.
- **The launcher says it could not start the helper:** open the *Hub helper* window to see the error.
  The usual cause is Python not being installed or not on PATH.
- **Answers are slow:** normal on an older CPU. Close other heavy apps while it's thinking.
- **Answers are wrong:** the model is small. For Income Tax rates, sections and figures, always
  check your notes or textbook.

## Notes

- The hub's content is for personal revision. Check the subject material against your
  university syllabus and textbooks.
- Nothing is sent to the internet. The assistant only talks to the model on your own machine.
