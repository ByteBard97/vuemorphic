"""Tier classification for conversion nodes.

Two modes:
  - heuristic (no API call): assigns haiku/sonnet based on complexity + BFS level
  - LLM-based: calls Claude Haiku to classify each node (requires ANTHROPIC_API_KEY)
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Union


# Heuristic thresholds
_SONNET_COMPLEXITY_THRESHOLD = 8   # cyclomatic_complexity ≥ this → sonnet
_SONNET_BFS_THRESHOLD = 2          # bfs_level ≥ this → sonnet (top-level screens)
_SONNET_SOURCE_LEN_THRESHOLD = 800 # source_text length ≥ this → sonnet


def _classify_node_heuristic(
    complexity: int,
    bfs_level: int | None,
    source_len: int,
    idioms: list[str],
) -> tuple[str, str]:
    """Return (tier, reason) for a single node."""
    reasons: list[str] = []

    if complexity >= _SONNET_COMPLEXITY_THRESHOLD:
        reasons.append(f"complexity={complexity}")
    if bfs_level is not None and bfs_level >= _SONNET_BFS_THRESHOLD:
        reasons.append(f"bfs_level={bfs_level}")
    if source_len >= _SONNET_SOURCE_LEN_THRESHOLD:
        reasons.append(f"source_len={source_len}")

    complex_idioms = {"async_await", "closure_capture", "map_usage", "render_props"}
    matched = complex_idioms & set(idioms)
    if matched:
        reasons.append(f"idioms={','.join(sorted(matched))}")

    if reasons:
        return "sonnet", "; ".join(reasons)
    return "haiku", "simple component"


def classify_manifest_heuristic(path: Union[Path, str]) -> None:
    """Classify all nodes in a DB or JSON manifest file using heuristic rules.

    Accepts either a .db SQLite file (from phase-a --db) or a .json manifest.
    Updates the file in-place.
    """
    path = Path(path)

    if path.suffix == ".db":
        _classify_db_heuristic(path)
    else:
        _classify_json_heuristic(path)


def _classify_db_heuristic(db_path: Path) -> None:
    """Update tier/tier_reason for all NOT_STARTED nodes in the SQLite DB."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT node_id, cyclomatic_complexity, bfs_level, "
            "length(source_text) as src_len, idioms_needed FROM nodes"
        )
        rows = cur.fetchall()
        for row in rows:
            idioms = json.loads(row["idioms_needed"] or "[]")
            tier, reason = _classify_node_heuristic(
                complexity=row["cyclomatic_complexity"] or 1,
                bfs_level=row["bfs_level"],
                source_len=row["src_len"] or 0,
                idioms=idioms,
            )
            cur.execute(
                "UPDATE nodes SET tier=?, tier_reason=? WHERE node_id=?",
                (tier, reason, row["node_id"]),
            )
        conn.commit()
    finally:
        conn.close()


def _classify_json_heuristic(manifest_path: Path) -> None:
    """Update tier/tier_reason for all nodes in a JSON manifest file."""
    with open(manifest_path) as f:
        data = json.load(f)

    for node_id, node in data["nodes"].items():
        idioms = node.get("idioms_needed") or []
        source_len = len(node.get("source_text") or "")
        tier, reason = _classify_node_heuristic(
            complexity=node.get("cyclomatic_complexity") or 1,
            bfs_level=node.get("bfs_level"),
            source_len=source_len,
            idioms=idioms,
        )
        node["tier"] = tier
        node["tier_reason"] = reason

    with open(manifest_path, "w") as f:
        json.dump(data, f, indent=2)


def classify_manifest(path: Union[Path, str], model: str) -> None:
    """Classify nodes using Claude (LLM-based). Requires ANTHROPIC_API_KEY."""
    import anthropic

    path = Path(path)

    if path.suffix == ".db":
        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            "SELECT node_id, source_text, cyclomatic_complexity, bfs_level, "
            "length(source_text) as src_len FROM nodes WHERE tier IS NULL"
        )
        rows = [dict(r) for r in cur.fetchall()]  # convert sqlite3.Row → dict so .get() works
    else:
        with open(path) as f:
            data = json.load(f)
        rows = [
            {"node_id": nid, **node}
            for nid, node in data["nodes"].items()
            if node.get("tier") is None
        ]
        conn = None

    client = anthropic.Anthropic()

    for row in rows:
        src = (row["source_text"] or "")[:400]
        prompt = (
            f"React component `{row['node_id']}` (complexity={row.get('cyclomatic_complexity', 1)}, "
            f"bfs_level={row.get('bfs_level')}, source_len={row.get('src_len', len(src))}).\n\n"
            f"Source:\n```jsx\n{src}\n```\n\n"
            "Reply with exactly one word: `haiku` or `sonnet`. "
            "Use `sonnet` if the component is complex (long, many states, intricate layout). "
            "Use `haiku` for simple components."
        )
        msg = client.messages.create(
            model=model,
            max_tokens=4,
            messages=[{"role": "user", "content": prompt}],
        )
        tier_raw = msg.content[0].text.strip().lower()
        tier = "sonnet" if "sonnet" in tier_raw else "haiku"
        reason = "llm classification"

        if conn:
            conn.execute(
                "UPDATE nodes SET tier=?, tier_reason=? WHERE node_id=?",
                (tier, reason, row["node_id"]),
            )
        else:
            data["nodes"][row["node_id"]]["tier"] = tier
            data["nodes"][row["node_id"]]["tier_reason"] = reason

    if conn:
        conn.commit()
        conn.close()
    else:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
