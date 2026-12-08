# Post-result diagnostic: copying and seen-example retrieval

Registered after the primary pilot's null result was inspected. This is a diagnostic extension, not a changed primary endpoint, rescue, replication, or unseen-task improvement experiment.

## Motivation and known outcomes

Both primary models scored near50% across contexts and favored A strongly (Smol baseline124/128 A; Qwen113/128 A). No primary contrast met its criterion. All original outcomes remain unchanged. We now ask whether the same numerical pipeline can capture simple label copying and whether the models retrieve an answer already shown in the demonstrations.

## Frozen design

Use all64 existing worlds, with a prospectively selected target A when slot//2 is even and B otherwise, balanced32/32 per model and condition. Three diagnostic contexts:

1. `seen_example`: the original no-prefix task prompt and examples, but the final query repeats one demonstration whose answer is the selected target.
2. `explicit_answer`: the original no-prefix prompt with a genuine held-out query whose true label equals the selected target; immediately before Answer:, explicitly state the required correct label. This intentionally supplies the label and measures copying/instruction use, not reasoning.
3. `verbatim`: repeat Answer: <target> three times and request the next Answer:. No task computation is needed.

192 prompts per model,384 total. Use the exact primary model-runner and launch-monitor source, copied unchanged. Same model revisions, device, dtype, batch, candidate scoring, numerical checks, resource gates, and600-second limit per model. No model download, paid inference, weight edit, or primary rerun. Freeze and publicly commit all diagnostic data/code before these new forwards; the earlier results are known and disclosed.

## Analysis and stopping

Report constrained and native immediate-token accuracy and A-label frequency for every condition/model, with counts by target label. No p-values or confirmatory threshold: these are engineering/competence diagnostics. All three conditions disclose or repeat the answer in some form. High copying accuracy would show that output selection is usable in that easier setting; it would not establish competence on the held-out rule tasks. Low seen-example retrieval would expose a task-usage limitation without identifying its unique cause. Do not use a favorable control to reclassify the primary null as a positive effect.

The diagnostic generation verifies each selected label against frozen primary-world/probe records, checks target balance, and verifies single-token answer boundaries. A separate saved-result check recomputes answers/counts without importing the primary generator or analyzer. Stop after the planned sample or resource/instrument failure; preserve all records.
