# NetLogo to Python Converter — Setup & Usage Guide

This guide will walk you through **every step** needed to install and run the NetLogo to Python Converter.

---

## What This Tool Does

The **NetLogo to Python Converter** is a web application that uses artificial intelligence (Claude AI by Anthropic) to automatically convert NetLogo simulation models into Python code.

It has two modes:

| Mode | What it does |
|---|---|
| **NASSA Module** | Converts a NetLogo model hosted on GitHub (in the NASSA library) into a full Python implementation, including updated documentation files. |
| **Quick Convert** | Converts any `.nlogo` file you have on your computer into a standalone Python script. Faster and simpler. |

---

## What You Will Need

Before you begin, make sure you have:

- A computer running **Windows 10 or Windows 11**
- An internet connection
- The **project folder** (the folder named `NASSA-ai-converter`) — provided to you as a ZIP file or already on your computer
- An **Anthropic API key** — explained in [Step 3](#step-3-get-your-anthropic-api-key)

---

## Step 1 — Install Python

Python is the programming language the tool runs on. You need to install it once.

1. Open your web browser (Chrome, Edge, Firefox, etc.)
2. Go to: **https://www.python.org/downloads/**
3. Click the large yellow button that says **"Download Python 3.x.x"** (the exact number does not matter, as long as it starts with 3)
4. Once the file downloads, **double-click** it to open the installer
5. ⚠️ **IMPORTANT**: On the very first screen of the installer, tick the checkbox that says **"Add Python to PATH"** — this is critical, do not skip it
6. Click **"Install Now"**
7. Wait for the installation to finish, then click **"Close"**

To verify Python installed correctly:
1. Press the **Windows key** on your keyboard and type `cmd`, then press **Enter** — this opens the Command Prompt (a black window where you type commands)
2. Type the following and press **Enter**:
   ```
   python --version
   ```
3. You should see something like `Python 3.12.0`. If you do, Python is installed correctly.

---

## Step 2 — Get the Project Folder

If you received a **ZIP file**:

1. Find the ZIP file (it may be called `NASSA-ai-converter.zip` or similar)
2. Right-click it and choose **"Extract All…"**
3. Choose a location you can easily find, such as your **Desktop** or **Documents** folder
4. Click **"Extract"**

You should now have a folder called `NASSA-ai-converter` containing these sub-folders:
```
NASSA-ai-converter/
  backend/
  frontend/
  output/
  HOW_TO_RUN.md   ← this file
```

---

## Step 3 — Get Your Anthropic API Key

The tool uses Claude AI (made by Anthropic) to generate the Python code. You need your own API key to use it. Think of an API key as a personal password that identifies you to the AI service.

> **Note:** Using the API key costs money based on usage. Check Anthropic's pricing at https://www.anthropic.com/pricing before you start.

**How to get an API key:**

1. Open your browser and go to: **https://console.anthropic.com/**
2. Click **"Sign Up"** if you don't have an account, or **"Log In"** if you do
3. After logging in, look at the left sidebar and click **"API Keys"**
4. Click the **"Create Key"** button
5. Give your key a name (e.g., `NetLogo Converter`) — this is just for your own reference
6. Click **"Create Key"**
7. A long string of characters will appear (it starts with `sk-ant-api03-...`). **Copy this immediately** — you will not be able to see it again. You can paste it into a text file temporarily to save it.

---

## Step 4 — Add Your API Key to the Project

Now you need to tell the project to use your API key.

1. Open the `NASSA-ai-converter` folder
2. Open the `backend` folder inside it
3. Look for a file named **`.env`**

   > If you cannot see it: In Windows File Explorer, click the **"View"** tab at the top, then tick **"Hidden items"** — the `.env` file may be hidden.

4. Right-click the `.env` file and choose **"Open with"** → **"Notepad"**
5. You will see two lines that look like this:
   ```
   ANTHROPIC_API_KEY=your_claude_api_key_here
   ANTHROPIC_MODEL=claude-opus-4-7
   ```
6. Replace `your_claude_api_key_here` with the API key you copied in Step 3. The result should look like:
   ```
   ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxx
   ANTHROPIC_MODEL=claude-opus-4-7
   ```
   ⚠️ Do not add spaces around the `=` sign. Do not add quotation marks.
7. Save the file: press **Ctrl + S**, then close Notepad.

---

## Step 5 — Install the Required Libraries

The tool depends on several software libraries. You need to install them once.

### 5a — Open a terminal in the backend folder

1. Open the `NASSA-ai-converter` folder in File Explorer
2. Open the `backend` folder inside it
3. Click on the **address bar** at the top of the File Explorer window (the bar that shows the folder path, e.g. `C:\Users\YourName\Desktop\NASSA-ai-converter\backend`)
4. The address bar will become editable. Type `cmd` and press **Enter**
5. A black Command Prompt window will open, already positioned inside the `backend` folder

### 5b — Create a virtual environment

A virtual environment is an isolated space where the tool's libraries are installed, separate from everything else on your computer.

In the Command Prompt window, type the following and press **Enter**:
```
python -m venv .venv
```
Wait a few seconds. Nothing dramatic will happen — that is normal.

### 5c — Activate the virtual environment

Type the following and press **Enter**:
```
.venv\Scripts\activate
```
You will notice the prompt now shows `(.venv)` at the beginning of the line. This means the virtual environment is active. 

### 5d — Install the libraries

Type the following and press **Enter**:
```
pip install -r requirements.txt
```
This will download and install all the required libraries. It may take 1–3 minutes. You will see a lot of text scrolling by — this is normal. Wait until the prompt returns (showing `(.venv)` again).

---

## Step 6 — Start the Backend Server

The backend is the "engine" of the tool. It must be running in the background while you use the web app.

> ⚠️ **Important:** Keep this Command Prompt window open the entire time you use the tool. If you close it, the tool will stop working.

1. Make sure you are in the `backend` folder with the virtual environment active (you should see `(.venv)` at the start of the line — if not, repeat Step 5a and 5c)
2. Type the following and press **Enter**:
   ```
   uvicorn app.main:app --reload
   ```
3. After a few seconds, you should see output similar to:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
   INFO:     Started reloader process
   INFO:     Started server process
   INFO:     Waiting for application startup.
   INFO:     Application startup complete.
   ```
4. The server is now running. **Leave this window open.**

---

## Step 7 — Open the Web App

1. Open the `NASSA-ai-converter` folder in File Explorer
2. Open the `frontend` folder
3. Double-click the file named **`index.html`**
4. It will open in your default web browser
5. You should see the **NetLogo to Python Converter** interface

> **Tip:** You can bookmark this page in your browser so you can open it easily in the future — just make sure to start the backend server (Step 6) first each time.

---

## Step 8 — Using the Tool

### Option A: NASSA Module (tab on the left)

Use this when you have the link to a NetLogo model hosted in the NASSA GitHub repository.

1. Click the **"NASSA Module"** tab if it is not already selected
2. Fill in all the fields:
   - **Full name** — your full name (e.g. `Jane Doe`)
   - **Email** — your email address
   - **NASSA module GitHub link** — paste the full URL of the module page on GitHub (e.g. `https://github.com/Archaeology-ABM/NASSA-modules/tree/main/2022-DAEMS-001`)
   - **Surname** — your last name
   - **ORCID** — your ORCID identifier, if you have one (optional — leave blank if not)
3. Click **"Generate Python implementation"**
4. A log panel will appear below the button showing each step as it happens (e.g. "Cloning repository…", "Generating Python script…"). This may take **3 to 10 minutes** depending on the size of the model — this is normal
5. When finished, a **"Download ZIP"** button will appear. Click it to download a ZIP file containing the full Python implementation and updated documentation

### Option B: Quick Convert (tab on the right)

Use this when you have a `.nlogo` file on your computer and want a standalone Python script quickly — no account information required.

1. Click the **"Quick Convert"** tab
2. Either:
   - **Drag** your `.nlogo` file from File Explorer and **drop** it onto the grey dashed area, or
   - Click inside the grey dashed area to open a file browser, then select your `.nlogo` file
3. Your file name will appear in a chip below the drop zone
4. Click **"Convert to Python"**
5. The log panel will show progress. This usually takes **1 to 3 minutes**
6. When finished, a **"Download filename.py"** button will appear. Click it to download your Python script

> **Note:** If the original NetLogo model reads data from external files (such as CSV spreadsheets or images), the generated Python code will include a placeholder where you need to enter your own file path. Look for comments in the code that say:
> ```python
> # TODO: Replace the path below with the actual path to your input file.
> data_path = "C:/Users/REPLACE THIS LINE WITH OWN FILE PATH"
> ```
> Open the downloaded `.py` file in Notepad or any text editor and replace `C:/Users/REPLACE THIS LINE WITH OWN FILE PATH` with the actual location of your file on your computer.

---

## Step 9 — Running the Tool Again in the Future

Each time you want to use the tool again after restarting your computer:

1. Open File Explorer and navigate to `NASSA-ai-converter\backend`
2. Click the address bar, type `cmd`, and press **Enter**
3. In the Command Prompt, type:
   ```
   .venv\Scripts\activate
   ```
   then press **Enter**
4. Then type:
   ```
   uvicorn app.main:app --reload
   ```
   then press **Enter**
5. Open `NASSA-ai-converter\frontend\index.html` in your browser

You do **not** need to repeat Steps 1–5 (installing Python and libraries) — those only need to be done once.

---

## Troubleshooting

### The browser shows a blank page or "Cannot connect"
- Make sure the backend server is running (Step 6). The Command Prompt window must be open and showing the `Uvicorn running` message.

### The log panel shows an error mentioning "API key"
- Open `backend\.env` in Notepad and check that your API key is entered correctly, with no spaces or extra characters.
- Make sure you saved the `.env` file after editing it.

### The Command Prompt says `python` is not recognised
- Python was not added to PATH during installation. Uninstall Python and re-install it, making sure to tick **"Add Python to PATH"** on the first screen of the installer.

### The Command Prompt says `.venv\Scripts\activate` is not recognised
- You may not be in the `backend` folder. Check that the Command Prompt line shows the path to the `backend` folder (e.g. `C:\Users\YourName\Desktop\NASSA-ai-converter\backend>`). If not, close the window and repeat Step 5a.

### The conversion runs for a very long time without finishing
- Large NetLogo models can take up to 10 minutes. Be patient and keep the browser tab and Command Prompt window open.
- If it has been more than 15 minutes, press **Ctrl + C** in the Command Prompt to stop the server, then restart it (Step 6) and try again.

### I accidentally closed the Command Prompt window
- Simply follow Step 9 to restart the server.

---

## Summary Checklist

Use this checklist every time you set up for the first time:

- [ ] Python installed with "Add to PATH" ticked
- [ ] Project folder extracted to an accessible location
- [ ] Anthropic API key obtained and pasted into `backend\.env`
- [ ] Virtual environment created (`python -m venv .venv`)
- [ ] Libraries installed (`pip install -r requirements.txt`)
- [ ] Backend server started (`uvicorn app.main:app --reload`)
- [ ] `frontend\index.html` opened in browser

---

*For questions or issues, contact the tool developer.*
