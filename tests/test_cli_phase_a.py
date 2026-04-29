import json
import subprocess
from pathlib import Path


def test_phase_a_smoke(tmp_path):
    """Run `vuemorphic phase-a` against the simple JSX fixture; verify manifest + skeletons."""
    # Set up source repo with the fixture file
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    (source_dir / "simple.jsx").write_text(
        (Path("tests/fixtures/simple.jsx")).read_text()
    )

    target_dir = tmp_path / "output-vue"
    target_dir.mkdir()
    (target_dir / "package.json").write_text(json.dumps({
        "name": "test-vue", "version": "0.0.1",
        "dependencies": {"vue": "^3.4.0", "typescript": "^5.0.0"},
    }))
    (target_dir / "tsconfig.json").write_text(json.dumps({
        "compilerOptions": {"strict": True, "module": "ESNext"},
    }))
    (target_dir / "src").mkdir()
    (target_dir / "src" / "components").mkdir()

    config = {
        "source_repo": str(source_dir),
        "target_repo": str(target_dir),
        "source_language": "react",
        "target_language": "vue",
        "tsconfig": "phase_a_scripts/tsconfig.json",
        "package_inventory": ["vue", "typescript"],
        "architectural_decisions": {
            "state_management": "pinia",
            "component_api": "composition",
            "styling": "scoped_css",
        },
        "model_tiers": {
            "haiku": "claude-haiku-4-5-20251001",
            "sonnet": "claude-sonnet-4-6",
        },
        "max_attempts": {"haiku": 1, "sonnet": 1},
        "parallelism": 1,
    }
    config_path = tmp_path / "vuemorphic.config.json"
    config_path.write_text(json.dumps(config))
    manifest_path = tmp_path / "manifest.json"
    db_path = tmp_path / "test.db"

    result = subprocess.run(
        [
            "uv", "run", "vuemorphic", "phase-a",
            "--config", str(config_path),
            "--manifest-out", str(manifest_path),
            "--db", str(db_path),
            "--heuristic-tiers",
        ],
        capture_output=True, text=True,
        cwd=str(Path(__file__).parent.parent),
    )
    assert result.returncode == 0, f"phase-a failed:\n{result.stderr}\n{result.stdout}"

    assert manifest_path.exists(), "manifest.json not written"
    data = json.loads(manifest_path.read_text())
    assert len(data["nodes"]) > 0, "manifest has no nodes"

    # Check that React components were extracted (Button and Card)
    node_ids = list(data["nodes"].keys())
    assert "Button" in node_ids, f"Button not found in {node_ids}"
    assert "Card" in node_ids, f"Card not found in {node_ids}"

    # Check that Vue skeletons were created
    components_dir = target_dir / "src" / "components"
    assert (components_dir / "Button.vue").exists(), "Button.vue skeleton not created"
    assert (components_dir / "Card.vue").exists(), "Card.vue skeleton not created"

    # Check skeleton has TODO markers (proves skeleton was written, not just empty)
    button_content = (components_dir / "Button.vue").read_text()
    assert "TODO(vuemorphic)" in button_content, "Button.vue has no TODO markers"

    # Check DB was created
    assert db_path.exists(), "SQLite DB not created"
