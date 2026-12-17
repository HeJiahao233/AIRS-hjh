# Fresh native ARIS manuscript review

Review date: 2026-12-17. Route: native Codex reviewer, fresh assigned reviewer task `/root/aris_paper_review`. Scope: manuscript source, experiment and analysis implementation, completed metrics, saved predictions/models/splits, protocol tests, and selected primary literature pages. Source files were not modified.

Identity evidence: the host identifies this reviewer as Codex based on GPT-6; the exact serving model suffix and actual effort are not exposed. Do not substitute the skill requested `gpt-6-astra`/`xhigh` for an observed identity. Classification: **same-family / provisional**. This is not cross-family acceptance, external peer review, or a venue acceptance. No additional reviewers were spawned.

## Verdict

**Scientifically coherent controlled baseline study, with no critical numerical or leakage defect found. Almost ready as a reproducible research report after the two major delivery/analysis fixes below.** The Gaussian result is correct and appropriately limited; the real simulated-channel experiments support the explicitly scoped dataset reversal. The evidence does not establish a new general acquisition theorem or competitiveness with current learned semantic communication systems. The paper already largely respects those limits. Publication to GitHub is reasonable once the PDF/build and dependency packaging gates are completed. A CVPR-style template is not evidence of CVPR-level novelty or submission readiness.

Score: 6/10 for this scoped report. Outstanding MAJOR findings prevent an unconditional positive completion gate. PDF layout/page count and final release packaging were not yet reviewable at the snapshot, so this review must not be recorded as a completed visual/submission gate.

## Verified evidence

- The run finished: environment.json records train=12000, test=1000, seeds 0/1/2 and both datasets. metrics.csv contains **1326 rows and 1326 distinct condition/seed/budget keys**, corresponding to 102 policy trajectories.
- Independently recomputed all 1326 accuracies from each saved NPZ `pred` and `target`; every CSV accuracy matches exactly.
- Main four-token numbers agree with source: MNIST task trace 84.1333%, margin 80.9333%; Fashion-MNIST task trace 75.4667%, margin 77.7000%. The differences are -3.2000 and +2.2333 percentage points respectively. At four attempts the charged totals are exactly 132 and 148 bits, or 12.1212% extra for margin.
- `python token_communication/test_protocol.py` passed all three tests. It verifies cache/batch covariance consistency, row count and budgets, main-condition full-budget prediction equality and unique routes, and BPSK BER consistency. Only harmless unclosed-file ResourceWarnings appeared.
- The train/test separation is implemented correctly. PCA, standardization, covariance, classifier and quantizer use training samples only. Acquisition never inspects test labels; labels supply evaluation stratification and scoring. Passing `y` to Receiver.run currently only determines its length.
- Shared pre-sampled noisy coefficients and round-indexed erasures provide a valid common-random-numbers coupling for one-shot acquisitions. The policies access selected coordinates only. Scheduled covariance policies can be reproduced at both ends with the shared success mask; four index bits for the value-dependent policy are a consistent logical protocol assumption.
- Under independent additive Gaussian observations, conditioning gives exactly the stated covariance reduction. D=A V^-1 A^T is positive semidefinite. Trace and fixed-pair reductions are exact surrogate objectives, not classification guarantees. The manuscript explicitly distinguishes the actual quantized BPSK simulator from its approximate Gaussian receiver.
- The cited recent works were checked against primary pages: [KDC, USENIX NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/chen-xingyu), [token importance, IEICE](https://www.ieice.org/publications/search/summary.php?id=142324&lang=en&tbl=ken), [Covert et al., ICML 2023](https://proceedings.mlr.press/v202/covert23a.html), and [Valancius et al., ICML 2024](https://proceedings.mlr.press/v235/valancius24a.html). The author/title/year metadata and the limited descriptions attached to those citations agree with the primary records. This was a targeted verification, not a systematic novelty search or full independent audit of every reference.

## CRITICAL

None found in the inspected implementation, saved results or surrogate derivation.

## MAJOR

### M1. Report the actual integer equal-bit operating points central to the title

Location: Experiments, “The cost of value-dependent feedback”; Figure 1.

The text correctly warns about differing token costs and fractional-token interpolation, but its main numerical comparison still supplies equal-token accuracy. The key 132-bit example states the allowed token counts without giving the resulting accuracy. This leaves the central question “worth its bits” incompletely answered in prose; a line plot also invites interpolation despite its warning.

Concrete fix: add a compact equal-bit table or numerical paragraph using the existing trajectories, with k=floor(B/cost) capped at12. No new run is necessary. Verified examples at 8 bits and8 dB:

| Dataset | Budget | Trace k / accuracy | Margin k / accuracy |
|---|---:|---:|---:|
| MNIST |132|4 /84.13%|3 /74.70%|
| MNIST |148|4 /84.13%|4 /80.93%|
| Fashion-MNIST |132|4 /75.47%|3 /74.47%|
| Fashion-MNIST |148|4 /75.47%|4 /77.70%|
| Fashion-MNIST |198|6 /77.77%|5 /78.73%|

State that Fashion-MNIST's feedback advantage depends on the available bit budget as well as dataset. A step plot or prominent markers would make realizable operating points clearer. These comparisons should remain descriptive rather than claims of statistical significance.

### M2. Complete and verify the reproducibility/build deliverables before asserting release completeness

Location: Reproducibility and checks; Appendix Parameters and Reproduction; release directory.

At the reviewed snapshot there is no dependency manifest in token_communication, no installed-package version list beyond NumPy in environment.json, no built manuscript PDF/log, and no local reproduction README. The appendix nevertheless says exact dependency versions are supplied and provides an unqualified three-script regeneration instruction. A private `.deps` directory and one machine's Python/NumPy metadata are insufficient for a portable release, especially for PCA/logistic solver behavior and figure generation.

Concrete fix: add pinned or bounded install requirements covering NumPy, scikit-learn, SciPy, matplotlib and threadpoolctl (and a complete observed package-version record), a working-directory-explicit README, and verify the documented run/test/analysis/build commands. Compile with BibTeX resolution, inspect the PDF for clipping/table overflow, missing glyphs and references, and record the main-body and total page counts. Ensure a PDF plus all figure/table inputs are in the final GitHub package. The release also contains seed9 smoke NPZs; remove them from the published result set or clearly segregate/document them so glob-based analyses cannot accidentally mix smoke and final runs. Preserve the current valid final results.

## MINOR

### m1. Make the uncertainty of the headline Fashion-MNIST difference explicit

Location: Abstract/main accuracy comparison and statistical reporting.

The paper properly reports descriptive SDs and acknowledges overlapping subsamples, so it does not currently make a false significance claim. However, the +2.23pp four-token mean has paired seed differences **[-0.1,+3.1,+3.7]pp**, SD2.04pp. One seed slightly favors task trace. MNIST differences are [-3.9,-2.9,-2.8]pp, SD0.61pp. Add the three paired differences or mean plus paired SD near the result/appendix; qualify the claim as a mean over the tested seeds. Do not turn the three overlapping subsamples into a population confidence claim. The six-token Fashion differences [1.4,1.6,2.2]pp may also be informative.

### m2. Narrow causal wording in the baseline progression

Location: main accuracy comparison, “This progression isolates the benefit of accounting for conditional redundancy and class-logit uncertainty.”

These rules change more than one scoring ingredient (fixed relevance omits conditioning and noise normalization; reconstruction changes the target). They demonstrate the performance of the complete rules but do not separately identify each mechanism. Replace with a direct observational statement about task trace's higher mean accuracy, or add a distinct ablation only if a mechanism-level claim is desired. A new ablation is not needed for the current scoped study.

### m3. Keep workflow bookkeeping outside the scientific manuscript

Location: Appendix Construction and Availability.

AI assistance disclosure is reasonable. The statement about a “fresh same-family review” and the repository “designated in accompanying delivery notes” reads as drafting/workflow bookkeeping and is not a persistent availability citation. Keep detailed ARIS review status in the repository log, retain a concise assistance statement, and replace the indirect repository reference with its actual stable URL once published. Avoid claiming review completion before this review and subsequent fixes are recorded.

### m4. Clarify two small implementation/release details

Location: run_experiments.py budget comment; test_protocol.py coverage; analysis script.

The comment says “adaptive/random requests carry 4 index bits” although the code correctly charges only margin and the manuscript correctly describes shared schedules. Correct the stale comment. Tests check route uniqueness and full-budget equality only for the main condition; the manuscript's blanket test description would be more precise if it named that scope, or the cheap saved-artifact checks can be extended to every trajectory. Add unique-key/three-seed assertions to analyze_results.py so partial or repeated CSV groups cannot silently become paper tables. Close CSV handles with context managers to eliminate ResourceWarnings.

## Completeness and boundary assessment

The paper contains a self-contained abstract, motivation, related work, full system/receiver definitions, explicit logical bit accounting, a valid short algebraic surrogate proof, empirical results, limitations, conclusion and complete mean-budget tables. Since the result is an algebraic identity rather than a substantial new theorem, the existing proof is adequate; a grander theorem presentation is unnecessary. The limited learned-policy baseline family, two small grayscale datasets, ideal reliable control and omitted physical overhead are disclosed and should remain attached to the study's scope. No need to add generic caveats throughout the text.

The layout/page-limit, >=1-page related-work requirement and final citation/reference resolution require the compiled PDF. This source-only review cannot certify them. Final release claims must be updated to the observed packaged state. Same-family status remains provisional even if all substantive issues are fixed.
