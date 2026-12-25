#!/usr/bin/env python3
"""Strict, non-mutating QA for a candidate expanded BANC graph.

Usage:
  python tools/validate_banc_expansion.py --base current-subcircuit.npz --candidate banc-expanded-v888.npz --summary banc-expanded-v888-summary.json

Exit code is non-zero on any structural or preservation failure. NaN soma
coordinates are allowed and reported; fabricated coordinates are not.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import numpy as np


STRING_FIELDS = (
    "cell_type", "side", "fafb_id", "region", "super_class", "cell_class"
)
REQUIRED = ("root_id", "pre", "post", "w", *STRING_FIELDS)


def load_graph(path: Path, label: str) -> dict[str, np.ndarray]:
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f"{label}: missing or empty file: {path}")
    try:
        with np.load(path, allow_pickle=False) as archive:
            missing = [name for name in REQUIRED if name not in archive.files]
            if missing:
                raise RuntimeError(f"{label}: missing arrays: {missing}")
            graph = {name: np.asarray(archive[name]) for name in REQUIRED}
            graph["soma_xyz"] = (np.asarray(archive["soma_xyz"])
                                 if "soma_xyz" in archive.files else None)
            graph["proofread"] = (np.asarray(archive["proofread"])
                                  if "proofread" in archive.files else None)
            if "meta" in archive.files:
                raw = np.asarray(archive["meta"])
                graph["meta"] = raw
    except Exception as exc:
        raise RuntimeError(f"{label}: NPZ cannot be read safely: {exc}") from exc
    return graph


def validate_structure(graph: dict[str, np.ndarray], label: str) -> dict:
    ids = graph["root_id"]
    pre, post, weights = graph["pre"], graph["post"], graph["w"]
    n, e = len(ids), len(pre)

    if ids.ndim != 1 or ids.dtype.kind not in "ui":
        raise RuntimeError(f"{label}: root_id must be a 1-D unsigned/integer array")
    if n == 0 or np.any(ids <= 0):
        raise RuntimeError(f"{label}: empty graph or non-positive neuron ID found")
    if len(np.unique(ids)) != n:
        raise RuntimeError(f"{label}: duplicate neuron IDs found")
    if pre.ndim != 1 or post.ndim != 1 or weights.ndim != 1:
        raise RuntimeError(f"{label}: edge arrays must be one-dimensional")
    if not (len(pre) == len(post) == len(weights)):
        raise RuntimeError(f"{label}: pre/post/weight lengths differ")
    if pre.dtype.kind not in "iu" or post.dtype.kind not in "iu":
        raise RuntimeError(f"{label}: edge endpoints must be integer indices")
    if weights.dtype.kind not in "iu":
        raise RuntimeError(f"{label}: edge weights must be integers")
    if e == 0 or np.any(pre < 0) or np.any(post < 0):
        raise RuntimeError(f"{label}: empty edges or negative endpoint index")
    if int(pre.max()) >= n or int(post.max()) >= n:
        raise RuntimeError(f"{label}: edge endpoint outside neuron array")
    if np.any(weights < np.iinfo(np.int32).min) or np.any(weights > np.iinfo(np.int32).max):
        raise RuntimeError(f"{label}: signed connection weights must fit int32")

    # A directed pair must occur once; reverse-direction edges remain distinct.
    keys = pre.astype(np.int64) * np.int64(n) + post.astype(np.int64)
    if len(np.unique(keys)) != e:
        raise RuntimeError(f"{label}: duplicate directed neuron-pair rows found")

    for name in STRING_FIELDS:
        arr = graph[name]
        if arr.ndim != 1 or len(arr) != n:
            raise RuntimeError(f"{label}: {name} length/shape does not match neurons")
    proofread = graph.get("proofread")
    if proofread is not None:
        if proofread.ndim != 1 or len(proofread) != n:
            raise RuntimeError(f"{label}: proofread quality flags must match neuron count")
        if proofread.dtype.kind not in "ui" or np.any((proofread != 0) & (proofread != 1)):
            raise RuntimeError(f"{label}: proofread flags must be binary 0/1")
    xyz = graph.get("soma_xyz")
    if xyz is None:
        coord_rows = 0
    else:
        if xyz.shape != (n, 3) or xyz.dtype.kind not in "fiu":
            raise RuntimeError(f"{label}: soma_xyz must have shape (neurons, 3)")
        if np.isinf(xyz).any():
            raise RuntimeError(f"{label}: infinite soma coordinate found")
        coord_rows = int(np.isfinite(xyz).all(axis=1).sum())

    return {
        "neurons": int(n),
        "directed_connections": int(e),
        "soma_coordinate_rows": coord_rows,
        "soma_coordinate_missing": int(n - coord_rows),
        "self_loop_rows": int(np.count_nonzero(pre == post)),
        "unique_neuron_ids": True,
        "unique_directed_pairs": True,
        "valid_edge_endpoints": True,
        "integer_weights_in_int32_range": True,
        "proofread_flags_present": proofread is not None,
        "proofread_neurons": int(np.count_nonzero(proofread)) if proofread is not None else None,
        "unproofread_neurons": int(n - np.count_nonzero(proofread)) if proofread is not None else None,
    }


def verify_new_neurons_reach_base(graph: dict[str, np.ndarray],
                                 base_neuron_count: int) -> dict:
    """Require every added neuron to reach at least one legacy neuron.

    Connectivity is checked as an undirected graph for reachability only;
    the stored synapse edges remain directed and are never rewritten.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    n = len(graph["root_id"])
    pre = graph["pre"]
    post = graph["post"]
    adjacency = coo_matrix(
        (np.ones(len(pre), dtype=np.uint8), (pre, post)),
        shape=(n, n),
    )
    component_count, labels = connected_components(
        adjacency, directed=False, return_labels=True
    )
    base_components = np.unique(labels[:base_neuron_count])
    unattached = ~np.isin(labels[base_neuron_count:], base_components)
    count = int(unattached.sum())
    if count:
        raise RuntimeError(
            f"{count:,} newly added neurons are in components disconnected "
            "from every original neuron"
        )
    return {
        "all_new_neurons_reach_an_original_neuron": True,
        "new_neurons_checked": int(n - base_neuron_count),
        "disconnected_new_neurons": 0,
        "weak_components_total": int(component_count),
    }


def verify_base_preserved(base: dict[str, np.ndarray],
                          candidate: dict[str, np.ndarray]) -> dict:
    base_ids = base["root_id"]
    new_ids = candidate["root_id"]
    if len(new_ids) < len(base_ids):
        raise RuntimeError("Candidate has fewer neurons than the base graph")
    if not np.array_equal(new_ids[:len(base_ids)], base_ids):
        raise RuntimeError("Base neuron IDs/order are not preserved as exact prefix")

    # Prefix ordering means old edge indices retain their exact meaning.
    bp, bq, bw = base["pre"].astype(np.int64), base["post"].astype(np.int64), base["w"]
    cp, cq, cw = candidate["pre"].astype(np.int64), candidate["post"].astype(np.int64), candidate["w"]
    n = len(new_ids)
    base_keys = bp * np.int64(n) + bq
    candidate_keys = cp * np.int64(n) + cq
    order = np.argsort(candidate_keys, kind="stable")
    sorted_keys = candidate_keys[order]
    positions = np.searchsorted(sorted_keys, base_keys)
    found = positions < len(sorted_keys)
    found[found] &= sorted_keys[positions[found]] == base_keys[found]
    if not np.all(found):
        raise RuntimeError(
            f"Candidate dropped {int((~found).sum()):,} original directed connections"
        )
    candidate_rows = order[positions]
    mismatched = cw[candidate_rows] != bw
    if np.any(mismatched):
        raise RuntimeError(
            f"Candidate changed weights on {int(mismatched.sum()):,} original connections"
        )
    base_xyz = base.get("soma_xyz")
    candidate_xyz = candidate.get("soma_xyz")
    if base_xyz is not None:
        if candidate_xyz is None or candidate_xyz.shape[0] < len(base_xyz):
            raise RuntimeError("Candidate is missing baseline soma coordinate rows")
        if not np.array_equal(candidate_xyz[:len(base_xyz)], base_xyz, equal_nan=True):
            raise RuntimeError("Baseline soma coordinates were not preserved exactly")

    return {
        "all_base_neurons_preserved_in_order": True,
        "all_base_directed_connections_preserved": True,
        "all_base_connection_weights_preserved_exactly": True,
        "all_base_soma_coordinates_preserved_exactly": (
            base_xyz is None or np.array_equal(
                candidate_xyz[:len(base_xyz)], base_xyz, equal_nan=True
            )
        ),
        "base_neurons": int(len(base_ids)),
        "base_connections": int(len(bp)),
        "new_neurons_net": int(len(new_ids) - len(base_ids)),
        "new_connections_net": int(len(cp) - len(bp)),
    }


def read_summary(path: Path | None, candidate_stats: dict, base_stats: dict) -> dict | None:
    if path is None:
        return None
    if not path.is_file():
        raise RuntimeError(f"Summary file not found: {path}")
    summary = json.loads(path.read_text(encoding="utf-8"))
    checks = (
        ("n_neurons", candidate_stats["neurons"]),
        ("n_edges", candidate_stats["directed_connections"]),
        ("base_neurons", base_stats["neurons"]),
        ("base_edges", base_stats["directed_connections"]),
        ("expanded_neurons", candidate_stats["neurons"]),
        ("expanded_edges", candidate_stats["directed_connections"]),
    )
    for key, actual in checks:
        if key in summary and int(summary[key]) != actual:
            raise RuntimeError(
                f"Summary mismatch for {key}: {summary[key]} != actual {actual}"
            )
    for key, actual in (("target_neurons", candidate_stats["neurons"]),
                        ("target_directed_connections", candidate_stats["directed_connections"])):
        if key in summary and int(summary[key]) > actual:
            raise RuntimeError(
                f"Candidate does not meet {key}: target {summary[key]}, actual {actual}"
            )
    if summary.get("dataset") not in (None, "BANC v888"):
        raise RuntimeError("Summary dataset is not BANC v888")
    if summary.get("edge_list_profile") not in (None, "BANC v888 v2; never mixed with v3"):
        raise RuntimeError("Summary edge-list profile is not the approved BANC v888 v2 source")
    audit = summary.get("source_audit")
    if audit is not None:
        for key in ("metadata_sha256", "edge_list_sha256"):
            digest = audit.get(key, "")
            if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest.lower()):
                raise RuntimeError(f"Summary source audit has an invalid {key}")
        for key in ("metadata_rows", "edge_rows", "metadata_bytes", "edge_list_bytes"):
            if int(audit.get(key, 0)) <= 0:
                raise RuntimeError(f"Summary source audit has invalid {key}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--report", type=Path, default=Path("banc-qa-report.json"))
    args = parser.parse_args()

    base = load_graph(args.base, "base")
    candidate = load_graph(args.candidate, "candidate")
    base_stats = validate_structure(base, "base")
    candidate_stats = validate_structure(candidate, "candidate")
    preservation = verify_base_preserved(base, candidate)
    connectivity = verify_new_neurons_reach_base(candidate, len(base["root_id"]))
    summary = read_summary(args.summary, candidate_stats, base_stats)

    report = {
        "status": "PASS",
        "base": base_stats,
        "candidate": candidate_stats,
        "preservation": preservation,
        "connectivity": connectivity,
        "builder_summary_checked": summary is not None,
        "notes": [
            "NaN coordinates are allowed and counted; they are never fabricated.",
            "Directed reverse edges are distinct; duplicate same-direction pairs are rejected.",
            "Original neuron IDs, order, directed pairs, integer weights, and soma coordinates are compared exactly.",
        ],
    }
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"QA PASS — report written to {args.report}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"QA FAIL — {error}", file=sys.stderr)
        raise SystemExit(1)
