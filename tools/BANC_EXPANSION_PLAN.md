# BANC expansion: safe preparation plan

This document records the staged expansion pipeline. The 140k/2.5m BANC v888 candidate passed QA and is currently referenced by the production graph loader. The next 165k/3.2m candidate is being built from the validated 140k graph and will be published under a separate preview release; it must not replace the production asset until preview validation.

## Source of truth and version policy

1. The current application graph is the immutable baseline. Keep its neuron IDs,
   order, directed edges, and edge weights byte-for-byte equivalent in meaning.
2. First expansion source: BANC v888 metadata plus the matching BANC v888 v2
   simple edge list from the Lee Lab public bucket.
3. Keep v2 and v3 as separate build profiles. The BANC paper analysis uses v2
   (edge-list threshold of at least 5 synapses per neuron pair); v3 is a newer
   detector/release with a different threshold and different edge population.
   Never combine v2 and v3 rows or weights in one graph.
4. banc_888_id is documented as the recommended v888 primary key.
   root_888 is a snapshot-specific root ID. Do not silently prefer a generic
   pt_root_id column until its exact materialization is proven to be v888.
5. The metadata feather contains more rows than the neuron count shown in
   Codex. Metadata row count is not an accepted neuron target. Count non-null,
   unique v888 IDs, proofread flags, and actual edge endpoints independently.
6. FAFB v783, Hemibrain, MANC, and male CNS are separate connectomes/specimens
   or materializations. Their IDs must never be merged as if they were BANC
   IDs. Cross-dataset matches are annotation/crosswalk evidence, not permission
   to concatenate root IDs or edges.

## Required source audit before graph building

- Record exact URLs, dataset/version labels, file sizes, download timestamps,
  and SHA-256 hashes for every raw input.
- Inspect actual Feather schemas before selecting columns.
- Require an unambiguous v888 root-ID column. Fail closed if only an ambiguous
  legacy ID is available.
- Require the expected edge endpoint and count columns. Confirm that both
  endpoint IDs exist in the v888 metadata universe.
- Report null IDs, duplicate IDs, duplicate ordered pairs, proofread status
  counts, coordinate coverage, and per-region counts.
- Require a parseable proofread field. For strict tiers, include only proofread
  neurons. For the explicitly mixed 165k preview tier, preserve the proofread
  flag and admit unproofread neurons only through verified source edges to the
  baseline; never silently relabel them as proofread.
- Use root_position_nm only when its unit is explicit. If only voxel or
  unit-ambiguous coordinates exist, leave soma coordinates missing until the
  exact source transform is independently validated.
- Keep missing soma coordinates as missing. Do not synthesize or scatter them.

## Graph selection and connection policy

- Retain every baseline neuron and every baseline directed connection with its
  original integer weight.
- Require unique ordered (pre, post) pairs in the published v2 simple edge list.
  The builder rejects duplicates rather than summing them without proof.
- Preserve direction: (A, B) and (B, A) are distinct connections.
- Do not treat an edge count as an individual synapse count. Store the source
  field semantics and threshold in the build manifest.
- Select additions only from weakly connected components that contain at
  least one baseline neuron. Connectivity is computed over proofread-eligible
  source edges plus immutable baseline edges; disconnected components are
  excluded before ranking or population forcing.
- Do not select neurons merely to hit a target count. If connected eligible
  populations cannot meet the target, stop and report the shortfall.
- Require every new neuron to reach at least one baseline neuron in the
  undirected reachability check. Preserve directed edges for simulation.
- Report weakly connected components, isolated neurons, new-neuron attachment,
  region coverage, and sensory/descending/motor population counts.

## Acceptance gates

A candidate is rejected unless all checks pass:

1. NPZ integrity and required-array schema.
2. Unique, nonzero neuron IDs.
3. Valid integer edge indices and positive integer weights.
4. No duplicate ordered neuron pairs.
5. All edge endpoints resolve to an included neuron.
6. All baseline IDs and their order are preserved.
7. Every baseline directed edge and its original weight is preserved exactly.
8. Every newly added neuron is connected, directly or indirectly, to a baseline
   neuron.
9. Soma coordinate shape is correct; infinities are forbidden; NaNs are counted
   and retained as missing.
10. Metadata lengths, region/type labels, and build summary agree with arrays.
11. Memory, file-size, Worker processing, and mobile rendering are measured on a
    preview build before any app integration.

## Current QA tools

- tools/validate_banc_expansion.py: non-mutating structural, identity,
  edge-weight preservation, and connectivity validator.
- tools/test_validate_banc_expansion.py: unit tests for graph QA failure cases.
- tools/test_banc_builder_guards.py: tests for exact 64-bit IDs, proofread parsing,
  positive integral weights, int32 overflow rejection, and baseline-component filtering.
- scipy is installed by the manual workflow for sparse weak-component analysis.

Run tests:
python -m unittest discover -s tools -p "test_*.py"

Run candidate validation:
python tools/validate_banc_expansion.py --base banc-build-cache/current-subcircuit.npz --candidate banc-expanded-v888.npz --summary banc-expanded-v888-summary.json

The QA tool is a gate, not a graph builder. A passing report does not by itself
prove biological completeness or electrophysiological realism.
