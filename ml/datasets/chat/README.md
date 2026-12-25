# Sprint 3 fictional seed

[build_sprint3.py](build_sprint3.py) contains the 12 explicit event
families and their labeling rules. Each family has six variants: a complete
equal USD split, a missing payer, a negation, an unsupported recurring
charge, direct banter, and a corrected total drawn from chat history. Group
sizes and member IDs vary. The generated [manifest](sprint3_manifest.json)
records family, variant, partition and line number. The output files use the
v1 schema without extra metadata so the existing evaluator can read them.

Ten families and 60 rows are in [development](sprint3_dev.jsonl). Two
families and 12 rows are in [provisional test](sprint3_test.jsonl), or
16.7% of this seed. The test families are `puppet_show` and
`harbor_shuttle`. Their messages are separately written and do not reuse
the development wording templates. Their hashes and counts are in
[the freeze record](sprint3_freeze.json).
Run `python datasets/chat/build_sprint3.py --check` from `ml` to validate
schema, hashes, line mapping, disjoint families and exact input duplicates
against the earlier development and challenge files. The check does not
rewrite data. Regenerating the files requires an intentional new freeze
record and version.

These examples were generated from a small set of templates and labeled by
construction. They have **not** received independent human label review.
An automated exact-input check found no duplicates across this seed and the
earlier files. A lexical comparison of final messages found a highest
development-versus-test similarity of 0.671 using `difflib.SequenceMatcher`.
That heuristic does not establish semantic independence. A person still
needs to review near-duplicates and labels.
They test data plumbing and known failure modes, and the provisional test
partition must remain unseen by model tuning. The repeated structures mean
that even a family-level split has limited independence. Expand lexical,
roster, state and route diversity before final testing. Record reviewer
identity and decisions when human review occurs. Do not use the earlier
50 development chats or 20 diagnostic challenge chats as a held-out set.

## Human label review

Use the [blind review packet](sprint3_blind_review.csv) for the first
independent pass. It has the roster, four prior messages and final message,
with no proposed route or rationale. All 72 rows start with `review_status`
set to `pending`. Supply a
`reviewer_id` and ISO `reviewed_date`. Set the status to `reviewed` and fill
`reviewer_route`, `reviewer_tool`, and `reviewer_arguments_json`. Empty tool
means null; use `{}` for empty arguments. If the label cannot be decided,
set `unclear` and explain the question in `reviewer_notes`. Run
`python datasets/chat/check_blind_review.py` after editing. It validates
every entry against the v1 schema and prints disagreement IDs only after
all cases are reviewed or resolved.

The [labeled review packet](sprint3_review.csv) shows the current labels
and rationales for adjudication after the blind pass. It has one row per
case with the roster, chat, expected label and a short rationale. All rows
also start with `review_status` set to `pending`. Supply a
`reviewer_id` and ISO `reviewed_date` when reviewing a row. For a correct
label, set it to `accepted`. For a correction, set it to `corrected`, fill
`reviewer_route`, `reviewer_tool` and `reviewer_arguments_json`, and explain
the change in `reviewer_notes`. For an ambiguity, set it to `unclear` and
write the unresolved question in `reviewer_notes`. Empty tool means null.
Use `{}` for empty arguments. Keep reviewer fields blank when accepting.

Run `python datasets/chat/check_review.py` from `ml` after editing the labeled CSV.
It checks case IDs, status values and corrected predictions against the v1
schema and trusted roster. It does not change the frozen files. Resolve
all `unclear` rows, adjudicate corrections, update source and output data,
then deliberately create a new freeze version. Record who reviewed labels
and when before calling the partition human reviewed. No reviewer identity
or review approval has been recorded yet.
