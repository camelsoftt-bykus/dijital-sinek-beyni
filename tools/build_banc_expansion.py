#!/usr/bin/env python3
"""Build a larger, reproducible BANC v888 subnetwork for Dijital Sinek Beyni.

Execution trigger marker: 2026-12-25 isolated data-build preparation.

Keeps every neuron/edge from the current application graph, then expands around
that graph using the official BANC v888 metadata and v2 edge list. The result
uses the same NPZ schema consumed by the browser worker.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.feather as feather
import pyarrow.ipc as ipc

# Must match the exact NPZ served to the live application by api/graph.js.
BASE_GRAPH_URL = os.environ.get("BASE_GRAPH_URL", (
    "https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/"
    "download/banc-expanded-v888-preview/banc-expanded-v888.npz"
    "?v=6ff5636d0c7b3d3d561f144e5edb0385e5b7c7f0"
))
GCS = (
    "https://storage.googleapis.com/"
    "lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888/"
)
META_URL = GCS + "banc_888_meta.feather"
EDGES_URL = GCS + "banc_888_edgelist_simple_v2.feather"
CATALOG_URL = "https://dijital-sinek-beyni-i80an9dew-camelsoftt-bykus.vercel.app/flywire-t45-v783.json"
OUT = Path(os.environ.get("OUTPUT_NPZ", "banc-expanded-v888.npz"))
SUMMARY = Path("banc-expanded-v888-summary.json")
# Conservative next-stage floors: +20% neurons and +33% directed edges.
# They are targets, not claims that every candidate will pass source/QA checks.
TARGET_NEURONS = int(os.environ.get("TARGET_NEURONS", "120000"))
TARGET_EDGES = int(os.environ.get("TARGET_EDGES", "2000000"))
ADD_BATCH = 2_500


def download(url: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        print(f"Using cached {path} ({path.stat().st_size:,} bytes)")
        return
    print(f"Downloading {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "DijitalSinekBeyni/1.0"})
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.unlink(missing_ok=True)
    try:
        with urllib.request.urlopen(request, timeout=300) as response, temporary.open("wb") as out:
            expected = response.headers.get("Content-Length")
            total = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
                total += len(chunk)
                if total and total % (32 * 1024 * 1024) < 1024 * 1024:
                    print(f"  downloaded {total:,} bytes")
        if total == 0:
            raise RuntimeError(f"Empty download: {url}")
        if expected is not None and total != int(expected):
            raise RuntimeError(
                f"Incomplete download for {url}: received {total:,} of {int(expected):,} bytes"
            )
        os.replace(temporary, path)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def sha256_file(path: Path) -> str:
    """Hash large source files incrementally without duplicating them in RAM."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def exact_uint64(series: pd.Series, label: str, allow_null: bool) -> np.ndarray:
    """Parse IDs without float-rounding large 64-bit root identifiers."""
    values = []
    for row, value in enumerate(series.tolist()):
        try:
            is_missing = bool(pd.isna(value))
        except (TypeError, ValueError):
            is_missing = False
        if is_missing:
            if allow_null:
                values.append(0)
                continue
            raise RuntimeError(f"{label}: null value at row {row}")
        if isinstance(value, (bool, np.bool_)):
            raise RuntimeError(f"{label}: boolean is not a valid integer ID at row {row}")
        if isinstance(value, (float, np.floating)):
            if not np.isfinite(value) or not float(value).is_integer() or abs(value) > 2**53:
                raise RuntimeError(f"{label}: unsafe/non-integral floating ID at row {row}")
            parsed = int(value)
        else:
            try:
                parsed = int(value)
            except (TypeError, ValueError, OverflowError) as exc:
                raise RuntimeError(f"{label}: invalid integer ID at row {row}: {value!r}") from exc
            if isinstance(value, str) and str(parsed) != value.strip():
                raise RuntimeError(f"{label}: non-canonical integer ID at row {row}: {value!r}")
        if parsed < 0 or parsed > np.iinfo(np.uint64).max:
            raise RuntimeError(f"{label}: ID outside uint64 range at row {row}")
        values.append(parsed)
    return np.asarray(values, dtype=np.uint64)


def exact_positive_weights(series: pd.Series, label: str) -> np.ndarray:
    """Require positive integral weights representable by the browser's int32 schema."""
    values = pd.to_numeric(series, errors="coerce").to_numpy(dtype=np.float64, na_value=np.nan)
    if not np.all(np.isfinite(values)):
        raise RuntimeError(f"{label}: null or non-numeric weights found")
    if np.any(values <= 0) or np.any(values != np.floor(values)):
        raise RuntimeError(f"{label}: weights must be positive whole numbers")
    if np.any(values > np.iinfo(np.int32).max):
        raise RuntimeError(f"{label}: weight exceeds the output int32 limit")
    return values.astype(np.int64)


def parse_proofread(series: pd.Series) -> np.ndarray:
    """Parse proofread flags explicitly; unknown strings must stop the build."""
    if pd.api.types.is_bool_dtype(series.dtype):
        return series.fillna(False).to_numpy(dtype=bool, copy=True)
    text = series.astype("string").fillna("").str.strip().str.lower()
    known_true = ("true", "t", "1", "1.0", "yes")
    known_false = ("false", "f", "0", "0.0", "no", "nan", "none", "")
    unknown = ~text.isin((*known_true, *known_false))
    if bool(unknown.any()):
        examples = text[unknown].value_counts().head(10).to_dict()
        raise RuntimeError(f"Unrecognized proofread values: {examples}")
    return text.isin(known_true).to_numpy(dtype=bool, copy=True)


def nodes_connected_to_base(
    n_nodes: int,
    edge_pre: np.ndarray,
    edge_post: np.ndarray,
    base_mask: np.ndarray,
    base_pre: np.ndarray,
    base_post: np.ndarray,
) -> tuple[np.ndarray, int, np.ndarray, np.ndarray]:
    """Return baseline-reachable nodes plus a multi-source BFS attachment tree."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import breadth_first_order, connected_components

    roots = np.flatnonzero(base_mask).astype(np.int32)
    if not len(roots):
        raise RuntimeError("No baseline neuron is present in the source graph")

    graph_pre = np.concatenate((
        edge_pre, base_pre, np.full(len(roots), n_nodes, dtype=np.int32)
    )).astype(np.int32, copy=False)
    graph_post = np.concatenate((edge_post, base_post, roots)).astype(np.int32, copy=False)
    adjacency = coo_matrix(
        (np.ones(len(graph_pre), dtype=np.uint8), (graph_pre, graph_post)),
        shape=(n_nodes + 1, n_nodes + 1),
    ).tocsr()
    component_count, labels = connected_components(
        adjacency, directed=False, return_labels=True
    )
    connected = labels[:n_nodes] == labels[n_nodes]

    # A virtual super-root connects all legacy neurons, so BFS is multi-source.
    # Sorting additions by this distance guarantees every selected neuron has
    # its attachment parent selected before it.
    order, predecessor = breadth_first_order(
        adjacency, i_start=n_nodes, directed=False, return_predecessors=True
    )
    distance = np.full(n_nodes + 1, -1, dtype=np.int32)
    distance[n_nodes] = 0
    for node in order[1:]:
        parent = int(predecessor[node])
        if parent < 0:
            raise RuntimeError("BFS attachment tree contains an unreachable predecessor")
        distance[node] = distance[parent] + 1
    return connected, int(component_count), predecessor[:n_nodes], distance[:n_nodes]



def flight_bridge_priority_scores(
    n_nodes: int,
    edge_pre: np.ndarray,
    edge_post: np.ndarray,
    edge_weights: np.ndarray,
    base_mask: np.ndarray,
    cell_types: np.ndarray,
    super_classes: np.ndarray,
    cell_classes: np.ndarray,
) -> np.ndarray:
    """Score candidates bridging baseline sensory/visual input to flight commands."""
    base_visual = base_mask & (
        np.isin(super_classes, ("sensory", "visual_projection"))
        | np.isin(cell_types, ("T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"))
    )
    base_commands = base_mask & (
        np.isin(super_classes, ("descending", "motor"))
        | (cell_classes == "wing_motor_neuron")
        | np.char.startswith(cell_types, "DNg02_")
    )
    incoming = np.zeros(n_nodes, dtype=np.int64)
    outgoing = np.zeros(n_nodes, dtype=np.int64)
    incoming_mask = base_visual[edge_pre] & ~base_mask[edge_post]
    np.add.at(incoming, edge_post[incoming_mask], edge_weights[incoming_mask])
    outgoing_mask = ~base_mask[edge_pre] & base_commands[edge_post]
    np.add.at(outgoing, edge_pre[outgoing_mask], edge_weights[outgoing_mask])
    return np.minimum(incoming, outgoing)


def mandatory_flight_bridge_edges(
    edge_pre: np.ndarray,
    edge_post: np.ndarray,
    edge_weights: np.ndarray,
    base_mask: np.ndarray,
    base_visual: np.ndarray,
    base_commands: np.ndarray,
) -> np.ndarray:
    """Keep the strongest visual-to-new and new-to-command edge per selected bridge node."""
    incoming_mask = base_visual[edge_pre] & ~base_mask[edge_post]
    outgoing_mask = ~base_mask[edge_pre] & base_commands[edge_post]
    best_incoming = np.zeros(len(base_mask), dtype=np.int64)
    best_outgoing = np.zeros(len(base_mask), dtype=np.int64)
    np.maximum.at(best_incoming, edge_post[incoming_mask], edge_weights[incoming_mask])
    np.maximum.at(best_outgoing, edge_pre[outgoing_mask], edge_weights[outgoing_mask])
    keep_incoming = incoming_mask & (edge_weights == best_incoming[edge_post])
    keep_outgoing = outgoing_mask & (edge_weights == best_outgoing[edge_pre])
    return keep_incoming | keep_outgoing


def mandatory_bfs_tree_edges(
    induced_keys: np.ndarray,
    edge_weights: np.ndarray,
    tree_nodes: np.ndarray,
    tree_parents: np.ndarray,
    n_nodes: int,
) -> np.ndarray:
    """Mark one real directed source edge for each BFS parent-child relation."""
    if len(tree_nodes) != len(tree_parents):
        raise RuntimeError("BFS tree node and parent arrays have different lengths")
    if np.any(tree_parents < 0) or np.any(tree_parents >= n_nodes):
        raise RuntimeError("A selected new neuron has no valid baseline attachment path")
    source_order = np.argsort(induced_keys, kind="stable")
    sorted_source_keys = induced_keys[source_order]
    forward_keys = tree_nodes.astype(np.int64) * n_nodes + tree_parents.astype(np.int64)
    reverse_keys = tree_parents.astype(np.int64) * n_nodes + tree_nodes.astype(np.int64)
    forward_pos = np.searchsorted(sorted_source_keys, forward_keys)
    reverse_pos = np.searchsorted(sorted_source_keys, reverse_keys)
    has_forward = forward_pos < len(sorted_source_keys)
    has_reverse = reverse_pos < len(sorted_source_keys)
    has_forward[has_forward] &= sorted_source_keys[forward_pos[has_forward]] == forward_keys[has_forward]
    has_reverse[has_reverse] &= sorted_source_keys[reverse_pos[has_reverse]] == reverse_keys[has_reverse]
    if np.any(~(has_forward | has_reverse)):
        raise RuntimeError("A BFS attachment relation has no matching directed source edge")
    forward_weight = np.zeros(len(tree_nodes), dtype=np.int64)
    reverse_weight = np.zeros(len(tree_nodes), dtype=np.int64)
    forward_weight[has_forward] = edge_weights[source_order[forward_pos[has_forward]]]
    reverse_weight[has_reverse] = edge_weights[source_order[reverse_pos[has_reverse]]]
    choose_forward = has_forward & (~has_reverse | (forward_weight >= reverse_weight))
    tree_edge_keys = np.where(choose_forward, forward_keys, reverse_keys)
    return np.isin(induced_keys, tree_edge_keys, assume_unique=False)


def find_column(frame: pd.DataFrame, candidates: tuple[str, ...], required=True):
    for name in candidates:
        if name in frame.columns:
            return name
    if required:
        raise RuntimeError(
            f"Required data column not found. Tried {candidates}; "
            f"available columns: {list(frame.columns)}"
        )
    return None


def strings(series: pd.Series | None, length: int, default="") -> np.ndarray:
    if series is None:
        return np.full(length, default, dtype=str)
    values = []
    for value in series.tolist():
        try:
            is_missing = bool(pd.isna(value))
        except (TypeError, ValueError):
            is_missing = False
        if is_missing:
            values.append(default)
        else:
            values.append(str(value))
    return np.asarray(values, dtype=str)


def preserve_baseline_soma_coordinates(candidate_xyz, baseline_xyz):
    """Keep existing application soma anchors in the immutable base prefix."""
    result = np.asarray(candidate_xyz).copy()
    if result.ndim != 2 or result.shape[1] != 3:
        raise RuntimeError("Candidate soma coordinates must have shape (neurons, 3)")
    if baseline_xyz is None:
        return result
    baseline = np.asarray(baseline_xyz)
    if baseline.ndim != 2 or baseline.shape[1] != 3:
        raise RuntimeError("Baseline soma coordinates must have shape (neurons, 3)")
    if len(baseline) > len(result):
        raise RuntimeError("Baseline soma coordinate count exceeds candidate neuron count")
    if baseline.dtype.kind not in "fiu" or np.isinf(baseline).any():
        raise RuntimeError("Baseline soma coordinates contain invalid values")
    result[:len(baseline)] = baseline
    return result

def soma_coordinates(meta: pd.DataFrame, length: int) -> np.ndarray:
    """Return BANC soma anchors in nanometres, preserving missing values as NaN."""
    # Only use coordinates whose units are explicit in the source column name.
    column = find_column(meta, ("root_position_nm",), required=False)
    result = np.full((length, 3), np.nan, dtype=np.float32)
    if column is None:
        print("No soma coordinate column found; exporting NaN coordinates")
        return result
    voxel_space = False
    for i, value in enumerate(meta[column].tolist()):
        try:
            is_missing = bool(pd.isna(value))
        except (TypeError, ValueError):
            is_missing = False
        if is_missing:
            continue
        if isinstance(value, dict):
            parts = [value.get(k) for k in ("x", "y", "z")]
        elif isinstance(value, str):
            import re
            parts = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", value)
        else:
            try:
                parts = np.asarray(value).reshape(-1).tolist()
            except Exception:
                continue
        if len(parts) < 3:
            continue
        try:
            xyz = np.asarray(parts[:3], dtype=np.float64)
        except (TypeError, ValueError):
            continue
        if not np.all(np.isfinite(xyz)):
            continue
        if voxel_space:
            xyz *= np.asarray((4.0, 4.0, 45.0))
        result[i] = xyz.astype(np.float32)
    valid = int(np.isfinite(result[:, 0]).sum())
    print(f"Soma coordinates: {valid:,}/{length:,} ({column}; {'voxel→nm' if voxel_space else 'nm'})")
    return result


def main():
    work = Path("banc-build-cache")
    work.mkdir(exist_ok=True)
    base_path = work / "current-subcircuit.npz"
    meta_path = work / "banc_888_meta.feather"
    edges_path = work / "banc_888_edgelist_simple_v2.feather"
    catalog_path = work / "flywire-t45-v783.json"

    base_override = os.environ.get("BASE_GRAPH_PATH")
    if base_override:
        import shutil
        source_base = Path(base_override)
        if not source_base.is_file() or source_base.stat().st_size == 0:
            raise RuntimeError(f"Configured baseline artifact is missing or empty: {source_base}")
        shutil.copyfile(source_base, base_path)
        base_graph_source = os.environ.get("BASE_GRAPH_SOURCE_LABEL", str(source_base))
        print(f"Using validated prior-stage baseline: {base_graph_source}")
    else:
        download(BASE_GRAPH_URL, base_path)
        base_graph_source = BASE_GRAPH_URL
    download(META_URL, meta_path)
    download(EDGES_URL, edges_path)
    download(CATALOG_URL, catalog_path)

    print("Reading current application graph")
    with np.load(base_path, allow_pickle=False) as z:
        raw_base_ids = np.asarray(z["root_id"])
        raw_base_pre = np.asarray(z["pre"])
        raw_base_post = np.asarray(z["post"])
        raw_base_w = np.asarray(z["w"])
        raw_base_soma = np.asarray(z["soma_xyz"]) if "soma_xyz" in z.files else None
        if any(array.dtype.kind not in "iu" for array in (
            raw_base_ids, raw_base_pre, raw_base_post, raw_base_w
        )):
            raise RuntimeError("Baseline IDs, edge indices, and weights must already be integer arrays")
        if np.any(raw_base_ids <= 0):
            raise RuntimeError("Baseline graph contains zero or negative neuron IDs")
        if np.any(raw_base_w < np.iinfo(np.int32).min) or np.any(raw_base_w > np.iinfo(np.int32).max):
            raise RuntimeError("Baseline signed weights are outside the int32 output range")
        if np.any(raw_base_pre < 0) or np.any(raw_base_post < 0):
            raise RuntimeError("Baseline graph contains negative edge indices")
        if np.any(raw_base_pre >= len(raw_base_ids)) or np.any(raw_base_post >= len(raw_base_ids)):
            raise RuntimeError("Baseline graph contains an out-of-range neuron index")
        base_ids = raw_base_ids.astype(np.uint64, copy=False)
        base_pre = raw_base_pre.astype(np.int64, copy=False)
        base_post = raw_base_post.astype(np.int64, copy=False)
        base_w = raw_base_w.astype(np.int64, copy=False)
        base_types = np.asarray(z["cell_type"]).astype(str)
        base_sides = np.asarray(z["side"]).astype(str)
        base_fafb = np.asarray(z["fafb_id"]).astype(str)
        base_regions = np.asarray(z["region"]).astype(str)
        base_super = np.asarray(z["super_class"]).astype(str)
        base_classes = np.asarray(z["cell_class"]).astype(str)
    if raw_base_soma is not None and (raw_base_soma.shape != (len(base_ids), 3) or raw_base_soma.dtype.kind not in "fiu" or np.isinf(raw_base_soma).any()):
        raise RuntimeError("Baseline soma_xyz must be a valid (neurons, 3) coordinate array")
    for field_name, field_values in (
        ("cell_type", base_types), ("side", base_sides), ("fafb_id", base_fafb),
        ("region", base_regions), ("super_class", base_super), ("cell_class", base_classes),
    ):
        if field_values.ndim != 1 or len(field_values) != len(base_ids):
            raise RuntimeError(f"Baseline metadata field {field_name} does not match neuron count")
    if TARGET_NEURONS <= 0 or TARGET_EDGES <= 0:
        raise RuntimeError("Expansion targets must be positive integers")
    if TARGET_NEURONS < len(base_ids) or TARGET_EDGES < len(base_pre):
        raise RuntimeError("Expansion targets cannot be lower than the immutable baseline")
    if len(base_pre) != len(base_post) or len(base_pre) != len(base_w):
        raise RuntimeError("Current graph edge arrays have inconsistent lengths")
    if len(np.unique(base_ids)) != len(base_ids) or np.any(base_ids == 0):
        raise RuntimeError("Current graph has duplicate or zero neuron IDs")
    if np.any(base_w < np.iinfo(np.int32).min) or np.any(base_w > np.iinfo(np.int32).max):
        raise RuntimeError("Current graph signed weights are outside the int32 output range")
    if len(np.unique(base_pre * max(1, len(base_ids)) + base_post)) != len(base_pre):
        raise RuntimeError("Current graph contains duplicate directed neuron pairs")
    if len(base_pre) and (
        base_pre.min() < 0 or base_post.min() < 0
        or base_pre.max() >= len(base_ids) or base_post.max() >= len(base_ids)
    ):
        raise RuntimeError("Current graph contains an out-of-range neuron index")

    print("Reading official BANC v888 metadata and memory-mapped edge batches")
    meta_table = feather.read_table(meta_path)
    edge_source = pa.memory_map(str(edges_path), "r")
    edge_reader = ipc.open_file(edge_source)
    meta_schema = {field.name: str(field.type) for field in meta_table.schema}
    edge_schema = {field.name: str(field.type) for field in edge_reader.schema}
    # Keep metadata resident (small), but never materialize the full edge table
    # as both an Arrow table and a Pandas frame.
    meta = meta_table.to_pandas(types_mapper=pd.ArrowDtype)
    edge_rows = sum(edge_reader.get_batch(i).num_rows for i in range(edge_reader.num_record_batches))
    source_audit = {
        "base_graph_url": base_graph_source,
        "base_graph_bytes": int(base_path.stat().st_size),
        "base_graph_sha256": sha256_file(base_path),
        "metadata_url": META_URL,
        "edge_list_url": EDGES_URL,
        "metadata_bytes": int(meta_path.stat().st_size),
        "edge_list_bytes": int(edges_path.stat().st_size),
        "metadata_sha256": sha256_file(meta_path),
        "edge_list_sha256": sha256_file(edges_path),
        "metadata_rows": int(len(meta)),
        "build_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "edge_rows": int(edge_rows),
        "metadata_columns": meta_schema,
        "edge_columns": edge_schema,
        "edge_read_mode": "memory-mapped Arrow record batches",
    }

    id_col = find_column(meta, ("banc_888_id", "root_888"))
    source_audit["metadata_id_column"] = id_col
    source_audit["metadata_null_id_rows"] = int(meta[id_col].isna().sum())
    def source_column(candidates):
        for name in candidates:
            if name in edge_schema:
                return name
        raise RuntimeError(f"Required edge column not found. Tried {candidates}; available columns: {list(edge_schema)}")
    pre_col = source_column(("pre", "pre_pt_root_id", "pre_root_id"))
    post_col = source_column(("post", "post_pt_root_id", "post_root_id"))
    weight_col = source_column(("count", "n", "syn_count", "weight"))

    meta_ids = exact_uint64(meta[id_col], f"metadata {id_col}", allow_null=True)
    source_audit["metadata_zero_id_rows"] = int(np.count_nonzero(meta_ids == 0) - source_audit["metadata_null_id_rows"])
    valid_meta = meta_ids != 0
    meta = meta.loc[valid_meta].copy().reset_index(drop=True)
    meta_ids = meta_ids[valid_meta]
    duplicate_mask = pd.Series(meta_ids).duplicated(keep=False)
    duplicate_count = int(duplicate_mask.sum())
    if duplicate_count:
        duplicate_rows = meta.loc[duplicate_mask.to_numpy()].copy()
        print("Metadata has " + format(duplicate_count, ",") + " rows with repeated root IDs")
        print("Metadata columns: " + str(list(meta.columns)))
        print(duplicate_rows.head(12).to_string(index=False))
        raise RuntimeError("Inspect repeated root IDs before selecting canonical metadata")
    base_missing_mask = ~np.isin(base_ids, meta_ids)
    if np.any(base_missing_mask):
        missing_base_indices = np.flatnonzero(base_missing_mask)
        print("Preserving " + format(len(missing_base_indices), ",") + " legacy neurons absent from current BANC annotations")
        missing_rows = pd.DataFrame({column: [np.nan] * len(missing_base_indices) for column in meta.columns})
        missing_rows[id_col] = base_ids[missing_base_indices]
        fallback_columns = {
            "root_888": base_ids, "cell_type": base_types, "side": base_sides,
            "region": base_regions, "super_class": base_super, "cell_class": base_classes,
            "fafb_match": base_fafb, "fafb_id": base_fafb,
        }
        for column, values in fallback_columns.items():
            if column in missing_rows.columns:
                missing_rows[column] = values[missing_base_indices]
        meta = pd.concat((meta, missing_rows), ignore_index=True)
        meta_ids = exact_uint64(meta[id_col], f"metadata {id_col}", allow_null=True)
    id_to_idx = {int(root): i for i, root in enumerate(meta_ids)}
    base_idx = np.fromiter((id_to_idx[int(root)] for root in base_ids), dtype=np.int32)
    base_mask = np.zeros(len(meta_ids), dtype=bool)
    base_mask[base_idx] = True
    proofread_col = find_column(meta, ("proofread",), required=False)
    if proofread_col:
        proofread_values = meta[proofread_col]
        proofread_missing_count = int(proofread_values.isna().sum())
        proofread_mask = parse_proofread(proofread_values)
        source_audit["proofread_true_rows"] = int(proofread_mask.sum())
        source_audit["proofread_false_rows"] = int(len(proofread_mask) - proofread_mask.sum() - proofread_missing_count)
        source_audit["proofread_missing_rows"] = proofread_missing_count
    else:
        raise RuntimeError("BANC metadata has no proofread column; refusing an unverified expansion")
    # Keep proofread status explicit. For this expansion tier, allow
    # unproofread BANC neurons only when real v2 edges connect them to the
    # immutable baseline; rank proofread neurons first at equal BFS depth.
    # No synthetic IDs, coordinates, or connections are introduced.
    eligible = np.ones(len(meta_ids), dtype=bool)
    eligible |= base_mask
    print("Source neurons before connectivity gate: " + format(int(eligible.sum()), ","))

    # Decode only one Arrow record batch at a time. The compact int32/int64
    # arrays are retained for graph construction; the large Arrow/Pandas edge
    # representations are never duplicated in memory.
    pre_chunks, post_chunks, weight_chunks = [], [], []
    batch_size_total = 0
    for batch_number in range(edge_reader.num_record_batches):
        batch = edge_reader.get_batch(batch_number)
        batch_size_total += batch.num_rows
        def batch_series(column_name):
            column_index = edge_reader.schema.get_field_index(column_name)
            return batch.column(column_index).to_pandas(types_mapper=pd.ArrowDtype)
        raw_pre_batch = exact_uint64(batch_series(pre_col), f"edge endpoint {pre_col}", allow_null=False)
        raw_post_batch = exact_uint64(batch_series(post_col), f"edge endpoint {post_col}", allow_null=False)
        raw_w_batch = exact_positive_weights(batch_series(weight_col), f"edge weight {weight_col}")
        pre_batch = np.fromiter((id_to_idx.get(int(x), -1) for x in raw_pre_batch), dtype=np.int32, count=len(raw_pre_batch))
        post_batch = np.fromiter((id_to_idx.get(int(x), -1) for x in raw_post_batch), dtype=np.int32, count=len(raw_post_batch))
        missing_endpoint = (pre_batch < 0) | (post_batch < 0)
        if np.any(missing_endpoint):
            raise RuntimeError(f"{int(missing_endpoint.sum()):,} source edges in batch {batch_number} reference IDs absent from v888 metadata")
        pre_chunks.append(pre_batch)
        post_chunks.append(post_batch)
        weight_chunks.append(raw_w_batch)
        if (batch_number + 1) % 8 == 0 or batch_number + 1 == edge_reader.num_record_batches:
            print(f"Decoded {batch_size_total:,}/{edge_rows:,} BANC edges")
        del batch, raw_pre_batch, raw_post_batch, raw_w_batch, pre_batch, post_batch, missing_endpoint
    if batch_size_total != edge_rows:
        raise RuntimeError("Arrow edge batch row count does not match source audit")
    pre_idx = np.concatenate(pre_chunks)
    post_idx = np.concatenate(post_chunks)
    raw_w = np.concatenate(weight_chunks)
    del pre_chunks, post_chunks, weight_chunks, edge_reader, edge_source, meta_table

    # Duplicate ordered pairs are an upstream data-quality question. Do not sum
    # them without proof that rows are disjoint partitions of the same pair.
    source_pair_keys = pre_idx.astype(np.int64) * len(meta_ids) + post_idx.astype(np.int64)
    if len(np.unique(source_pair_keys)) != len(source_pair_keys):
        raise RuntimeError("Source v2 edge list contains duplicate directed neuron pairs; inspect before aggregation")
    del source_pair_keys

    eligible_edges = eligible[pre_idx] & eligible[post_idx]
    pre_idx, post_idx, raw_w = pre_idx[eligible_edges], post_idx[eligible_edges], raw_w[eligible_edges]
    del eligible_edges

    n_nodes = len(meta_ids)
    connected_to_base, weak_component_count, tree_parent, tree_distance = nodes_connected_to_base(
        n_nodes, pre_idx, post_idx, base_mask,
        base_idx[base_pre], base_idx[base_post],
    )
    eligible &= connected_to_base
    eligible |= base_mask
    source_audit["weak_components_in_eligible_graph"] = weak_component_count
    source_audit["neurons_in_components_reaching_baseline"] = int(connected_to_base.sum())

    touch = np.zeros(n_nodes, dtype=np.float64)
    degree = np.zeros(n_nodes, dtype=np.float64)
    np.add.at(degree, pre_idx, raw_w)
    np.add.at(degree, post_idx, raw_w)
    from_base = base_mask[pre_idx] & ~base_mask[post_idx]
    to_base = base_mask[post_idx] & ~base_mask[pre_idx]
    np.add.at(touch, post_idx[from_base], raw_w[from_base])
    np.add.at(touch, pre_idx[to_base], raw_w[to_base])

    cell_type_col = find_column(meta, ("cell_type", "type"), required=False)
    super_col = find_column(meta, ("super_class", "superclass"), required=False)
    class_col = find_column(meta, ("cell_class", "class"), required=False)
    side_col = find_column(meta, ("side", "hemisphere"), required=False)
    region_col = find_column(meta, ("region", "neuropil"), required=False)
    fafb_col = find_column(meta, ("fafb_id", "fafb_match", "fafb_root_id"), required=False)

    cell_types = strings(meta[cell_type_col] if cell_type_col else None, n_nodes)
    super_classes = strings(meta[super_col] if super_col else None, n_nodes)
    cell_classes = strings(meta[class_col] if class_col else None, n_nodes)
    sides = strings(meta[side_col] if side_col else None, n_nodes)
    regions = strings(meta[region_col] if region_col else None, n_nodes)
    fafb_ids = strings(meta[fafb_col] if fafb_col else None, n_nodes)

    # Score candidate neurons that bridge current sensory/visual inputs to
    # existing descending/motor command neurons.
    base_visual = base_mask & (
        np.isin(super_classes, ("sensory", "visual_projection"))
        | np.isin(cell_types, ("T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"))
    )
    base_commands = base_mask & (
        np.isin(super_classes, ("descending", "motor"))
        | (cell_classes == "wing_motor_neuron")
        | np.char.startswith(cell_types, "DNg02_")
    )
    flight_bridge_score = flight_bridge_priority_scores(
        n_nodes, pre_idx, post_idx, raw_w, base_mask,
        cell_types, super_classes, cell_classes,
    )

    # Preserve the existing network and deliberately retain key visual, descending,
    # and motor populations before filling the rest by connectivity to the current graph.
    forced = (
        pd.Series(cell_types).str.match(r"^T[45][a-d]$").to_numpy()
        | np.char.startswith(cell_types, "DNg02_")
        | (super_classes == "descending")
        | (super_classes == "motor")
        | (cell_classes == "wing_motor_neuron")
    )
    selected = base_mask.copy()
    forced &= eligible

    # Distance is the primary key: a BFS parent is always selected before its
    # child. Within the same distance, prefer direct baseline touch, key visual/
    # motor populations, then weighted degree for deterministic expansion.
    rank_order = np.lexsort((
        np.arange(n_nodes), -degree, -forced.astype(np.int8),
        -touch, -flight_bridge_score, -proofread_mask.astype(np.int8),
        tree_distance
    ))
    candidates = rank_order[(~base_mask[rank_order]) & eligible[rank_order]]
    selected_order = list(base_idx.tolist())
    selected_order.extend(np.flatnonzero(selected & ~base_mask).tolist())

    def induced_count() -> int:
        return int(np.count_nonzero(selected[pre_idx] & selected[post_idx]))

    while len(selected_order) < TARGET_NEURONS:
        take = min(TARGET_NEURONS - len(selected_order), len(candidates))
        if take <= 0:
            break
        chunk = candidates[:take]
        candidates = candidates[take:]
        selected[chunk] = True
        selected_order.extend(chunk.tolist())

    edge_count = induced_count()
    while edge_count < TARGET_EDGES and len(candidates):
        take = min(ADD_BATCH, len(candidates))
        chunk = candidates[:take]
        candidates = candidates[take:]
        selected[chunk] = True
        selected_order.extend(chunk.tolist())
        edge_count = induced_count()
        print(f"Expanded to {len(selected_order):,} neurons / {edge_count:,} edges")

    forced_count = int(np.count_nonzero(selected & forced & ~base_mask))
    forced_base_count = int(np.count_nonzero(base_mask & forced))
    flight_bridge_candidates = int(np.count_nonzero((flight_bridge_score > 0) & eligible & ~base_mask))
    flight_bridge_selected = int(np.count_nonzero((flight_bridge_score > 0) & selected & ~base_mask))

    if len(selected_order) < TARGET_NEURONS or edge_count < TARGET_EDGES:
        raise RuntimeError(
            f"Could not meet minimum targets: {len(selected_order):,} neurons, "
            f"{edge_count:,} edges"
        )

    selected_indices = np.asarray(selected_order, dtype=np.int32)
    remap = np.full(n_nodes, -1, dtype=np.int32)
    remap[selected_indices] = np.arange(len(selected_indices), dtype=np.int32)

    induced = selected[pre_idx] & selected[post_idx]
    ipre, ipost, iw = pre_idx[induced], post_idx[induced], raw_w[induced]
    induced_keys = ipre.astype(np.int64) * n_nodes + ipost.astype(np.int64)

    # Preserve every existing edge. Then retain one strongest direct bridge for
    # each newly added neuron, followed by the strongest remaining BANC edges.
    bpre = base_idx[base_pre].astype(np.int64)
    bpost = base_idx[base_post].astype(np.int64)
    base_keys = bpre * n_nodes + bpost
    source_base_mask = np.isin(induced_keys, base_keys, assume_unique=False)
    touches_base = base_mask[ipre] | base_mask[ipost]
    direct_new = base_mask[ipre] ^ base_mask[ipost]
    new_endpoint = np.where(base_mask[ipre], ipost, ipre)
    best_direct = np.zeros(n_nodes, dtype=np.int64)
    np.maximum.at(best_direct, new_endpoint[direct_new], iw[direct_new])
    mandatory_bridge = direct_new & (iw == best_direct[new_endpoint])

    # Keep one real directed source edge for every BFS parent-child relation.
    # Without this spanning tree, strongest-edge pruning could strand a selected
    # neuron even though it was reachable in the complete source graph.
    tree_nodes = selected_indices[~base_mask[selected_indices]].astype(np.int64)
    tree_parents = tree_parent[tree_nodes].astype(np.int64)
    if np.any(~selected[tree_parents]):
        raise RuntimeError("A selected neuron's BFS parent was not selected before it")
    mandatory_tree = mandatory_bfs_tree_edges(
        induced_keys, iw, tree_nodes, tree_parents, n_nodes
    )

    dng_pre = np.char.startswith(cell_types[ipre], "DNg02_")
    wing_post = (
        (regions[ipost] == "ventral_nerve_cord")
        & (super_classes[ipost] == "motor")
        & (cell_classes[ipost] == "wing_motor_neuron")
    )
    critical_dng_wing = dng_pre & wing_post
    mandatory_flight_bridge = mandatory_flight_bridge_edges(
        ipre, ipost, iw, base_mask, base_visual, base_commands
    )
    flight_in_kept = base_visual[ipre] & ~base_mask[ipost] & mandatory_flight_bridge
    flight_out_kept = ~base_mask[ipre] & base_commands[ipost] & mandatory_flight_bridge
    flight_bridge_nodes_preserved = int(np.intersect1d(
        ipost[flight_in_kept], ipre[flight_out_kept], assume_unique=False
    ).size)
    keep = source_base_mask | mandatory_bridge | mandatory_tree | critical_dng_wing | mandatory_flight_bridge

    full_keys = pre_idx.astype(np.int64) * n_nodes + post_idx.astype(np.int64)
    missing = ~np.isin(base_keys, full_keys, assume_unique=False)
    missing_count = int(np.count_nonzero(missing))
    required_from_source = max(0, TARGET_EDGES - missing_count)
    remaining = max(0, required_from_source - int(np.count_nonzero(keep)))
    candidates_mask = ~keep
    candidate_indices = np.flatnonzero(candidates_mask)
    if remaining > len(candidate_indices):
        raise RuntimeError("Not enough BANC edges to reach the requested edge target")
    if remaining:
        max_weight = int(iw.max()) if len(iw) else 1
        score = touches_base.astype(np.uint64) * np.uint64(max_weight + 1) + iw.astype(np.uint64)
        candidate_scores = score[candidate_indices]
        chosen_local = np.argpartition(candidate_scores, len(candidate_scores) - remaining)[-remaining:]
        chosen_indices = candidate_indices[chosen_local]
        keep[chosen_indices] = True

    chosen = np.flatnonzero(keep)
    out_pre = remap[ipre[chosen]]
    out_post = remap[ipost[chosen]]
    if len(iw) and (np.any(iw <= 0) or np.any(iw > np.iinfo(np.int32).max)):
        raise RuntimeError("Selected source weights cannot be represented safely as int32")
    out_w = iw[chosen].astype(np.int32)
    if np.any(missing):
        out_pre = np.concatenate((out_pre, remap[bpre[missing]]))
        out_post = np.concatenate((out_post, remap[bpost[missing]]))
        out_w = np.concatenate((out_w, base_w[missing].astype(np.int32)))
        print("Preserved " + format(missing_count, ",") + " legacy-only edges")

    order = np.lexsort((out_post, out_pre))
    out_pre, out_post, out_w = out_pre[order], out_post[order], out_w[order]

    # Restore exact baseline weights even when the public source edge list has
    # a different threshold/materialization. Missing baseline pairs were appended above.
    if len(base_pre):
        out_keys = out_pre.astype(np.int64) * len(selected_indices) + out_post.astype(np.int64)
        base_out_pre = remap[bpre].astype(np.int64)
        base_out_post = remap[bpost].astype(np.int64)
        base_out_keys = base_out_pre * len(selected_indices) + base_out_post
        lookup_order = np.argsort(out_keys, kind="stable")
        sorted_out_keys = out_keys[lookup_order]
        base_positions = np.searchsorted(sorted_out_keys, base_out_keys)
        if np.any(base_positions >= len(sorted_out_keys)) or np.any(sorted_out_keys[base_positions] != base_out_keys):
            raise RuntimeError("Could not locate every baseline edge after output sorting")
        out_w[lookup_order[base_positions]] = base_w.astype(np.int32)

    selected_meta = meta.iloc[selected_indices]
    out_types = cell_types[selected_indices]
    out_sides = sides[selected_indices]
    out_fafb = fafb_ids[selected_indices]
    out_regions = regions[selected_indices]
    out_super = super_classes[selected_indices]
    out_classes = cell_classes[selected_indices]
    out_ids = meta_ids[selected_indices]
    out_soma_xyz = soma_coordinates(selected_meta, len(selected_indices))
    out_soma_xyz = preserve_baseline_soma_coordinates(out_soma_xyz, raw_base_soma)

    # Verify that every original neuron and every original edge remains represented.
    if not np.array_equal(out_ids[:len(base_ids)], base_ids):
        raise RuntimeError("Original neuron ordering was not preserved")
    if np.any(remap[bpre] < 0) or np.any(remap[bpost] < 0):
        raise RuntimeError("An original edge endpoint was dropped")

    source_types = np.isin(out_types, ("T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"))
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    catalog_map = {str(cell["id"]): cell for cell in catalog["cells"]}
    candidate_sources = source_types & (out_fafb != "")
    catalog_mismatches = 0
    for idx in np.flatnonzero(candidate_sources):
        record = catalog_map.get(str(out_fafb[idx]))
        if not record or record.get("type") != out_types[idx] or record.get("side") != out_sides[idx]:
            out_fafb[idx] = ""
            catalog_mismatches += 1
    source_mask = source_types & (out_fafb != "")
    source_count = int(source_mask.sum())
    unique_fafb_sources = int(len(set(out_fafb[source_mask].tolist())))

    vnc_motor_mask = (out_regions == "ventral_nerve_cord") & (out_super == "motor")
    wing_motor_mask = vnc_motor_mask & (out_classes == "wing_motor_neuron")
    dng_mask = np.char.startswith(out_types, "DNg02_")
    direct_edges = dng_mask[out_pre] & wing_motor_mask[out_post]
    direct_targets = np.zeros(len(out_ids), dtype=bool)
    direct_targets[out_post[direct_edges]] = True
    wing_motor_direct_targets = int(direct_targets.sum())
    vnc_motor_neurons = int(vnc_motor_mask.sum())

    summary = {
        "data_version": "banc_v888",
        "target_neurons": int(TARGET_NEURONS),
        "target_directed_connections": int(TARGET_EDGES),
        "source_audit": source_audit,
        "n_neurons": int(len(out_ids)),
        "n_edges": int(len(out_pre)),
        "source_count": source_count,
        "unique_fafb_t45_sources": unique_fafb_sources,
        "catalog_mismatches_excluded": catalog_mismatches,
        "wing_motor_direct_targets": wing_motor_direct_targets,
        "vnc_motor_neurons": vnc_motor_neurons,
        "dataset": "BANC v888",
        "source": "Harvard Dataverse / Lee Lab public Google Cloud Storage",
        "source_metadata": "banc_888_meta.feather",
        "source_edges": "banc_888_edgelist_simple_v2.feather",
        "edge_weight_semantics": "count field; detected synapse count per directed neuron pair in the BANC v2 simple edge list (not an individual synapse record)",
        "edge_list_profile": "BANC v888 v2; never mixed with v3",
        "proofread_filter": "proofread neurons prioritized; unproofread source neurons may be included only when connected to the immutable baseline and are explicitly flagged",
        "selected_proofread_neurons": int(proofread_mask[selected_indices].sum()),
        "selected_unproofread_neurons": int(len(selected_indices) - proofread_mask[selected_indices].sum()),
        "duplicate_source_pairs": "rejected; no unverified aggregation",
        "base_neurons": int(len(base_ids)),
        "base_edges": int(len(base_pre)),
        "expanded_neurons": int(len(out_ids)),
        "expanded_edges": int(len(out_pre)),
        "new_neurons": int(len(out_ids) - len(base_ids)),
        "new_edges_net": int(len(out_pre) - len(base_pre)),
        "forced_additions": forced_count,
        "forced_baseline_preserved": forced_base_count,
        "flight_bridge_candidates": flight_bridge_candidates,
        "flight_bridge_selected": flight_bridge_selected,
        "flight_bridge_nodes_preserved": flight_bridge_nodes_preserved,
        "flight_bridge_edges_preserved": int(np.count_nonzero(mandatory_flight_bridge)),
        "source_neurons_available": int(n_nodes),
        "eligible_connected_source_neurons": int(eligible.sum()),
        "selected_region_counts": {str(key): int(value) for key, value in pd.Series(out_regions).value_counts().items()},
        "selected_cell_type_counts_top_30": {str(key): int(value) for key, value in pd.Series(out_types).value_counts().head(30).items()},
        "source_edges_available": int(len(pre_idx)),
        "eligible_induced_edges_before_edge_budget": int(edge_count),
        "all_original_neurons_preserved": True,
        "all_original_edges_preserved": True,
        "selection": "immutable baseline + BFS-connected expansion; among equal attachment depths prefer balanced baseline sensory/visual-to-descending/motor bridge score, direct baseline touch, T4/T5/DNg02/descending/motor labels, then weighted degree",
        "license": "CC BY 4.0; cite the BANC project and FlyWire/Codex data sources",
    }
    print("Writing expanded NPZ")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUT,
        root_id=out_ids.astype(np.uint64),
        cell_type=out_types,
        side=out_sides,
        fafb_id=out_fafb,
        region=out_regions,
        super_class=out_super,
        cell_class=out_classes,
        proofread=proofread_mask[selected_indices].astype(np.uint8),
        soma_xyz=out_soma_xyz,
        pre=out_pre.astype(np.int32),
        post=out_post.astype(np.int32),
        w=out_w.astype(np.int32),
        meta=np.asarray(json.dumps(summary, separators=(",", ":"))),
    )
    chunk_count = 8
    payload_bytes = OUT.stat().st_size
    chunk_size = (payload_bytes + chunk_count - 1) // chunk_count
    with OUT.open("rb") as payload:
        for part in range(chunk_count):
            chunk = payload.read(chunk_size)
            if not chunk:
                break
            Path("banc-expanded-v888.part" + str(part)).write_bytes(chunk)
    summary["chunk_count"] = chunk_count
    summary["npz_bytes"] = payload_bytes
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("Artifact: " + str(OUT) + " (" + format(OUT.stat().st_size, ",") + " bytes)")


if __name__ == "__main__":
    main()
