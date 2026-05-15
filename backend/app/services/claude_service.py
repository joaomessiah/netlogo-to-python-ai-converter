import json
import uuid
import datetime
from typing import Dict, List
import anthropic
from app.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL


class _DateEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime.date, datetime.datetime)):
            return obj.isoformat()
        return super().default(obj)


def build_conversion_prompt(
    module_id: str,
    contributor: Dict,
    nassa_metadata: Dict,
    readme_text: str,
    netlogo_code: str,
    netlogo_structure: Dict,
) -> str:
    """Build the shared context passed to every per-file Claude call."""
    module_name = module_id.replace("-", "_").lower()
    full_name = contributor.get("full_name", "")
    email = contributor.get("email", "")
    orcid = contributor.get("orcid", "")
    current_version = nassa_metadata.get("moduleVersion", "1.0.0")

    return f"""
You are submitting a Python reimplementation of an existing NASSA NetLogo module to the NASSA library following Workflow B and the official NASSA guide (https://archaeology-abm.github.io/NASSA-hub/guide).

This is NOT a new module. It is a Python implementation added to an existing NASSA module.

---

## INPUT DATA

**Module ID:** {module_id}
**Module name (Python):** {module_name}

**Contributor:**
{json.dumps(contributor, indent=2, cls=_DateEncoder)}

**Existing NASSA.yml metadata:**
{json.dumps(nassa_metadata, indent=2, cls=_DateEncoder)}

**Existing README.md:**
{readme_text[:8000]}

**Parsed NetLogo structure:**
{json.dumps(netlogo_structure, indent=2, cls=_DateEncoder)}

**Original NetLogo source code:**
```netlogo
{netlogo_code}
```

---

## NASSA CODE STYLE RULES (apply to every Python file)

### CRITICAL — class design (AttributeError prevention, NO EXCEPTIONS)
1. **NEVER use `__slots__`** on any model class (Agent, Patch, Connection, Node, Breed, Link, or
   any other domain object). Slots prevent dynamic attribute assignment and cause
   `AttributeError: object has no attribute and no __dict__` at runtime.
2. **Declare EVERY attribute in `__init__`** before it is used anywhere else — even if the
   initial value is `None`, `0`, `""`, or `False`. Never set an attribute on an object for the
   first time outside `__init__`.
3. **Never use `typing.NamedTuple`, `collections.namedtuple`, or `dataclasses.dataclass(frozen=True)`**
   for mutable model objects.

- **File header block** at the very top (block comment): module name/version, author name/email/ORCID, creation date, references with URLs, list of replicated NetLogo procedures, Python dependencies.
- **Named constants** for every magic number, defined after imports.
- **Section separators**: `### ========== SECTION NAME ========== ###`
- **Class docstring** listing all attributes (name, type) and all methods (one-line description each).
- **Method docstrings**: what it does, each parameter with type, return type, which NetLogo procedure it replicates.
- **Inline `###` comments** on every logical step: what it does, why that Python construct was chosen, differences from NetLogo.
- Explicit, self-explanatory variable names.
- `pathlib.Path(__file__).parent` for all file paths — no hardcoded absolute paths.
- **External input files**: If the NetLogo model reads any external file (CSV, text, GIS,
  image, or any other format), generate the loading code but replace every literal path with
  the placeholder `"C:/Users/REPLACE THIS LINE WITH OWN FILE PATH"` and add a comment above:
      # TODO: Replace the path below with the actual path to your input file.
      # Example:  "C:/Users/YourName/Documents/data.csv"
      data_path = "C:/Users/REPLACE THIS LINE WITH OWN FILE PATH"
  Never hard-code a path from the NetLogo source. Never omit the loading logic — the user
  should only need to change the path, not rewrite the code.
- `matplotlib` for plots, `numpy` only when genuinely useful.
- Deterministic random seed where appropriate.
- **Visualise results faithfully**: match NetLogo colour schemes, line styles, marker shapes, plot types, axis labels, titles, legends. If NetLogo uses a 2-D world grid, render it with matplotlib using equivalent colours. If the model uses agent colours or breeds, map them to the same colours. Add a `visualise()` method that produces all plots and can be called standalone. Print a summary of key output statistics at the end of a run.

- **NetLogo colour conversion — CRITICAL**: NetLogo colours are integers 0–139. NEVER pass a raw integer to matplotlib. Always convert using the table below or the formula, and always use valid matplotlib colour specs (named string, hex string `'#RRGGBB'`, or float RGB tuple `(r, g, b)` with values 0.0–1.0):
  - NetLogo color 0 → `'black'`   (0,0,0)
  - NetLogo color 5 → `'gray'`    (128,128,128)
  - NetLogo color 9.9 → `'white'` (255,255,255)
  - NetLogo color 15 → `'red'`    (215,50,41)
  - NetLogo color 25 → `'orange'` (241,150,5)
  - NetLogo color 35 → `'brown'`  (157,110,72)
  - NetLogo color 45 → `'yellow'` (237,237,48)
  - NetLogo color 55 → `'green'`  (89,176,60)
  - NetLogo color 65 → `'lime'`   (84,227,174)
  - NetLogo color 75 → `'turquoise'` (44,189,226)
  - NetLogo color 85 → `'cyan'`   (39,155,204)
  - NetLogo color 95 → `'sky'`    (78,129,188)
  - NetLogo color 105 → `'blue'`  (52,93,169)
  - NetLogo color 115 → `'violet'` (123,79,164)
  - NetLogo color 125 → `'magenta'` (166,25,105)
  - NetLogo color 135 → `'pink'`  (224,126,149)
  - For any other integer N, compute: `base = (N // 10) * 10`, interpolate from the base colour toward white (N > base) or black (N < base).
  - Define a helper function `netlogo_color_to_hex(n: int) -> str` at the top of the file and use it everywhere a NetLogo colour is referenced.

---

## CONTRIBUTOR DETAILS (for updated files)

- Full name: {full_name}
- Email: {email}
- ORCID: {orcid}
- Current module version: {current_version} (increment minor for the new version)
"""


def _file_tasks(module_id: str) -> List[Dict]:
    module_name = module_id.replace("-", "_").lower()
    return [
        {
            "path": f"python_implementation/{module_name}_v01.py",
            "instruction": (
                "Generate the complete Python implementation script by translating the NetLogo source code. "
                "Apply ALL NASSA code style rules listed above. "
                "Include the visualise() method and result summary output. "
                "CRITICAL patch/grid indexing rule — NO EXCEPTIONS: "
                "Every place that converts a float world-coordinate to a patch index MUST "
                "apply modulo wrapping AFTER rounding, like this: "
                "  px = int(round(x)) % world_width  "
                "  py = int(round(y)) % world_height  "
                "Reason: rounding 99.7 gives 100, which is out of bounds on a 0-99 grid and "
                "raises IndexError. This must be done in _patch_ahead(), _get_patch_color(), "
                "_set_patch_color(), and ANY other method that indexes the patch grid. "
                "Never use bare `int(round(x))` as a grid index without this modulo wrap. "
                "CRITICAL visualisation rules: "
                "(1) The visualise() method must call plt.show() to display plots interactively — "
                "do NOT call fig.savefig() unless the caller explicitly passes a non-None save_path argument. "
                "(2) In the __main__ block, call model.visualise() with default arguments (no show=False) "
                "so that running the script directly always shows the plots on screen. "
                "(3) Never use matplotlib.use('Agg') or any non-interactive backend."
            ),
        },
        {
            "path": "python_implementation/documentation/tableOfContents.md",
            "instruction": (
                "Generate a tableOfContents.md listing all files inside python_implementation/: "
                "the main script, the notebook, any data files, and output images — each with a one-line description."
            ),
        },
        {
            "path": "NASSA.yml",
            "instruction": (
                "Return the COMPLETE updated NASSA.yml. Changes: "
                "(1) add a Python entry under `implementations` with language: Python, version: '1.0.0', and its dependencies; "
                "(2) add the contributor to `contributors` with role 'Author'; "
                "(3) increment `moduleVersion` by a minor version."
            ),
        },
        {
            "path": "CHANGELOG.md",
            "instruction": (
                "Return the COMPLETE updated CHANGELOG.md. Prepend a new entry for the new version: "
                "`- Addition of Python implementation`."
            ),
        },
        {
            "path": "README.md",
            "instruction": (
                "Return the COMPLETE updated README.md. Changes: "
                "(1) add the contributor as co-author in the byline; "
                "(2) add a '## Python Implementation' section with description, dependencies, "
                "link to demonstration.ipynb, and link to python_implementation/documentation/tableOfContents.md."
            ),
        },
        {
            "path": "documentation/tableOfContents.md",
            "instruction": (
                "Return the COMPLETE updated documentation/tableOfContents.md adding a link to the "
                "Python implementation documentation alongside the existing NetLogo link. "
                "If this file does not exist, create it from scratch."
            ),
        },
    ]


def _build_notebook(cells_text: str) -> str:
    """Parse ##CELL:type## delimited text and return a valid nbformat 4 JSON string."""
    cells = []
    current_type = None
    current_lines: List[str] = []

    for line in cells_text.splitlines():
        if line.strip() in ("##CELL:markdown##", "##CELL:code##"):
            if current_type is not None:
                source = "\n".join(current_lines).strip()
                cells.append(_make_cell(current_type, source))
            current_type = "markdown" if "markdown" in line else "code"
            current_lines = []
        else:
            current_lines.append(line)

    if current_type is not None:
        source = "\n".join(current_lines).strip()
        cells.append(_make_cell(current_type, source))

    notebook = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": cells,
    }
    return json.dumps(notebook, indent=1, ensure_ascii=False)


def _make_cell(cell_type: str, source: str) -> Dict:
    lines = [l + "\n" for l in source.splitlines()]
    if lines:
        lines[-1] = lines[-1].rstrip("\n")
    base = {"cell_type": cell_type, "id": str(uuid.uuid4()), "metadata": {}, "source": lines}
    if cell_type == "code":
        base["execution_count"] = None
        base["outputs"] = []
    return base


def _generate_single_file(client: anthropic.Anthropic, context: str, file_path: str, instruction: str) -> Dict:
    prompt = (
        context
        + f"\n\n---\n\n## YOUR TASK FOR THIS CALL\n\n"
        f"Generate ONLY the file at path `{file_path}`.\n\n"
        f"{instruction}\n\n"
        f"Return ONLY the raw file content — no JSON wrapper, no markdown fences, no explanation, "
        f"no preamble. Your response must begin with the very first character of the file."
    )

    with client.messages.stream(
        model=ANTHROPIC_MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        content = stream.get_final_message().content[0].text.strip()

    # strip accidental markdown fences (``` or ```python / ```json etc.)
    if content.startswith("```"):
        content = content.split("\n", 1)[-1]
        if content.endswith("```"):
            content = content.rsplit("```", 1)[0].strip()

    if file_path.endswith(".ipynb"):
        content = _build_notebook(content)

    return {"path": file_path, "content": content}


def call_claude(context: str, module_id: str) -> Dict:
    if not ANTHROPIC_API_KEY:
        raise EnvironmentError("Missing ANTHROPIC_API_KEY. Add it to backend/.env")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    files = []

    for task in _file_tasks(module_id):
        file_data = _generate_single_file(client, context, task["path"], task["instruction"])
        files.append(file_data)

    return {"files": files}


_FILE_LABELS: Dict[str, str] = {
    "_v01.py":                                          "Generating Python script",
    "python_implementation/documentation/tableOfContents.md": "Generating Python documentation index",
    "NASSA.yml":                                        "Updating NASSA.yml",
    "CHANGELOG.md":                                     "Updating CHANGELOG.md",
    "README.md":                                        "Updating README.md",
    "documentation/tableOfContents.md":                 "Updating documentation index",
}


def _task_label(path: str) -> str:
    for key, label in _FILE_LABELS.items():
        if path.endswith(key):
            return label
    return f"Generating {path}"


def build_quick_prompt(nlogo_code: str, netlogo_structure: Dict, stem: str) -> str:
    """Prompt for the Quick Convert path — standalone Python script, no NASSA metadata."""
    module_name = stem.replace("-", "_").lower()
    return f"""
You are converting a NetLogo model to a standalone, runnable Python script.

## NETLOGO SOURCE CODE
```netlogo
{nlogo_code}
```

## PARSED STRUCTURE
{json.dumps(netlogo_structure, indent=2, cls=_DateEncoder)}

## YOUR TASK
Generate a complete, standalone Python script named `{module_name}.py` that faithfully
replicates the behaviour of this NetLogo model and visualises ALL its outputs.

---

### CRITICAL — class design rules (AttributeError prevention)

These rules are NON-NEGOTIABLE. Violating any of them causes AttributeError at runtime.

1. **NEVER use `__slots__`** on any model class (Agent, Patch, Connection, Node, Link, or any
   other domain object). Slots prevent dynamic attribute assignment and will cause
   `AttributeError: object has no attribute '...' and no __dict__` the moment any code tries
   to set a new field.

2. **Declare EVERY attribute in `__init__`**, even if its initial value is `None`, `0`, `""`,
   or `False`. Never assign an attribute to an object for the first time outside of `__init__`.
   Wrong:
       class Connection:
           def __init__(self, a, b): self.a = a; self.b = b
       conn.color = "red"   # AttributeError if __slots__ is used or attr was never declared
   Correct:
       class Connection:
           def __init__(self, a, b):
               self.a = a; self.b = b
               self.color = ""   # declared here — safe to set anywhere later

3. **Never use `typing.NamedTuple`, `collections.namedtuple`, or `dataclasses.dataclass(frozen=True)`**
   for objects whose attributes are mutated after construction. Use plain classes only.

4. **Before every attribute access** (`obj.x`) ask: is `x` initialised in `__init__`? If not,
   add it there. Do a mental pass over every class before finalising the code.

---

### Code requirements
- Use only: Python standard library, `numpy`, `matplotlib`.
- One main model class with `setup()`, `step()`, `run()`, and `visualise()` methods.
- `visualise()` must display EVERY model output: spatial patch grids, agent paths, time-series
  plots, histograms, phase diagrams — whatever the model produces. Call `plt.show()` at the
  end. Never call `fig.savefig()` or set a non-interactive backend (`matplotlib.use('Agg')`).
- **Named constants** for every magic number (world size, tick count, colours, thresholds).
- **Section separators**: `### ========== SECTION NAME ========== ###`
- **Inline `###` comments** on every logical step explaining what it does and why.
- Deterministic random seed (`numpy.random.seed` or `random.seed`) so runs are reproducible.

### CRITICAL — patch/grid indexing (NO EXCEPTIONS)
Every coordinate-to-index conversion MUST apply modulo wrapping AFTER rounding:
    px = int(round(x)) % world_width
    py = int(round(y)) % world_height
This prevents IndexError when rounding pushes a coordinate to exactly world_width/height.
Apply in every method that indexes the patch grid.

### NetLogo colour conversion
NetLogo colours are integers 0–139. Define a helper at the top:
    def netlogo_color_to_hex(n: int) -> str: ...
and use it everywhere. Never pass a raw integer to matplotlib.

### External files and paths
If the NetLogo model reads any external file (CSV, text, GIS, image, or any other format),
generate the file-loading code but replace every literal path with the placeholder string
`"C:/Users/REPLACE THIS LINE WITH OWN FILE PATH"` and add a comment directly above it:
    # TODO: Replace the path below with the actual path to your input file.
    # Example:  "C:/Users/YourName/Documents/data.csv"
    data_path = "C:/Users/REPLACE THIS LINE WITH OWN FILE PATH"
Never hard-code an absolute path from the NetLogo source. Never skip the loading logic —
always keep it present so the user only needs to update the path, not rewrite the code.

### Entry point
End the file with:
    if __name__ == "__main__":
        model = {module_name.title().replace("_", "")}Model()
        model.run()
        model.visualise()

Return ONLY the raw Python source — no markdown fences, no explanation.
"""


def call_claude_quick(nlogo_code: str, netlogo_structure: Dict, stem: str) -> str:
    """Single Claude call for Quick Convert — returns the Python source as a string."""
    if not ANTHROPIC_API_KEY:
        raise EnvironmentError("Missing ANTHROPIC_API_KEY. Add it to backend/.env")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    prompt = build_quick_prompt(nlogo_code, netlogo_structure, stem)

    with client.messages.stream(
        model=ANTHROPIC_MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        content = stream.get_final_message().content[0].text.strip()

    if content.startswith("```"):
        content = content.split("\n", 1)[-1]
        if content.endswith("```"):
            content = content.rsplit("```", 1)[0].strip()

    return content


def call_claude_streaming(context: str, module_id: str):
    """Generator that yields (event, data) tuples while generating each file.

    Events:
      ("status",      str)           — human-readable step description
      ("file_done",   {"path": str}) — one file finished
      ("files_ready", {"files": []}) — all files finished
    """
    if not ANTHROPIC_API_KEY:
        raise EnvironmentError("Missing ANTHROPIC_API_KEY. Add it to backend/.env")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    files = []

    for task in _file_tasks(module_id):
        label = _task_label(task["path"])
        yield "status", f"{label}…"
        file_data = _generate_single_file(client, context, task["path"], task["instruction"])
        files.append(file_data)
        yield "file_done", {"path": task["path"]}

    yield "files_ready", {"files": files}
