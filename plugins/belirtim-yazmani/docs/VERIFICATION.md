# Release verification

English · [Türkçe](VERIFICATION.tr.md)

## 3.4.0 current qualification

See [QUALIFICATION-3.4.0.json](QUALIFICATION-3.4.0.json) for the actual stable deterministic suite, source inventory and rule/gate preservation evidence. Protocol 3.4 defaults to one complete independent blind reader and one clean stable round; public schema 3.0 and the other 21 rule bodies stay unchanged. Existing issued 3.3 requests/results are checked under their own original policy. Synthetic qualification is not real handoff reader/PNG execution, provider cost, hosted CI or SAP proof. Current-source statuses and preserved historical receipts are distinct.



## Historical 3.3.1 release-source qualification

The [versioned qualification receipt](QUALIFICATION-3.3.1.json) records the actual deterministic final-harness outcome, counts, skip reasons, runtime versions and preserved-rule/runtime identities. [RULE-COVERAGE.toon](RULE-COVERAGE.toon) adds current mappings for all 22 rules and protocol 3.3; these mappings identify partial deterministic coverage and do not replace workflow or semantic acceptance.

The receipt's source_snapshot_sha256 binds its complete source_files inventory. It deliberately excludes only this receipt and non-payload .git/.uz-runs/__pycache__/verification directories to avoid a self-hash cycle. The external delivery package manifest binds every final payload file, including the receipt. Raw run evidence and the delivery ZIP hash are kept outside the plugin. Reproduce with python -X utf8 -B scripts/check.py --final --evidence <external-path>.

The 8000-byte attachment limit, 22 rules, public handoff schema 3.0, review protocol 3.3, A-F gates, three independent full-scope readers and two consecutive clean rounds are unchanged. Local synthetic qualification does not prove native hook loading/trust, actual semantic readers, PNG inspection, provider cost, hosted CI or SAP execution. Those current-version statuses remain NOT_RUN.

## Historical 3.3.0 qualification scope

Use `python -X utf8 -B scripts/check.py --final` for stable final qualification. During edits `--changed <plugin-relative-file>` selects affected semantic regressions; unknown runtime/schema paths safely select the full suite. No automatic provider calls or repeat-until-green loop is included. Separate isolated Codex evidence must include complete plugin runtime/schema/vendor, exact target-read evidence and actual execution/usage where reported. Structural or synthetic PASS never becomes actual final-reader/vision/SAP proof. Save release results outside the plugin at an explicit evidence path; historical records below are not retagged.

On 2026-10-09 the final Windows suite ran 182 tests: 180 passed, no failures/errors, two skips (symlink privilege and the optional explicitly supplied real-source fixture). The complete-runtime native Codex run `byw-3.3.0-q6-final` passed all six candidate behavior cases and its negative translation control. Exact target reads, unchanged runtime/dependency payloads and actual command results were checked; old 3.2.2 failed the four repaired runtime cases. This is single-pass repair evidence, not statistical cost qualification or real three-reader/vision/approval/SAP acceptance. Native isolation initially exposed opaque-container and dependency/interpreter limits; those trials remain unqualified and were resolved without relaxing ACLs or copying credentials. Observed input totals over six tasks were 274091 baseline / 281174 candidate tokens; no general saving or fastest claim follows.

## Historical 3.1.0 qualification
On 2026-10-08, 104 plugin tests and 35 repository tests passed. Package, skill, catalog, language-pair, link and source checks passed. New regressions cover source_path-preserving PNG review, early required-reference rejection, supplied reference content, blind scenario inputs, actual asset/checker cache invalidation, selective UI/record reuse, malformed-profile diagnostics, functional/plan/response binding and question prerequisites. Private review protocol 3.1 rejects legacy reader records; the public 3.0 handoff schema and final gates remain unchanged.

A real native Codex smoke using the user's configured gpt-6.1-sol/xhigh completed two positive ownership/readiness cases and one negative translation control. The native skill inventory contained one enabled target, the exact SKILL.md hash was bound, actual replies were inspected and no runtime tools were used. The initial shell-mediated attempt selected the target but could not read it because of the profile's execution policy; that attempt is not successful skill application. This is bounded skill behavior evidence, not the three-reader/two-round handoff gate, Claude execution or comparative provider cost qualification.

Three local 15-file/no-Excel fixture runs retained the exact prior ZIP bytes while codec processes fell 27 to 6. Timing is specific to these synthetic runs. See `QUALIFICATION-3.1.toon` for hashes, measured medians and NOT_RUN boundaries. TOKEN-EVAL.toon below remains historical 2.0.1 evidence. Hosted CI, full handoff readers, Claude model execution, provider cost comparison and SAP execution remain NOT_RUN. The source is a reviewable uncommitted branch; no GitHub publication is implied.

## Historical 3.0.0 qualification
The release acceptance covers consultant/developer separation, ranked bounded options, delegated technical readiness, all-name prefixes, local file/document/pointer closure, atomic separate linked ZIPs and stale/unchanged check planning. Functional/neutrality/baseline/approval and final reader gates remain mandatory. Actual LLM, visual and SAP qualification for 3.0.0 is NOT_RUN; no 2.0.1 token result is extrapolated to this new contract. On 2026-10-02, the complete 85-test plugin suite passed, followed by 16 scoped context/contract checks and six affected saved-package checks after the final changes: 87 distinct plugin tests are covered. All 31 repository release-tooling tests passed. Repository/package/skill validators, six standalone-package checks, strict TOON rule-coverage decoding and whitespace checks passed. Claude strict manifest validation passed; isolated Codex plugin/read discovered localVersion 3.0.0 without installation or a model call. Only changed context and saved-package paths were retested after the complete suite. Hosted final-head CI is separate and must pass before merge.

## Historical 2.0.1 candidate evidence
Local 2.0.1 publication gates passed: repository validators, six standalone release packages, 71 plugin tests, 31 release-tooling tests, the standard-library package check and skill frontmatter validation. Claude strict manifest validation passed; isolated Codex `plugin/read` reported localVersion 2.0.1 and the updated shared skill, without installation or a model call. Hosted final-head CI is separate and must pass before merge.

On 2026-10-01, token audit `tca-20260930-002`, paired run `x8`, passed 20 cases across two variants with three repeats (120 real Codex runs). This is the exact discovery description applied in 2.0.1; the release version and documentation were then updated mechanically. See `TOKEN-EVAL.toon` for the recorded metrics and hashes.

Task quality stayed 1.00; invocation/non-invocation accuracy rose from 0.70 to 1.00. Cost per successful task index fell 24013.9 → 19491.3 (-18.8%, measured weighted-token index, not money or billing). Tool calls fell 4.73 → 4.03; failed calls 1.80 → 1.20; retries 1.80 → 1.07. The description estimate increased 74 → 91 tokens while the body estimate stayed 1753. Residual path failures remain. No controlled latency or TOON-versus-JSON benchmark was run.

Runner: codex-cli 0.153.4; configured model/effort: default; served model: unknown. Qualification is limited to this Codex configuration and suite; Claude model execution remains NOT_RUN. An isolated snapshot of auditor 1.5.1-codex.2 used Windows-only attempt paths, unchanged parent-plugin support, native workspace sandbox grading and the same pinned official TOON 4.1.1 codec through stdin. Positive/negative grading controls passed; ACLs, auth and isolation were not relaxed. Invalid infrastructure trials and two clarified test-output labels were excluded before the candidate comparison. This is not the full handoff reader/visual/tenant release gate.

## Original 2.0.0 evidence
Version 2.0.0; original pinned public source `1e7717606641a8dbd0e390142a739acd157bae38`.
The prepared distribution passed 71 local runtime/seeded-error tests and 49 A-F rule mappings.
Claude Code 2.1.285 passed strict manifest validation. Codex 0.153.4 `plugin/read` discovered
the common skill in an isolated profile without installing it or making a model call.

Repository publication changes English machine metadata, bilingual docs, permanent R-BYW IDs,
catalogs, private standalone redirects/archives and CI wiring. Runtime/checker/codec behavior stays
unchanged. Repository validators passed; 31 release-tooling tests and 71 plugin tests passed locally. Final-head CI remains separate and must be green before merge.

## Token boundary
The original 2.0.0 repository entry was locally counted at 1258 o200k_base tokens (tiktoken 0.14.0).
The pre-publication comparison of identical rules selected short Markdown over hybrid/TOON
instruction bodies. FS-TS data remains TOON. Reference files are loaded only when needed.
This is input-file counting, not end-to-end cost, billing, speed or semantic superiority.
The original 2.0.0 publication did not run Claude tokenization or a real model comparison; the later Codex result is recorded above.

## Unrun qualification
Actual three-reader semantic execution, actual visual reader qualification and SAP tenant,
activation, ATC, runtime and UAT are NOT_RUN. Fixtures simulate trusted review records for mechanical
tests; they are never fresh model or tenant evidence. A real handoff remains blocked until genuine
independent execution, owner confirmation and all current-snapshot release gates are complete.
Windows/Linux hosted CI is separate from local validation and must be green before merging.
