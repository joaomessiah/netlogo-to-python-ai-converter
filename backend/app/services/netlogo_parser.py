import re
from pathlib import Path
from typing import Dict, List, Optional
import yaml


def find_first_file(root: Path, pattern: str) -> Optional[Path]:
    matches = list(root.rglob(pattern))
    return matches[0] if matches else None


def read_text(path: Optional[Path]) -> str:
    if not path or not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="ignore")


def load_yaml(path: Optional[Path]) -> Dict:
    if not path or not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def extract_netlogo_code(nlogo_text: str) -> str:
    """
    NetLogo .nlogo files contain code, interface, plots, shapes, etc.
    The code section usually comes before @#$#@#$#@.
    """
    separator = "@#$#@#$#@"
    return nlogo_text.split(separator)[0].strip()


def extract_block(pattern: str, text: str) -> List[str]:
    found = re.findall(pattern, text, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL)
    results = []

    for item in found:
        if isinstance(item, tuple):
            item = item[0]
        clean = item.replace("\n", " ").strip()
        clean = re.sub(r"\s+", " ", clean)
        results.append(clean)

    return results


def parse_netlogo_structure(code: str) -> Dict:
    procedures = []

    procedure_pattern = re.compile(
        r"(?im)^\s*to(?:-report)?\s+([A-Za-z0-9_\-?]+)(.*?)(?=^\s*to(?:-report)?\s+|\Z)",
        re.DOTALL | re.MULTILINE,
    )

    for match in procedure_pattern.finditer(code):
        name = match.group(1).strip()
        body = match.group(0).strip()
        is_reporter = body.lower().startswith("to-report")

        procedures.append({
            "name": name,
            "type": "reporter" if is_reporter else "procedure",
            "body": body,
        })

    return {
        "extensions": extract_block(r"extensions\s*\[(.*?)\]", code),
        "globals": extract_block(r"globals\s*\[(.*?)\]", code),
        "breeds": re.findall(r"(?im)^\s*breed\s*\[\s*(\S+)\s+(\S+)\s*\]", code),
        "directed_link_breeds": re.findall(r"(?im)^\s*directed-link-breed\s*\[\s*(\S+)\s+(\S+)\s*\]", code),
        "undirected_link_breeds": re.findall(r"(?im)^\s*undirected-link-breed\s*\[\s*(\S+)\s+(\S+)\s*\]", code),
        "turtles_own": extract_block(r"turtles-own\s*\[(.*?)\]", code),
        "patches_own": extract_block(r"patches-own\s*\[(.*?)\]", code),
        "links_own": extract_block(r"links-own\s*\[(.*?)\]", code),
        "procedures": procedures,
    }
