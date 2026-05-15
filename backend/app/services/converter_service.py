import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, Optional

from app.config import OUTPUT_DIR
from app.services.github_service import clone_github_module
from app.services.netlogo_parser import (
    find_first_file,
    read_text,
    load_yaml,
    extract_netlogo_code,
    parse_netlogo_structure,
)
from app.services.claude_service import (
    build_conversion_prompt,
    call_claude,
    call_claude_streaming,
    call_claude_quick,
)


def write_generated_files(module_path: Path, generated: Dict) -> None:
    for file_info in generated.get("files", []):
        relative_path = file_info["path"]
        content = file_info["content"]

        output_path = module_path / relative_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")


def zip_module(module_path: Path, output_zip: Path) -> None:
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in module_path.rglob("*"):
            if file.is_file():
                zipf.write(file, file.relative_to(module_path.parent))


def convert_existing_nassa_module(
    module_link: str,
    full_name: str,
    email: str,
    surname: str,
    orcid: Optional[str] = "",
) -> Dict:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        module_path = clone_github_module(module_link, tmp_path)
        module_id = module_path.name

        nassa_yml_path = find_first_file(module_path, "NASSA.yml")
        readme_path = find_first_file(module_path, "README.md")
        nlogo_path = find_first_file(module_path, "*.nlogo")

        if not nlogo_path:
            raise FileNotFoundError("No .nlogo file found in this NASSA module.")

        nassa_metadata = load_yaml(nassa_yml_path)
        readme_text = read_text(readme_path)
        nlogo_text = read_text(nlogo_path)

        netlogo_code = extract_netlogo_code(nlogo_text)
        netlogo_structure = parse_netlogo_structure(netlogo_code)

        contributor = {
            "full_name": full_name,
            "email": email,
            "surname": surname,
            "orcid": orcid or "",
            "role": "Python implementation contributor",
        }

        prompt = build_conversion_prompt(
            module_id=module_id,
            contributor=contributor,
            nassa_metadata=nassa_metadata,
            readme_text=readme_text,
            netlogo_code=netlogo_code,
            netlogo_structure=netlogo_structure,
        )

        generated = call_claude(prompt, module_id)
        write_generated_files(module_path, generated)

        final_module_dir = OUTPUT_DIR / module_id
        if final_module_dir.exists():
            shutil.rmtree(final_module_dir)

        shutil.copytree(module_path, final_module_dir)

        output_zip = OUTPUT_DIR / f"{module_id}_python_implementation.zip"
        if output_zip.exists():
            output_zip.unlink()

        zip_module(final_module_dir, output_zip)

        return {
            "module_id": module_id,
            "zip_filename": output_zip.name,
            "zip_path": str(output_zip),
        }


def stream_convert_nassa_module(
    module_link: str,
    full_name: str,
    email: str,
    surname: str,
    orcid: Optional[str] = "",
):
    """Generator that yields (event, data) tuples for SSE streaming.

    Events:
      ("status", str)   — progress message
      ("done",   dict)  — final result with module_id, zip_filename, download_url
    Raises on any error so the caller can emit an error event.
    """
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        yield "status", "Cloning repository…"
        module_path = clone_github_module(module_link, tmp_path)
        module_id = module_path.name

        yield "status", "Reading module files…"
        nassa_yml_path = find_first_file(module_path, "NASSA.yml")
        readme_path    = find_first_file(module_path, "README.md")
        nlogo_path     = find_first_file(module_path, "*.nlogo")

        if not nlogo_path:
            raise FileNotFoundError("No .nlogo file found in this NASSA module.")

        nassa_metadata = load_yaml(nassa_yml_path)
        readme_text    = read_text(readme_path)
        nlogo_text     = read_text(nlogo_path)

        yield "status", "Parsing NetLogo model…"
        netlogo_code      = extract_netlogo_code(nlogo_text)
        netlogo_structure = parse_netlogo_structure(netlogo_code)

        contributor = {
            "full_name": full_name,
            "email":     email,
            "surname":   surname,
            "orcid":     orcid or "",
            "role":      "Python implementation contributor",
        }

        prompt = build_conversion_prompt(
            module_id=module_id,
            contributor=contributor,
            nassa_metadata=nassa_metadata,
            readme_text=readme_text,
            netlogo_code=netlogo_code,
            netlogo_structure=netlogo_structure,
        )

        files: list = []
        for event, data in call_claude_streaming(prompt, module_id):
            if event == "status":
                yield "status", data
            elif event == "files_ready":
                files = data["files"]

        yield "status", "Writing generated files…"
        write_generated_files(module_path, {"files": files})

        final_module_dir = OUTPUT_DIR / module_id
        if final_module_dir.exists():
            shutil.rmtree(final_module_dir)
        shutil.copytree(module_path, final_module_dir)

        output_zip = OUTPUT_DIR / f"{module_id}_python_implementation.zip"
        if output_zip.exists():
            output_zip.unlink()

        yield "status", "Packaging ZIP…"
        zip_module(final_module_dir, output_zip)

        yield "done", {
            "module_id":    module_id,
            "zip_filename": output_zip.name,
            "download_url": f"/download/{output_zip.name}",
        }


def stream_quick_convert(nlogo_content: str, original_filename: str):
    """Generator for Quick Convert — yields (event, data) tuples.

    Events:
      ("status", str)  — progress message
      ("done",   dict) — filename and download_url of the generated .py file
    """
    stem = Path(original_filename).stem
    safe_stem = re.sub(r"[^\w-]", "_", stem).strip("_") or "model"

    yield "status", "Parsing NetLogo model…"
    netlogo_code      = extract_netlogo_code(nlogo_content)
    netlogo_structure = parse_netlogo_structure(netlogo_code)

    yield "status", "Generating Python script…"
    python_content = call_claude_quick(netlogo_code, netlogo_structure, safe_stem)

    output_filename = f"{safe_stem}.py"
    output_path = OUTPUT_DIR / output_filename
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path.write_text(python_content, encoding="utf-8")

    yield "done", {
        "filename":     output_filename,
        "download_url": f"/download/py/{output_filename}",
    }
