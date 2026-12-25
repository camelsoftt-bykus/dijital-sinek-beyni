"""Unit tests for the non-mutating BANC expansion validator."""
import unittest
import numpy as np

import json
import tempfile
from pathlib import Path

from validate_banc_expansion import (read_summary, validate_structure,
                                     verify_base_preserved, verify_new_neurons_reach_base)


def graph(ids, pre, post, weights):
    n = len(ids)
    return {
        "root_id": np.asarray(ids, dtype=np.uint64),
        "pre": np.asarray(pre, dtype=np.int32),
        "post": np.asarray(post, dtype=np.int32),
        "w": np.asarray(weights, dtype=np.int32),
        "cell_type": np.asarray(["T4a"] * n),
        "side": np.asarray(["L"] * n),
        "fafb_id": np.asarray([""] * n),
        "region": np.asarray(["central_brain"] * n),
        "super_class": np.asarray(["sensory"] * n),
        "cell_class": np.asarray(["visual"] * n),
        "soma_xyz": np.zeros((n, 3), dtype=np.float32),
    }


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.base = graph([101, 202, 303], [0, 1], [1, 2], [4, 7])
        self.good = graph([101, 202, 303, 404], [0, 1, 2], [1, 2, 3], [4, 7, 2])

    def test_valid_graph_and_exact_preservation(self):
        stats = validate_structure(self.good, "test")
        self.assertEqual(stats["neurons"], 4)
        result = verify_base_preserved(self.base, self.good)
        self.assertTrue(result["all_base_connection_weights_preserved_exactly"])

    def test_summary_must_match_base_and_candidate_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.json"
            path.write_text(json.dumps({
                "n_neurons": 4, "n_edges": 3,
                "base_neurons": 2, "base_edges": 1,
                "target_neurons": 4, "target_directed_connections": 3,
                "dataset": "BANC v888",
                "edge_list_profile": "BANC v888 v2; never mixed with v3",
            }))
            self.assertEqual(read_summary(
                path, {"neurons": 4, "directed_connections": 3},
                {"neurons": 2, "directed_connections": 1},
            )["dataset"], "BANC v888")
            with self.assertRaisesRegex(RuntimeError, "base_neurons"):
                read_summary(
                    path, {"neurons": 4, "directed_connections": 3},
                    {"neurons": 3, "directed_connections": 1},
                )

    def test_summary_cannot_claim_unmet_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.json"
            path.write_text(json.dumps({
                "target_neurons": 5,
                "target_directed_connections": 3,
            }))
            with self.assertRaisesRegex(RuntimeError, "does not meet target_neurons"):
                read_summary(
                    path, {"neurons": 4, "directed_connections": 3},
                    {"neurons": 2, "directed_connections": 1},
                )

    def test_baseline_soma_coordinates_must_be_preserved(self):
        changed = graph([101, 202, 303, 404], [0, 1, 2], [1, 2, 3], [4, 7, 2])
        changed["soma_xyz"][0, 0] = 999.0
        with self.assertRaisesRegex(RuntimeError, "soma coordinates were not preserved"):
            verify_base_preserved(self.base, changed)

    def test_missing_soma_coordinates_remain_missing(self):
        base = graph([101, 202], [0], [1], [4])
        candidate = graph([101, 202, 303], [0, 1], [1, 2], [4, 2])
        base["soma_xyz"][:] = np.nan
        candidate["soma_xyz"][:2] = np.nan
        result = verify_base_preserved(base, candidate)
        self.assertTrue(result["all_base_soma_coordinates_preserved_exactly"])
    def test_changed_original_weight_is_rejected(self):
        bad = graph([101, 202, 303, 404], [0, 1, 2], [1, 2, 3], [99, 7, 2])
        with self.assertRaisesRegex(RuntimeError, "changed weights"):
            verify_base_preserved(self.base, bad)

    def test_dropped_original_edge_is_rejected(self):
        bad = graph([101, 202, 303, 404], [0, 2], [1, 3], [4, 2])
        with self.assertRaisesRegex(RuntimeError, "dropped"):
            verify_base_preserved(self.base, bad)

    def test_non_positive_neuron_id_is_rejected(self):
        bad = graph([101, 0, 303], [0], [1], [1])
        with self.assertRaisesRegex(RuntimeError, "non-positive neuron ID"):
            validate_structure(bad, "test")

    def test_weight_over_int32_is_rejected(self):
        bad = graph([101, 202], [0], [1], [1])
        bad["w"] = np.asarray([2**31], dtype=np.int64)
        with self.assertRaisesRegex(RuntimeError, "fit int32"):
            validate_structure(bad, "test")

    def test_signed_baseline_weights_are_valid_and_preserved(self):
        base = graph([101, 202, 303], [0, 1], [1, 2], [-4, 0])
        candidate = graph([101, 202, 303, 404], [0, 1, 2], [1, 2, 3], [-4, 0, 2])
        stats = validate_structure(candidate, "signed")
        self.assertTrue(stats["integer_weights_in_int32_range"])
        result = verify_base_preserved(base, candidate)
        self.assertTrue(result["all_base_connection_weights_preserved_exactly"])

    def test_duplicate_neuron_id_is_rejected(self):
        bad = graph([101, 202, 202, 404], [0], [1], [1])
        with self.assertRaisesRegex(RuntimeError, "duplicate neuron IDs"):
            validate_structure(bad, "test")

    def test_duplicate_directed_pair_is_rejected(self):
        bad = graph([101, 202, 303], [0, 0], [1, 1], [2, 3])
        with self.assertRaisesRegex(RuntimeError, "duplicate directed"):
            validate_structure(bad, "test")

    def test_new_neuron_disconnected_from_base_is_rejected(self):
        bad = graph([101, 202, 303, 404], [0], [1], [4])
        with self.assertRaisesRegex(RuntimeError, "disconnected"):
            verify_new_neurons_reach_base(bad, 3)

    def test_new_neuron_connected_through_other_new_neuron_passes(self):
        good = graph([101, 202, 303, 404, 505], [0, 3, 4], [1, 4, 2], [4, 2, 2])
        result = verify_new_neurons_reach_base(good, 3)
        self.assertTrue(result["all_new_neurons_reach_an_original_neuron"])

    def test_invalid_endpoint_is_rejected(self):
        bad = graph([101, 202, 303], [0], [3], [1])
        with self.assertRaisesRegex(RuntimeError, "outside neuron array"):
            validate_structure(bad, "test")


if __name__ == "__main__":
    unittest.main()
