"""Unit tests for strict BANC source parsing guards."""
import unittest
import numpy as np
import pandas as pd

from build_banc_expansion import (
    exact_uint64,
    exact_positive_weights,
    parse_proofread,
    nodes_connected_to_base,
    mandatory_bfs_tree_edges,
    preserve_baseline_soma_coordinates,
    flight_bridge_priority_scores,
    mandatory_flight_bridge_edges,
)


class BuilderGuardTests(unittest.TestCase):
    def test_flight_bridge_score_requires_both_visual_input_and_command_output(self):
        scores = flight_bridge_priority_scores(
            5,
            np.asarray([0, 3, 2, 4, 0], dtype=np.int32),
            np.asarray([3, 1, 4, 1, 2], dtype=np.int32),
            np.asarray([8, 5, 7, 7, 9], dtype=np.int64),
            np.asarray([True, True, True, False, False]),
            np.asarray(["", "", "", "", ""], dtype=str),
            np.asarray(["sensory", "descending", "visual_projection", "", ""], dtype=str),
            np.asarray(["", "", "", "", ""], dtype=str),
        )
        self.assertEqual(scores.tolist(), [0, 0, 0, 5, 7])

    def test_mandatory_flight_bridge_keeps_strongest_edges_on_both_sides(self):
        base_mask = np.asarray([True, True, True, False, False])
        base_visual = np.asarray([True, False, True, False, False])
        base_commands = np.asarray([False, True, False, False, False])
        edge_pre = np.asarray([0, 2, 0, 3, 3, 4], dtype=np.int32)
        edge_post = np.asarray([3, 3, 4, 1, 1, 1], dtype=np.int32)
        weights = np.asarray([4, 7, 9, 3, 8, 2], dtype=np.int64)
        keep = mandatory_flight_bridge_edges(
            edge_pre, edge_post, weights, base_mask, base_visual, base_commands
        )
        self.assertEqual(keep.tolist(), [False, True, False, False, True, False])

    def test_proofread_mask_is_mutable_for_legacy_union(self):
        parsed = parse_proofread(pd.Series(["true", "false", None], dtype="string"))
        self.assertTrue(parsed.flags.writeable)
        parsed |= np.asarray([False, True, True], dtype=bool)
        self.assertEqual(parsed.tolist(), [True, True, True])

    def test_only_components_touching_baseline_are_eligible(self):
        base_mask = np.asarray([True, False, False, False, False])
        connected, _, parent, distance = nodes_connected_to_base(
            5,
            np.asarray([0, 1, 3], dtype=np.int32),
            np.asarray([1, 2, 4], dtype=np.int32),
            base_mask,
            np.asarray([], dtype=np.int32),
            np.asarray([], dtype=np.int32),
        )
        self.assertEqual(connected.tolist(), [True, True, True, False, False])
        self.assertEqual(distance.tolist(), [1, 2, 3, -1, -1])
        self.assertEqual(int(parent[1]), 0)
        self.assertEqual(int(parent[2]), 1)

    def test_weak_reachability_accepts_reverse_directed_edges(self):
        # Reachability is an undirected QA property; stored edges remain directed.
        connected, _, parent, distance = nodes_connected_to_base(
            4,
            np.asarray([1, 2, 3], dtype=np.int32),
            np.asarray([0, 1, 2], dtype=np.int32),
            np.asarray([True, False, False, False]),
            np.asarray([], dtype=np.int32),
            np.asarray([], dtype=np.int32),
        )
        self.assertEqual(connected.tolist(), [True, True, True, True])
        self.assertEqual(distance.tolist(), [1, 2, 3, 4])
        self.assertEqual(int(parent[1]), 0)
        self.assertEqual(int(parent[3]), 2)

    def test_multiple_baseline_neurons_are_independent_bfs_roots(self):
        connected, _, parent, distance = nodes_connected_to_base(
            5,
            np.asarray([0, 2, 3], dtype=np.int32),
            np.asarray([1, 3, 4], dtype=np.int32),
            np.asarray([True, False, True, False, False]),
            np.asarray([], dtype=np.int32),
            np.asarray([], dtype=np.int32),
        )
        self.assertEqual(connected.tolist(), [True, True, True, True, True])
        self.assertEqual(distance.tolist(), [1, 2, 1, 2, 3])
        self.assertEqual(int(parent[1]), 0)
        self.assertEqual(int(parent[3]), 2)
        self.assertEqual(int(parent[4]), 3)


    def test_bfs_parent_edge_is_mandatory_and_uses_stronger_orientation(self):
        n_nodes = 5
        edge_pre = np.asarray([0, 1, 3, 2], dtype=np.int32)
        edge_post = np.asarray([1, 0, 4, 3], dtype=np.int32)
        weights = np.asarray([8, 11, 5, 11], dtype=np.int64)
        keys = edge_pre.astype(np.int64) * n_nodes + edge_post
        keep = mandatory_bfs_tree_edges(
            keys, weights,
            np.asarray([1, 3, 4], dtype=np.int32),
            np.asarray([0, 2, 3], dtype=np.int32),
            n_nodes,
        )
        self.assertEqual(keep.tolist(), [False, True, True, True])


    def test_baseline_soma_coordinates_are_preserved_exactly(self):
        candidate = np.full((4, 3), np.nan, dtype=np.float32)
        baseline = np.asarray([[1.25, 2.5, 3.75], [4.5, 5.5, 6.5]], dtype=np.float32)
        result = preserve_baseline_soma_coordinates(candidate, baseline)
        np.testing.assert_array_equal(result[:2], baseline)
        self.assertTrue(np.isnan(result[2:]).all())
        self.assertTrue(np.isnan(candidate[:2]).all())

    def test_invalid_baseline_soma_shape_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "shape"):
            preserve_baseline_soma_coordinates(np.zeros((2, 3), dtype=np.float32), np.zeros((2, 2), dtype=np.float32))

    def test_bfs_tree_fails_if_parent_edge_is_missing(self):
        keys = np.asarray([0 * 4 + 2], dtype=np.int64)
        with self.assertRaisesRegex(RuntimeError, "no matching directed source edge"):
            mandatory_bfs_tree_edges(
                keys, np.asarray([4], dtype=np.int64),
                np.asarray([3], dtype=np.int32),
                np.asarray([2], dtype=np.int32),
                4,
            )

    def test_uint64_ids_preserve_values_above_float_exact_range(self):
        values = pd.Series([2**63 + 17, 2**63 + 29], dtype="uint64")
        parsed = exact_uint64(values, "test IDs", allow_null=False)
        self.assertEqual(int(parsed[0]), 2**63 + 17)
        self.assertEqual(int(parsed[1]), 2**63 + 29)

    def test_nullable_arrow_style_ids_keep_exact_values(self):
        values = pd.Series([2**63 + 17, pd.NA], dtype="UInt64")
        parsed = exact_uint64(values, "test IDs", allow_null=True)
        self.assertEqual(int(parsed[0]), 2**63 + 17)
        self.assertEqual(int(parsed[1]), 0)

    def test_unsafe_float_id_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "unsafe/non-integral floating ID"):
            exact_uint64(pd.Series([float(2**63)]), "test IDs", allow_null=False)

    def test_non_integral_id_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "invalid integer ID"):
            exact_uint64(pd.Series(["123.5"]), "test IDs", allow_null=False)

    def test_weights_must_be_positive_int32(self):
        parsed = exact_positive_weights(pd.Series([1, 5, 42]), "weights")
        self.assertEqual(parsed.tolist(), [1, 5, 42])

    def test_zero_or_fractional_weights_are_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "positive whole numbers"):
            exact_positive_weights(pd.Series([1, 0, 2]), "weights")
        with self.assertRaisesRegex(RuntimeError, "positive whole numbers"):
            exact_positive_weights(pd.Series([1, 2.5]), "weights")

    def test_overflowing_weight_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "int32 limit"):
            exact_positive_weights(pd.Series([2**31]), "weights")

    def test_unknown_proofread_value_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "Unrecognized proofread"):
            parse_proofread(pd.Series(["true", "maybe", "false"]))

    def test_known_proofread_values_are_parsed(self):
        parsed = parse_proofread(pd.Series(["true", "yes", "1", "false", "no", None]))
        self.assertEqual(parsed.tolist(), [True, True, True, False, False, False])


if __name__ == "__main__":
    unittest.main()
