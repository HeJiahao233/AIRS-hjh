# Response to fresh ARIS review

The fresh same-family review is preserved verbatim in ARIS_REVIEW.md. Its exact serving-model suffix was not exposed. The review is provisional, not external peer review.

- **M1 resolved:** added Table 2 with realizable integer equal-bit results at 68, 132, 198 and 264 bits, for 4- and 8-bit task-trace and margin policies. Explained the reversal at 132 bits and the different result at 198 bits. No new experiments were needed.
- **M2 resolved locally:** added pinned requirements, recorded observed dependency versions, reproduction README, and packaged model/split/prediction artifacts. Compiled with original CVPR2026-v1(latex) style, T1 Times text encoding, resolved bibliography and cross-references. Final PDF: 10 pages; main text and references end on page 7; supplementary material begins on page 8. All pages rendered and visually inspected. No unresolved references, replacement glyphs, font substitution warnings or overfull boxes in the final checks. First-use Tectonic emits a Fontconfig configuration message, but embeds the requested Times fonts and produces the validated PDF.
- **m1 resolved:** added paired per-seed four-token differences and their sample standard deviations, explicitly descriptive.
- **m2 resolved:** replaced causal mechanism-isolation language with an observational comparison of the criteria.
- **m3 resolved:** removed same-family reviewer bookkeeping from the scientific manuscript; retained ARIS construction and AI-assistance disclosure. Added designated persistent repository URL. Repository accessibility is verified at publication, separately from this local check.
- **m4 resolved:** corrected budget comment; closed test CSV handles; analysis requires 1326 unique rows and three observations per condition. A separate verification script recomputes all1326 accuracies and checks route uniqueness across all102 trajectories. The three protocol tests pass.
- Seed9 smoke artifacts are explicitly excluded from results.zip. Official default results remain intact.

Publication and final URL verification are separate steps following these local corrections.
