#!/usr/bin/env python3
"""Build a BANC v888 extension without changing existing neuron identities or edges.

The output is a complete NPZ compatible with the browser's existing NPY parser.\nThe source snapshot is pinned to BANC materialization v888 and published v2 edges.
Only BANC v888 rows absent from the current graph are candidates. Selection is
restricted to proofread neurons with at least one >=5-synapse connection to an
existing graph neuron, so every added neuron has a real, retained connection.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

BASE_URL = os.environ.get(
    "BASE_GRAPH_URL",
    "https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/"
    "banc-expanded-v888-preview/banc-expanded-v888.npz?v=b8f8b01d945cf8e6b9012b77f249e91fbc46176eb7a64cc17c3a7946ba229b5d",
)
META_URL = (
    "https://storage.googleapis.com/lee-lab_brain-and-nerve-cord-fly-connectome/"
    "compiled_data/banc_888/banc_888_meta.feather"
)
EDGES_URL = (
    "https://storage.googleapis.com/lee-lab_brain-and-nerve-cord-fly-connectome/"
    "compiled_data/banc_888/banc_888_edgelist_simple_v2.feather"
)
OUT = Path("banc-expanded-v888-20k.npz")
TARGET_NEW = int(os.environ.get("TARGET_NEW_NEURONS", "20000"))
MIN_SYNAPSES = 5


def download(url: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 1024:
        return
    print(f"Downloading {url}", flush=True)
    with requests.get(url, stream=True, timeout=(30, 180)) as response:
        response.raise_for_status()
        with path.open("wb") as handle:
            for chunk in response.iter_content(8 * 1024 * 1024):
                if chunk:
                    handle.write(chunk)
    if path.stat().st_size < 1024:
        raise RuntimeError(f"Download unexpectedly small: {path}")


def as_text(values) -> np.ndarray:
    return np.asarray(["" if pd.isna(v) else str(v) for v in values], dtype=str)


def truthy(values) -> np.ndarray:
    return np.asarray([str(v).strip().lower() in {"true", "1", "yes"} for v in values])


def parse_position(value) -> tuple[float, float, float]:
    if value is None or pd.isna(value):
        return (np.nan, np.nan, np.nan)
    nums = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", str(value))
    if len(nums) < 3:
        return (np.nan, np.nan, np.nan)
    return tuple(float(x) for x in nums[:3])


def main() -> None:
    base_path = Path("base-graph.npz")
    meta_path = Path("banc_888_meta.feather")
    edges_path = Path("banc_888_edgelist_simple_v2.feather")
    download(BASE_URL, base_path)
    download(META_URL, meta_path)
    download(EDGES_URL, edges_path)

    with np.load(base_path, allow_pickle=False) as archive:
        required = {
            "root_id", "cell_type", "side", "fafb_id", "region",
            "super_class", "cell_class", "soma_xyz", "pre", "post", "w", "meta",
        }
        missing = required.difference(archive.files)
        if missing:
            raise RuntimeError(f"Base graph missing arrays: {sorted(missing)}")
        base = {name: archive[name].copy() for name in required}

    base_ids = as_text(base["root_id"])
    if len(set(base_ids.tolist())) != len(base_ids):
        raise RuntimeError("Base graph contains duplicate neuron IDs")
    base_n = len(base_ids)
    base_pre = base["pre"].astype(np.int32, copy=False)
    base_post = base["post"].astype(np.int32, copy=False)
    base_w = base["w"].astype(np.int32, copy=False)
    if not (len(base_pre) == len(base_post) == len(base_w)):
        raise RuntimeError("Base graph edge arrays have different lengths")
    if np.any(base_pre < 0) or np.any(base_post < 0) or np.any(base_pre >= base_n) or np.any(base_post >= base_n):
        raise RuntimeError("Base graph contains out-of-range edge indices")

    meta_df = pd.read_feather(meta_path)
    id_col = "banc_888_id" if "banc_888_id" in meta_df else "root_id"
    if id_col not in meta_df:
        raise RuntimeError("BANC metadata has no v888 root-ID column")
    meta_df[id_col] = meta_df[id_col].astype(str)
    if meta_df[id_col].duplicated().any():
        raise RuntimeError("BANC metadata contains duplicate v888 IDs")

    edges = pd.read_feather(edges_path, columns=["pre", "post", "count"])
    edges["pre"] = edges["pre"].astype(str)
    edges["post"] = edges["post"].astype(str)
    edges["count"] = pd.to_numeric(edges["count"], errors="coerce").fillna(0).astype(np.int32)
    edges = edges[(edges["count"] >= MIN_SYNAPSES) & (edges["pre"] != edges["post"])]

    base_set = set(base_ids.tolist())
    meta_df = meta_df[~meta_df[id_col].isin(base_set)].copy()
    if len(meta_df) < TARGET_NEW:
        raise RuntimeError(
            f"Only {len(meta_df):,} BANC v888 neurons are absent from the base graph; "
            f"cannot add {TARGET_NEW:,} without mixing datasets or duplicating identities."
        )

    # Keep neurons, not glia / trachea / unclassified non-neuronal fragments.
    if "super_class" not in meta_df:
        raise RuntimeError("BANC metadata lacks super_class")
    excluded = {"glia", "trachea", "not_a_neuron"}
    meta_df = meta_df[~meta_df["super_class"].fillna("").astype(str).str.lower().isin(excluded)]
    # T4/T5 are already governed by the separately versioned FAFB v783 catalog.
    # Keep that source population unchanged so its ID/type/side validation remains exact.
    if "cell_type" in meta_df:
        meta_df = meta_df[~meta_df["cell_type"].fillna("").astype(str).str.fullmatch(r"T[45][a-d]")]
    proof = truthy(meta_df.get("proofread", pd.Series(False, index=meta_df.index)))
    rough = truthy(meta_df.get("roughly_proofread", pd.Series(False, index=meta_df.index)))
    eligible = proof | rough
    meta_df = meta_df.loc[eligible].copy()
    meta_df["_proof_rank"] = proof[eligible].astype(np.int8)
    # Rank candidates by the number of real >=5-synapse contacts to the already
    # running graph. This ensures every selected neuron can join the live graph.
    touches_base = edges["pre"].isin(base_set) ^ edges["post"].isin(base_set)
    contact_edges = edges[touches_base]
    contact_ids = pd.concat([
        contact_edges.loc[contact_edges["pre"].isin(base_set), ["post", "count"]].rename(columns={"post": "id"}),
        contact_edges.loc[contact_edges["post"].isin(base_set), ["pre", "count"]].rename(columns={"pre": "id"}),
    ], ignore_index=True)
    contact_score = contact_ids.groupby("id", sort=False)["count"].sum()
    meta_df["_contact_score"] = meta_df[id_col].map(contact_score).fillna(0)
    seed_pool = meta_df[meta_df["_contact_score"] > 0].copy()
    selected_ids = set()
    if not seed_pool.empty:
        seed_pool = seed_pool.sort_values(["_proof_rank", "_contact_score", id_col], ascending=[False, False, True], kind="stable")
        selected_ids.update(seed_pool[id_col].head(TARGET_NEW).astype(str).tolist())

    # Grow outward from the base-connected seed population through real directed
    # BANC edges, treating reachability as undirected while preserving edge direction.
    eligible_ids = set(meta_df[id_col].astype(str).tolist())
    candidate_edges = edges[edges["pre"].isin(eligible_ids) & edges["post"].isin(eligible_ids)]
    while len(selected_ids) < TARGET_NEW:
        frontier = candidate_edges[
            candidate_edges["pre"].isin(selected_ids) ^ candidate_edges["post"].isin(selected_ids)
        ]
        if frontier.empty:
            break
        frontier_ids = pd.concat([
            frontier.loc[frontier["pre"].isin(selected_ids), ["post", "count"]].rename(columns={"post": "id"}),
            frontier.loc[frontier["post"].isin(selected_ids), ["pre", "count"]].rename(columns={"pre": "id"}),
        ], ignore_index=True)
        frontier_score = frontier_ids.groupby("id", sort=False)["count"].sum()
        frontier_score = frontier_score[~frontier_score.index.isin(selected_ids)]
        if frontier_score.empty:
            break
        next_candidates = meta_df[meta_df[id_col].isin(frontier_score.index)].copy()
        next_candidates["_contact_score"] = next_candidates[id_col].map(frontier_score).fillna(0)
        next_candidates = next_candidates.sort_values(
            ["_proof_rank", "_contact_score", id_col],
            ascending=[False, False, True],
            kind="stable",
        )
        remaining = TARGET_NEW - len(selected_ids)
        selected_ids.update(next_candidates[id_col].head(remaining).astype(str).tolist())

    if len(selected_ids) < TARGET_NEW:
        raise RuntimeError(
            f"Only {len(selected_ids):,} missing proofread/roughly-proofread neurons are reachable 
            "from the existing graph through >=5-synapse BANC v888 edges; refusing to invent links."
        )
    selected = meta_df[meta_df[id_col].isin(selected_ids)].copy()
    selected = selected.sort_values(["_proof_rank", "_contact_score", id_col], ascending=[False, False, True], kind="stable")
    new_ids = selected[id_col].astype(str).tolist()
    new_set = set(new_ids)
    combined_set = base_set | new_set
    print(f"Base neurons: {base_n:,}; selected new neurons: {len(new_ids):,}", flush=True)
    combined_set = base_set | new_set
    print(f"Base neurons: {base_n:,}; selected new neurons: {len(new_ids):,}", flush=True)

    # Keep only genuine directed edges that touch a new neuron and whose two
    # endpoints are represented in the final graph.
    add = edges[
        edges["pre"].isin(combined_set)
        & edges["post"].isin(combined_set)
        & (edges["pre"].isin(new_set) | edges["post"].isin(new_set))
    ].copy()
    if add.empty:
        raise RuntimeError("No valid BANC edges connect the selected neurons")
    add = add.drop_duplicates(["pre", "post"], keep="first")

    id_to_index = {value: i for i, value in enumerate(base_ids.tolist())}
    id_to_index.update({value: base_n + i for i, value in enumerate(new_ids)})
    add_pre = add["pre"].map(id_to_index).to_numpy(dtype=np.int32)
    add_post = add["post"].map(id_to_index).to_numpy(dtype=np.int32)
    add_w = add["count"].to_numpy(dtype=np.int32)

    # Existing edges always win; no old weight or direction is rewritten.
    old_pairs = set(zip(base_pre.tolist(), base_post.tolist()))
    keep = np.fromiter(
        ((int(a), int(b)) not in old_pairs for a, b in zip(add_pre, add_post)),
        dtype=bool,
        count=len(add_pre),
    )
    add_pre, add_post, add_w = add_pre[keep], add_post[keep], add_w[keep]
    connected_new = set(add_pre.tolist()) | set(add_post.tolist())
    disconnected = [value for i, value in enumerate(new_ids, base_n) if i not in connected_new]
    if disconnected:
        raise RuntimeError(f"{len(disconnected)} selected neurons have no retained new edge")

    def meta_col(name: str, default=""):
        if name in selected:
            return as_text(selected[name])
        return np.full(len(selected), default, dtype=str)

    new_types = meta_col("cell_type")
    new_sides = meta_col("side")
    new_regions = meta_col("region")
    new_supers = meta_col("super_class")
    new_classes = meta_col("cell_class")
    pos_col = selected["position"] if "position" in selected else pd.Series([None] * len(selected), index=selected.index)
    new_soma = np.asarray([parse_position(v) for v in pos_col], dtype=np.float32).reshape(-1, 3)

    # Cross-dataset matches are identifiers only; unmatched neurons remain blank.
    match_col = next((c for c in ("fafb_match", "fafb_id") if c in selected), None)
    new_fafb = as_text(selected[match_col]) if match_col else np.full(len(selected), "", dtype=str)
    new_fafb = np.asarray([
        value if value and value.lower() not in {"nan", "none", "na"} else ""
        for value in new_fafb
    ], dtype=str)

    arrays = {
        "root_id": np.concatenate([base_ids, np.asarray(new_ids, dtype=str)]),
        "cell_type": np.concatenate([as_text(base["cell_type"]), new_types]),
        "side": np.concatenate([as_text(base["side"]), new_sides]),
        "fafb_id": np.concatenate([as_text(base["fafb_id"]), new_fafb]),
        "region": np.concatenate([as_text(base["region"]), new_regions]),
        "super_class": np.concatenate([as_text(base["super_class"]), new_supers]),
        "cell_class": np.concatenate([as_text(base["cell_class"]), new_classes]),
        "soma_xyz": np.concatenate([base["soma_xyz"].astype(np.float32), new_soma], axis=0),
        "pre": np.concatenate([base_pre, add_pre]).astype(np.int32, copy=False),
        "post": np.concatenate([base_post, add_post]).astype(np.int32, copy=False),
        "w": np.concatenate([base_w, add_w]).astype(np.int32, copy=False),
    }

    # Preserve all existing metadata and refresh the counts consumed by the app.
    raw_meta = base["meta"][0]
    if isinstance(raw_meta, bytes):
        raw_meta = raw_meta.decode("utf-8")
    graph_meta = json.loads(str(raw_meta))
    types = arrays["cell_type"]
    fafb = arrays["fafb_id"]
    regions = arrays["region"]
    supers = arrays["super_class"]
    classes = arrays["cell_class"]
    is_src = np.asarray([bool(re.fullmatch(r"T[45][a-d]", t)) and bool(fid) for t, fid in zip(types, fafb)])
    dng = np.char.startswith(types, "DNg02_")
    direct = set()
    for a, b in zip(arrays["pre"], arrays["post"]):
        if dng[a] and regions[b] == "ventral_nerve_cord" and supers[b] == "motor" and classes[b] == "wing_motor_neuron":
            direct.add(int(b))
    graph_meta.update({
        "data_version": "banc_v888",
        "n_neurons": int(len(arrays["root_id"])),
        "n_edges": int(len(arrays["pre"])),
        "source_count": int(is_src.sum()),
        "unique_fafb_t45_sources": int(len(set(fafb[is_src].tolist()))),
        "wing_motor_direct_targets": int(len(direct)),
        "vnc_motor_neurons": int(np.sum((regions == "ventral_nerve_cord") & (supers == "motor"))),
        "extension": {
            "source_dataset": "BANC v888",
            "source_edges": "banc_888_edgelist_simple_v2.feather",
            "synapse_count_threshold": MIN_SYNAPSES,
            "added_neurons": int(len(new_ids)),
            "added_edges": int(len(add_pre)),
            "selection": "proofread/roughly-proofread BANC neurons with >=5-synapse links to pre-existing graph",
        },
    })
    arrays["meta"] = np.asarray([json.dumps(graph_meta, separators=(",", ":"))], dtype=str)

    if len(arrays["root_id"]) != base_n + TARGET_NEW:
        raise RuntimeError("Final neuron count does not equal base + requested additions")
    if len(set(arrays["root_id"].tolist())) != len(arrays["root_id"]):
        raise RuntimeError("Final graph contains duplicate neuron IDs")
    if np.any(arrays["pre"] >= len(arrays["root_id"])) or np.any(arrays["post"] >= len(arrays["root_id"])):
        raise RuntimeError("Final graph contains dangling edge indices")
    np.savez_compressed(OUT, **arrays)
    print(json.dumps({
        "base_neurons": base_n,
        "added_neurons": TARGET_NEW,
        "final_neurons": len(arrays["root_id"]),
        "base_edges": len(base_pre),
        "added_edges": len(add_pre),
        "final_edges": len(arrays["pre"]),
        "output_bytes": OUT.stat().st_size,
        "data_version": graph_meta["data_version"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
