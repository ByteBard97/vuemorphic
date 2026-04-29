import json
import subprocess
from pathlib import Path

FIXTURE_DIR = Path("tests/fixtures")
SCRIPT = Path("phase_a_scripts/extract_ast.ts")


TSCONFIG = Path("phase_a_scripts/tsconfig.json")


def run_extract(source_root: Path, out_path: Path) -> dict:
    result = subprocess.run(
        ["npx", "tsx", str(SCRIPT),
         "--tsconfig", str(TSCONFIG),
         "--source-root", str(source_root),
         "--out", str(out_path)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, f"extract_ast.ts failed:\n{result.stderr}"
    return json.loads(out_path.read_text())


def test_extracts_react_components(tmp_path):
    """Extract React components from simple.jsx fixture."""
    data = run_extract(FIXTURE_DIR, tmp_path / "manifest.json")
    node_ids = list(data["nodes"].keys())
    assert "Button" in node_ids, f"Button not found in {node_ids}"
    assert "Card" in node_ids, f"Card not found in {node_ids}"


def test_react_components_have_correct_kind(tmp_path):
    """Extracted React components have node_kind='react_component'."""
    data = run_extract(FIXTURE_DIR, tmp_path / "manifest.json")
    button = data["nodes"].get("Button")
    assert button is not None
    assert button["node_kind"] == "react_component"


def test_react_component_source_text_present(tmp_path):
    """Extracted nodes include source_text."""
    data = run_extract(FIXTURE_DIR, tmp_path / "manifest.json")
    button = data["nodes"]["Button"]
    assert button.get("source_text"), "source_text should be populated"
    assert "label" in button["source_text"], "Button source should contain prop name"


def test_component_line_numbers_present(tmp_path):
    """Extracted nodes include line_start and line_end."""
    data = run_extract(FIXTURE_DIR, tmp_path / "manifest.json")
    button = data["nodes"]["Button"]
    assert button.get("line_start", 0) > 0, "line_start should be set"
    assert button.get("line_end", 0) >= button["line_start"], "line_end >= line_start"


def test_manifest_has_metadata(tmp_path):
    data = run_extract(FIXTURE_DIR, tmp_path / "manifest.json")
    assert data["version"] == "1.0"
    assert "generated_at" in data
    assert "source_repo" in data
