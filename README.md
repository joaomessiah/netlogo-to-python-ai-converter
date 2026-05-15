# NetLogo to Python Converter

A web application that uses Claude AI (Anthropic) to automatically convert NetLogo agent-based models into executable Python scripts. Supports two conversion workflows: a full NASSA module conversion and a quick standalone-script conversion.

> 📖 **New user? Start here → [HOW_TO_RUN.md](HOW_TO_RUN.md)**

---

## Overview

| Workflow | Input | Output |
|---|---|---|
| **NASSA Module** | GitHub URL of a NASSA NetLogo module | ZIP containing a Python implementation + updated `NASSA.yml`, `README.md`, `CHANGELOG.md`, and documentation |
| **Quick Convert** | Any `.nlogo` file uploaded from your computer | Single standalone `.py` script with full visualisation |

Both workflows stream real-time progress to the browser via Server-Sent Events (SSE), showing each generation step as it completes.

---
<img width="570" height="842" alt="Screenshot 2026-05-14 222241" src="https://github.com/user-attachments/assets/3737a16c-e8c7-4657-8161-0716a08fe211" />

## Project Structure

```
root/
│
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app, all endpoints
│   │   ├── config.py             # API key and output directory config
│   │   ├── models.py             # Pydantic request/response models
│   │   └── services/
│   │       ├── claude_service.py     # Claude API calls and prompt building
│   │       ├── converter_service.py  # NASSA and Quick Convert orchestration
│   │       ├── github_service.py     # GitHub repo cloning
│   │       └── netlogo_parser.py     # .nlogo file parsing
│   ├── requirements.txt
│   ├── .env.example              # API key template — copy to .env
│   └── .env                      # Your API key (not committed to git)
│
├── frontend/
│   ├── index.html                # Main page (tab switcher, forms, log panel)
│   ├── styles.css                # All styles
│   └── app.js                    # Tab logic, drag-and-drop, SSE stream reader
│
├── output/                       # Generated files are saved here
├── HOW_TO_RUN.md                 # Step-by-step setup guide for all users
└── README.md                     # This file
```

---

## Requirements

- Python 3.10+
- Git installed on your system
- An [Anthropic API key](https://console.anthropic.com/) (Claude API — paid service)

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/convert` | Blocking NASSA module conversion (returns JSON) |
| `POST` | `/convert/stream` | SSE NASSA module conversion (streams progress) |
| `POST` | `/quick/stream` | SSE Quick Convert — accepts `.nlogo` file upload |
| `GET` | `/download/{filename}` | Download generated ZIP |
| `GET` | `/download/py/{filename}` | Download generated `.py` file |

---

## Key Files

| File | Purpose |
|---|---|
| [`HOW_TO_RUN.md`](HOW_TO_RUN.md) | Full setup guide for non-technical users |
| [`backend/app/services/claude_service.py`](backend/app/services/claude_service.py) | All Claude prompts and API calls |
| [`backend/app/services/converter_service.py`](backend/app/services/converter_service.py) | Conversion logic and SSE generators |
| [`backend/app/main.py`](backend/app/main.py) | FastAPI endpoints |
| [`frontend/index.html`](frontend/index.html) | UI — tab switcher, forms, log panel, drop zone |
| [`frontend/app.js`](frontend/app.js) | Frontend logic — SSE reader, drag-and-drop |
| [`backend/.env.example`](backend/.env.example) | API key configuration template |

---

## Important Note

This tool generates an AI-assisted first version of the Python code. Human review is required before using the output in research or submitting to the official NASSA modules repository.

---

## Citation

If you use this tool in your research, please cite it as:

**Silva, J. M. S.** (2026). *NetLogo to Python Converter* [Software]. https://orcid.org/0009-0007-4716-3957
