# Lab notebook

8 December2026 UTC. Michael Jorgensen with ChatGPT / Codex (OpenAI).

## 1. Current question

Update an older essay, run discriminating local experiments, and publish the paper, protocol, code and results publicly on GitHub. Public visibility explicitly selected by Michael during preparation.

## 2. Current model

Context can provide task-specific constraints and affect internal representations. Redundant explicit definitions might aid rule application. Unrelated reasoning demonstrations might or might not improve the tested behavior. Neither effect is assumed.

## 3. Competing hypotheses

Definitions aid the toy tasks; their information is already usable from examples and adds no benefit; or extra context harms performance. Unrelated reasoning priming improves performance, has no effect, or merely alters formatting/activations. A misleading definition may override examples or be ignored.

## 4. Assumptions

The two-rule task classes are explicit and four examples identify the target. Models have familiar-operation priors; their performance is not novel general reasoning. Short static prefixes are not equivalent to relational collaboration.

## 5. Experiments run

Primary pilot completed: six contexts on128 probes for two models,1,536 scored rows. Public pre-outcome registration 6b1e501. Then a separately registered, explicitly post-result copying/retrieval diagnostic,384 rows, registration0cfedd0. No primary rerun or endpoint changes.

## 6. Results

No registered definition or reasoning-seed benefit in either model; all four Holm p-values1.00. Primary constrained accuracy62-66/128 across the relevant contexts, near chance, with strong A bias. Geometry changed without a registered benefit. Copy controls passed64/64 in both models; Qwen also retrieved64/64 seen examples and selected64/64 explicitly supplied labels (63/64 native). Smol seen44/64 and explicit50/64 (47/64 native). Full scores and limits saved.

## 7. Failed approaches

Environment discovery initially searched too broadly for instructions; the owned search was stopped and replaced by direct parent-directory checks. A cold import took several minutes but completed. Neither operation evaluated a model. System Python lacked the rendering dependencies; an existing bundled ReportLab environment is available. No package installation.

## 8. Surprises / anomalies

Only8GiB physical memory and approximately2GiB available during setup, despite two cached models. Prospectively gate the optional larger model and use a bounded fp16 MPS run. No inference device substitution after outcomes.

## 9. Strongest evidence for

Prior primary function-vector results support task-specific internal representations. RSA provides corresponding-stimulus geometry measurement. These motivate the pilot, not its outcome.

## 10. Strongest evidence against

Recent function-vector work exposes format dependence. Geometry can change under irrelevant context and common offsets. A static prompt study cannot establish the benefit of a collaborative relationship.

## 11. Kill zones

No benefit if registered paired criteria fail. No replication if either model is unavailable or fails the same contrast. No general reasoning claim from four familiar toy families. No geometry-only surrogate for behavioral success.

## 12. Robust findings

Verified numerical context sensitivity is distinct from behavioral benefit. Both model runs and both follow-up runs completed within bounds. Separate algorithms verified labels/splits, frozen inputs, scores, and all primary RDMs. The original numerical/physical bridges remain unsupported. These are pilot observations, not general cognitive findings.

## 13. Speculative interpretations

Definitions as shared constraints could help human-AI coordination. Live joint refinement would require a separate budget-matched interactive experiment.

## 14. Newly discovered abstractions

Separate information availability, usable task specification, rhetorical framing, behavioral performance, and representation change.

## 15. Next best experiment

Completed and stopped. A stronger future study needs a preregistered competence gate on separate development items, stronger task-competent models, and new held-out task families. Any live collaboration study requires its own matched interaction budgets. No further neural runs planned or scheduled; later work needs a new protocol.

## 16. Confidence / remaining uncertainty

Pilot scale only. No comprehensive novelty search or independent reviewer. Source-reading depths and publication references will be preserved in the revised paper's evidence ledger.

## Public registration and execution start

Public registration 6b1e501286f41e77741c294701e1ad8dc8bf04d7 verified before the first model forward. All 18 cached model-file hashes and separate label checks passed. An initial freeze attempt ran before the hash receipt was ready and stopped without creating a manifest or commit; the completed check was then confirmed before freezing. No neural outcomes informed preparation.

## Final interpretation and operational closure

Both primary and diagnostic protocols were publicly committed before their respective forwards. The diagnostic was chosen after known primary outcomes and never treated as confirmatory or as a rescue. All four lifecycles exited 0; no caps/gates stopped them. Neural/loading wall summed 178.78 seconds, highest sampled CPU RSS 1,869,938,688 bytes, lowest sampled available 1,043,152,896 bytes. These monitors do not establish OS isolation or exact GPU peaks. No spending/download/training/edit. Main limitation: no predeclared task-native competence gate; near-chance results cannot decisively test a broader reasoning benefit. Candidate ties/low margins reported descriptively without rescoring. Numerical states contain published synthetic prompts only. Publication scan excludes local paths, private config/original PDF, logs, credentials and unrelated project files. Paper/figures/source/negative results credited to Michael with ChatGPT/Codex.

## Rendering and final audit

Eight-page PDF rendered and all page layouts inspected, with detailed result/figure checks. Poppler emitted a font-configuration warning on its first cold start but completed; repeated presentation renders do not rerun models. Exact sign-flip audit agrees with registered Monte Carlo tests; no scores/test rules changed. All original/diagnostic frozen files remain unchanged. Numerical records and post-result diagnostics clearly distinguished.


## Larger-model follow-up closed — 8 December 2026 UTC

The separate publicly preregistered Hugging Face attempt loaded Qwen3-8B and Mistral-7B-Instruct-v0.3 on an A10G-large after a prospectively amended L4 queue failure. Mistral completed 128 development predictions but failed competence: 36/64 style, 37/64 definition, below registered 55/64 and 58/64. Qwen failed instrument serialization before its development screen: model-specific generation defaults had overridden requested greedy generation and activated sampling. No main comparisons ran; missing results are not scientific nulls.

Preserved raw Mistral records, instrument/gate decisions, runtime receipts, frozen analysis and separate decoded verification, plus full failure diagnosis. A tiny random CPU Qwen3 regression check reproduced the generation override and verified explicit greedy flags; candidate correction kept separate from the frozen runner, with no corrected pretrained/GPU run. All original, diagnostic and larger-follow-up frozen files remain unchanged. The original paper and scores are untouched.

Both paid jobs are terminal; final active list empty. Conservative combined lifecycle allowance US$0.16 under the approved US$0.50 cap; exact invoice/balance unavailable. No third submission, post-outcome retry, top-up, subscription, training, weight edit or schedule. Stop under the declared limit. Results and limits are in followups/hf-larger-models/RESULTS.md. Any future corrected cloud study needs a new prospective registration and confirmed compute scope.
