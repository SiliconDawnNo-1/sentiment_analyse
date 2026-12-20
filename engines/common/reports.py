from pathlib import Path
from engines.contracts.settings import get_settings
from engines.contracts.agent_rules import ROLE_KEY

def get_output_dir(task_id: str, role: ROLE_KEY) -> str:
    runtime_base = Path(get_settings().RUNTIME_DIR)
    return str(runtime_base / f"{task_id}/{role}")

def save_report(
    output_dir: str | Path,
    filename: str,
    content: str,
) -> Path:
    target_path = Path(output_dir) / filename
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")
    return target_path
