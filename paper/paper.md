# The Architecture of Emergence

## Definitions, context, and testable changes in representation

Michael Jorgensen (@jorgy72), with ChatGPT / Codex (OpenAI)

Working paper, 8 December 2026. A critical revision of an earlier model-generated essay. The earlier model and original prompting history are unknown. This document is not peer reviewed.

### Abstract

An attractive synthesis can connect self-organization, neural representations, information geometry, and human-AI interaction without establishing a common mechanism. This revision keeps a narrower question: how do definitions and examples make a task usable to a language model, and how can we distinguish useful changes from changes in style or internal activations? We separate physical reduction, statistical representation, behavioral improvement, and collaboration. Primary research supports task-specific function vectors and methods for comparing relational representations, with important limits concerning format dependence and causality. We correct unsupported numerical and physical bridges in the earlier essay and introduce a preregistered local pilot using familiar synthetic rules. The pilot compares explicit definitions and unrelated reasoning seeds against controls, scores behavior separately from representation change, and preserves negative and unavailable evidence. Across 1,536 evaluations, neither context intervention met the registered benefit criterion in either model; both models remained close to chance and strongly favored one answer label. Internal geometry nevertheless changed. These observations limit the present test and cannot establish a general theory of emergence or the value of live human-AI collaboration.

### 1. A definition makes a question answerable

Discovery often begins with an intuition before a precise definition exists. A researcher notices a resemblance, tries a description, encounters an exception, and revises the description. A useful definition stabilizes the distinctions that subsequent reasoning must respect. It tells us which examples belong, which do not, and which observations would expose a mistake.

This suggests a practical account of human-AI inquiry. The participants can maintain an external working specification: terms, examples, counterexamples, constraints, and criteria for success. Each exchange may revise that specification and change the next search. Calling it shared means that both contributions address the same public specification; it does not assert identical internal representations. A written definition can also be wrong or unhelpful. Its value lies in what it enables us to explain, predict, or accomplish.

The empirical question is whether a particular way of constructing this specification improves subsequent work. That question is smaller than a theory of intelligence, but it has measurable outcomes. The present static-context pilot is one preliminary component. It does not implement the repeated interaction needed to test joint refinement itself.

### 2. Four claims that should remain distinct

**Physical reduction.** Some systems near specified instabilities admit useful descriptions in terms of a small set of collective variables. This is not the assertion that their microscopic degrees of freedom disappear or that one variable describes every observable completely. A reduction needs assumptions, a regime of validity, and errors appropriate to its purpose.

**Statistical representation.** A collection of measured neural responses may have a low-dimensional description or a reproducible similarity structure. That is a statement about the data and analysis. It does not automatically identify a physical order parameter, a bifurcation, or a direction of causation.

**Behavioral improvement.** An intervention can change internal responses while leaving accuracy unchanged or making it worse. Improvement requires a declared objective and evaluation on cases that did not determine the intervention.

**Collaboration.** A human and a model can jointly produce a useful result even when neither contribution is well described as synchronization. A test of collaboration must compare interactive processes while accounting for time, information, and inference budgets. A static prefix cannot supply that comparison.

These claims can inform one another. Establishing one does not establish the others.

### 3. What existing research supports

Todd and colleagues identified compact task-associated activation patterns in autoregressive language models and used causal interventions to trigger demonstrated functions in other contexts [1]. The inspected work includes translation, lexical relations, inflection, and classification. This is evidence for task-specific mechanisms of in-context performance. It is not evidence that any transcript exhibiting sophisticated reasoning induces a broadly superior cognitive state.

Later work by Opielka and colleagues distinguishes function vectors with strong task effects from representations selected for stability across formats [2]. Across four models and seven relational tasks, the reported function vectors retain substantial format information; more invariant concept vectors can transfer more consistently in the tested settings while giving smaller gains. This makes format variation a substantive control rather than a cosmetic detail. These results remain bounded by their tasks and intervention procedures.

Representational Similarity Analysis, or RSA, compares patterns of dissimilarity between corresponding experimental conditions [3]. Suppose the same 128 items are presented under two contexts. Each context gives a 128-by-128 matrix whose entries describe how differently the system responds to each pair of items. The matrices can be compared even when individual units do not correspond.

The correspondence among items still matters. Comparing a matrix indexed by a seed transcript with another indexed by unrelated test items is not well defined merely because both matrices are square. One must specify common probes or a justified mapping. Similarity also depends on the selected units, layers, token positions, distance measure, and preprocessing. RSA is an instrument for testing representational hypotheses, not proof of causal equivalence or shared experience.

The three-scale feature structure reported by Li and colleagues is relevant background [4]. It does not imply that every concept occupies a single fixed location or that sparse autoencoders necessarily recover unique meaningful components. Sparsity is a constraint on a fitted representation, not a guarantee of interpretation.

### 4. Where the earlier synthesis crossed its evidence

The mouse and artificial-agent study by Zhang, Phi, and colleagues reports shared and unique neural subspaces during interaction, larger shared subspaces in GABAergic than glutamatergic mouse neurons, and behavioral disruption after selective interventions in artificial agents [5]. Those are meaningful results. They do not establish that the shared component is tempo rather than information, that it obeys a slaving principle, or that the same mechanism operates between a person and a chatbot. We inspected the primary abstract, not a complete methods audit; this limitation belongs beside the interpretation.

The earlier essay also treated quantum geometry and information geometry as interchangeable explanations. A quantum geometric construction requires a specified state space and the relevant phase or gauge structure; evocative words such as curvature do not provide them. Conversely, saying that ordinary feature spaces have no possible coordinate or gauge redundancy is too categorical. The problem is the missing construction and observable, not a prohibition against mathematical analogies.

Fisher information is a legitimate local measure of distinguishability for a specified statistical model under suitable regularity conditions. It requires choosing the model family, parameters, and observation distribution, and it can be singular when parameters are not identifiable. It does not automatically measure semantic distance or validate an unspecified geometric account. The current pilot uses cosine distances between activations, not a Fisher metric.

The corrected essay's broad physics discussion is therefore retained only as motivation for careful reductions. No universal equation or experimentally demonstrated common mechanism is proposed here.

### 5. The 1.58 comparison still needs a mechanism

Kurz and colleagues studied mitochondrial membrane-potential oscillations in cardiac cells under metabolic or oxidative stress [6]. Their abstract reports a temporal fractal dimension of 1.27 +/- 0.11 for the largest synchronous cluster and 1.58 +/- 0.10 for the remaining mitochondria, described as closer to Brownian noise. This is not a measurement of the spatial branching architecture of a mitochondrial network, nor a universal measure of healthy optimization. The earlier reference's attribution to Aranyi was inaccurate.

The number log2(3), approximately 1.585, is the entropy in bits of three equally likely symbols. It is also the similarity dimension of the ideal Sierpinski triangle. Those exact mathematical facts do not connect either object to the measured roughness of a biological time series. An explicit mechanism or derivation is still missing. Unequal symbol probabilities change entropy, and a ternary weight alphabet does not imply that every implementation stores each individual weight in exactly 1.585 physical bits.

The uncertainty on the biological measurement spans many nearby constants. A match to the golden ratio or to log2(3) cannot identify a mechanism. Nor does a few-percent discrepancy, on its own, refute a constant within that uncertainty. Searching among attractive numbers after observing a measurement is not a discriminating test.

Likewise, 1/f spectra are not a unique signature of criticality. Bedard and colleagues reported 1/f scaling in global brain signals while neuronal activity was inconsistent with the corresponding critical-state interpretation, and proposed an alternative model [7]. This does not disprove every criticality account. It does rule out treating 1/f alone as sufficient evidence. Universal numerical conversions between spectral slopes and estimated time-series fractal dimensions require assumptions about the process, measurement, and estimator; this paper makes no such conversion.

### 6. Preregistered pilot

The protocol, data, encodings, analysis, and verification code were frozen before neural evaluation. The repository preserves the exact public registration commit, model revisions, file hashes, predictions, numerical states, and resource receipts. This is a small deliberately artificial pilot, not a new benchmark of general intelligence.

**Tasks and held-out inputs.** Four families concern number comparison, parity, first-versus-last-character membership, and relative string length. Each of 64 worlds has one of two disclosed rules, four examples that identify it, and two new probes, one positive and one negative. Rule direction, answer-label mapping, and two wording templates are counterbalanced. Test numbers use a separate range; test strings use separate lengths or alphabets where applicable. A separate algorithm checks ground truth, identifiability, splits, and counterbalances. The neural evaluator receives only the published prompts; the explicit solver is used to create and verify labels, not to produce model answers.

**Contexts.** Every context supplies the same task description, label mapping, and examples. Six conditions add no prefix, a neutral note, fluent general advice, the correct definition, a conflicting opposite definition, or a worked category inference on a separate topic. The five nonbaseline prefixes have exactly 96 tokenizer-specific tokens. Common filler and newline padding control prefix length; the no-prefix baseline has a different position and is secondary. The two principal contrasts compare the definition and reasoning contexts separately against the style control. These packages are not matched in every semantic or rhetorical respect.

**Models and compute.** The primary candidate is SmolLM2-360M and the secondary is Qwen2.5-0.5B, both cached base models at pinned revisions [8,9]. They are not contemporary instruction-tuned assistants. Inference uses fp16 on Apple MPS, one model at a time, batch 4, without training or weight editing. Prospective memory gates and a 600-second cap apply to each model. Missing or stopped runs are reported as unavailable evidence, not zero effects. Numerical checks compare repeated batches and batch 1 with batch 4 before outcomes are interpreted.

**Behavior.** The primary score chooses between the single-token completions A and B by their logits. We separately report unrestricted immediate-next-token accuracy and the probability mass assigned to the two candidates. Constrained choice is not fluent generated-answer performance. The two probes are averaged within a world for paired comparisons. A stratified world bootstrap supplies 95% intervals; cluster sign-flip tests and Holm correction cover the four planned model-by-contrast hypotheses. An individual benefit requires at least five percentage points and adjusted p<0.05. Replication requires both models to pass the same contrast. Multiple synthetic worlds are not multiple independent models or real-world domains.

**Representations.** Last real-token block outputs are recorded at one-quarter, one-half, and three-quarters of model depth. The same probe IDs index every condition. Cosine RDMs are computed both directly and after centering each context across probes. We report changes in mean state, relational stability relative to baseline, and association with a prespecified task-family RDM. Centering helps distinguish a shared offset from changes in relations, but does not establish a unique semantic geometry. All representation analyses are descriptive; no mediation intervention is performed.

### 7. Results

<!-- RESULTS_START -->
Both models completed all 768 registered prompts, for 1,536 scored evaluations on 128 shared probes. No resource gate or stopping cap was triggered. Both repeat and batch-size checks passed; maximum observed batch-1-versus-batch-4 candidate-logit discrepancy was 0.015625. Separate label, prediction, aggregate, frozen-file, and RDM checks passed. A post-result exact sign-flip calculation agreed with the registered Monte Carlo tests within sampling error; original tests and scores were retained.

| Model | Style | Correct definition | Unrelated reasoning seed | No-prefix baseline |
|---|---|---|---|---|
| SmolLM2-360M |65/128|65/128|62/128|64/128|
| Qwen2.5-0.5B |66/128|64/128|65/128|63/128|

These are constrained A/B counts. Native immediate-token correct counts happened to be identical in every condition; average probability on the two candidates ranged from 0.773 to 0.956. Conditional scores should still not be conflated with unrestricted multi-token answering.

The definition-minus-style gain was 0.00 percentage points for Smol (95% world-bootstrap interval [-3.91, 3.91]) and -1.56 points for Qwen ([-6.25, 2.34]). The reasoning-minus-style gain was -2.34 points for Smol ([-5.47, 0.78]) and -0.78 points for Qwen ([-4.69, 3.12]). All four Holm-adjusted p-values were 1.0000. Neither individual nor replicated registered benefit was observed. These estimates do not establish that the interventions never help elsewhere.

The models showed a strong A-label preference: 124/128 no-prefix Smol predictions and 113/128 no-prefix Qwen predictions were A, despite balanced correct labels. The conflicting definition changed eight predictions relative to style in each model, but yielded 65/128 and 64/128 correct against the original rule. This provides no clear evidence of reliable rule use or reliable following of the opposite definition.

Internal states changed. At the last sampled block (Smol 24, Qwen 18), a neutral prefix shifted the mean activation by 1.23 and 1.09 times each model's no-prefix probe spread. Centered RDM correlations with no-prefix baseline were 0.946 and 0.938 for the reasoning condition, and 0.963 and 0.959 for style. Relations changed while remaining substantially correlated. The no-prefix comparison also changes position and padding; these quantities do not isolate reasoning-specific content or demonstrate a causal mechanism.

![Registered primary effects](../output/primary-effects.png)

The observed combination is context sensitivity without a registered performance benefit, on a task format these small base models used poorly. Near-chance accuracy and label bias substantially limit the test of any broader cognitive hypothesis. A separately registered post-result diagnostic tested copying and retrieval in 384 additional prompts, using unchanged model-runner code. Its public registration disclosed the already-known primary outcomes. Each control contained or repeated the answer in some form; none was a new reasoning test.

| Model | Seen-example retrieval | Explicitly supplied label | Verbatim continuation |
|---|---|---|---|
| SmolLM2-360M |44/64|50/64|64/64|
| Qwen2.5-0.5B |64/64|64/64|64/64|

The table gives constrained-choice counts. Native immediate-token counts for the explicitly supplied-label control were 47/64 for Smol and 63/64 for Qwen; the other native counts matched constrained counts. These diagnostics show that both models can produce both labels in an easy copying setting, and that Qwen can retrieve a repeated demonstration in this format. They do not identify a unique cause of the primary failure or convert it into a positive context effect.

Across the four model lifecycles, neural execution plus loading took approximately 179 seconds. No resource gate or cap stopped a run. The highest sampled CPU RSS was 1.87 GB, and the lowest sampled system-available memory was 1.04 GB; these are sampled observations, not exact unified-memory/GPU peaks or OS isolation. There was no paid inference, new model download, or weight editing.


<!-- RESULTS_END -->

### 8. What would count as useful evidence?

A definition benefit would show that a redundant explicit statement helped these models use information already identifying the toy rule. It would not show that definitions create intelligence, that verbal definitions are necessary for all cognition, or that the models learned the operations from scratch.

A reasoning-seed benefit would concern these prompts, models, and held-out inputs. A stronger claim about transferable reasoning would require fresh task families, multiple independently selected seeds, stronger models, matched information and budgets, and success under changed wording. The present four families are simple familiar operations; even a positive result cannot by itself establish broad transfer.

An internal change without a registered behavioral benefit would still be informative about context sensitivity. It would not rescue the improvement hypothesis. Failure, missing replication, or formatting problems must remain visible. A failed resource gate says nothing about the unrun model's capabilities.

A future test of relational inquiry should compare a human and model jointly refining a specification against static and noninteractive conditions with matched budgets. It should score externally checked work, retain failed ideas, and record how definitions changed. That is a separate study, not an interpretation that can be read out of a static activation matrix.

### 9. Limits and scope

The investigation uses selected primary sources and targeted methods inspection, not a systematic review or comprehensive novelty search. The pilot is small, synthetic, and sensitive to its language, familiar operations, prefix padding, tokenization, and low-precision hardware. A post-result numerical diagnostic found four exact candidate-logit ties in Smol and 15 in Qwen; 108/768 and 185/768 choices respectively had an absolute logit margin below 0.1. The declared A tie rule and fp16 arithmetic therefore matter for some individual decisions; scores were not changed or recomputed under a new rule. Candidate-restricted scoring may look substantially better than native text continuation; both must be visible. A context can alter format or answer bias rather than reasoning. This pilot did not preregister a task-competence gate on separate development items. Its numerical controls validate the instrument rather than the models' ability to use the task specification. That omission substantially limits interpretation of the near-chance behavioral results. A stronger study should freeze a separate competence gate before its main evaluation. The available controls reduce some ambiguities and leave others.

The reasoning seed is one short two-step category inference, not an extended transcript of sophisticated reasoning. This affordable pilot therefore does not instantiate the strongest version of the earlier essay's proposal.

The same exposed assistant prepared the experiment, interpreted it, and wrote a separate-algorithm verifier. Algorithmic agreement is useful for detecting bookkeeping mistakes but is not independent scientific review. No claim about consciousness, universal criticality, biological synchronization, or a new mathematical discovery follows. The project is a reproducible investigation of a narrow question, open to correction.

### 10. Evidence access and attribution

For [1], we inspected causal intervention methods, models, task definitions, portability results, and selected controls; no code reproduction. For [2], we inspected methods 2.1, results 2.2, and steering 3.1-3.2, not every supplement. For [3], we inspected RDM definitions, comparison methods, and a same-stimulus example. For [4-7], the central factual statements here are limited to inspected primary abstracts and publication records; full methods were not audited. Full-text access failures are recorded in the source ledger. Model identities/revisions [8,9] were checked against primary model cards and cached file hashes.

Michael supplied the original essay and the research direction. ChatGPT / Codex prepared the revision, code, experiments, and analysis under his direction. The runtime model identifier is not independently verified. The earlier essay's generating model is unknown. Credit for existing findings remains with the cited authors and model developers.

### References

[1] Todd E, Li ML, Sharma AS, Mueller A, Wallace BC, Bau D. Function Vectors in Large Language Models. ICLR 2024; arXiv:2310.15213v2. https://arxiv.org/abs/2310.15213

[2] Opielka G, Rosenbusch H, Stevenson CE. Causality != Invariance: Function and Concept Vectors in LLMs. ICLR 2026; arXiv:2602.22424v1. https://arxiv.org/abs/2602.22424

[3] Kriegeskorte N, Mur M, Bandettini P. Representational similarity analysis - connecting the branches of systems neuroscience. Frontiers in Systems Neuroscience 2:4, 2008. https://doi.org/10.3389/neuro.06.004.2008

[4] Li Y, Michaud EJ, Baek DD, Engels J, Sun X, Tegmark M. The Geometry of Concepts: Sparse Autoencoder Feature Structure. Entropy 27(4):344, 2025. https://doi.org/10.3390/e27040344

[5] Zhang X, Phi N, Li Q, et al. Inter-brain neural dynamics in biological and artificial intelligence systems. Nature 645:991-1001, 2025. https://doi.org/10.1038/s41586-025-09196-4

[6] Kurz FT, Aon MA, Schlemmer HP, Jende JME, O'Rourke B, Armoundas AA. Fractal dynamics of individual mitochondrial oscillators measure local inter-mitochondrial coupling. Biophysical Journal 122(8):1459-1469, 2023. https://doi.org/10.1016/j.bpj.2023.03.011

[7] Bedard C, Kroeger H, Destexhe A. Does the 1/f frequency scaling of brain signals reflect self-organized critical states? Physical Review Letters 97:118102, 2006. https://doi.org/10.1103/PhysRevLett.97.118102

[8] HuggingFaceTB. SmolLM2-360M model card and weights, revision f8027fd0eaeea54caa13c31d31b9fdc459c38b49. https://huggingface.co/HuggingFaceTB/SmolLM2-360M/tree/f8027fd0eaeea54caa13c31d31b9fdc459c38b49

[9] Qwen. Qwen2.5-0.5B model card and weights, revision 060db6499f32faf8b98477b0a26969ef7d8b9987. https://huggingface.co/Qwen/Qwen2.5-0.5B/tree/060db6499f32faf8b98477b0a26969ef7d8b9987
