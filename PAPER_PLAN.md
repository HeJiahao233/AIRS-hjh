# Paper plan: Receiver-directed token communication over noisy wireless links

## Problem
A receiver has four local corner patches and requests any of twelve remote patches. Each patch is encoded as four quantized PCA coefficients. The downstream task is classification, rather than pixel reconstruction.

## Claims to test (not predetermined conclusions)
1. Conditioning acquisition on the current top-two classification margin can improve early-budget accuracy relative to fixed relevance, random acquisition, and reconstruction variance reduction.
2. Feedback must be charged in bits; channel noise and precision can change which policy is best.

## Evidence matrix
- MNIST and Fashion-MNIST; three stratified training/test subsamples (seeds 0,1,2).
- Train 12,000 samples; evaluate 1,000 official test images per seed. Policies share trained models, subsets, quantization, and AWGN draws.
- Main: 8-bit coefficients, Eb/N0=8 dB, all 0--12 acquisition budgets.
- Ablations: 4-bit coefficients; Eb/N0=0 and 4 dB; independent packet erasure probability 0.2.
- Policies: random, static task relevance, reconstruction covariance trace reduction, task-logit trace reduction, top-two margin variance reduction.
- Total bits include four request index bits for interactive policies, four coefficient payloads, and a one-bit acknowledgment. Static schedules use implicit addresses.
- Save predictions, acquisition sequences, split indices, tokenizer/classifier parameters, aggregate CSV, environment, and source-data hashes.

## Scope
This is an empirical and analytical study of a simple linear Gaussian acquisition rule, not a new foundation model or a deployment evaluation. The Gaussian posterior and additive quantization/channel-noise approximation must be stated as approximations. Local side information is assumed co-registered. Feedback is idealized as error-free; its logical bits are charged, but channel coding, framing, energy and latency are not modeled.

## Manuscript structure
Abstract; introduction; related work; system model; acquisition rule and proof of surrogate variance reduction; experiments; limitations; conclusion; bibliography; supplementary tables and implementation details.

## ARIS provenance
Workflow adapted from local `skills/skills-codex/experiment-plan`, `paper-write`, and shared writing/reviewer guidance. Fresh same-family reviewer required after drafting. Same-family review can yield provisional status only; it is not cross-model acceptance.
