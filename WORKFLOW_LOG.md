# ARIS construction record

- User selected wireless semantic communication and repository `HeJiahao233/AIRS-hjh`.
- Read local ARIS Codex `experiment-plan`, `paper-write`, writing-principles and reviewer-backends guidance, plus the host PDF skill.
- Downloaded the exact requested CVPR2026-v1(latex) author kit and official IDX benchmark data. Cached data hashes in `data/manifest.json`.
- Fixed PCA/linear Gaussian representation and compared five acquisition criteria. No test-driven hyperparameter search.
- Executed the complete CPU experiment with seeds 0, 1, 2. A seed-9 smoke run was used only for debugging and is excluded from paper metrics and the release.
- Initial accounting charged four address bits to all non-static rules. Inspection established that covariance-only and shared-seed random schedules are reproducible at both ends; corrected accounting to charge address bits only to value-dependent margin feedback. Re-ran the complete experiment after the correction. No accuracy values were invented.
- Main results contradicted universal superiority of the initial margin-feedback idea. Reframed the paper around measured task dependence and retained all unfavorable outcomes.
- Artifact checks: compare sequential/batch posterior covariance; verify logical budget; unique routes; identical full-budget per-image predictions without erasures; empirical BPSK BER agreement.
- Review route resolved with `tools/reviewer_route.py --project token_communication --host codex --tier regular`; native fresh-context reviewer. Requested family: Codex. Actual child model identity is unknown unless reported by the runtime. Independence is same-family; acceptance is provisional only. The actual substantive verdict is in `ARIS_REVIEW.md`.
- PDF uses original CVPR style with page numbers, anonymous author, bibliography and complete experimental appendix. No conference submission or acceptance is represented.

The completed environment record contains actual run start/end times. Figures and tables are generated from the completed metrics CSV. Publication status is verified separately from local artifact creation.

- Final local verification: PDF has10 pages (main text/references through7; appendix8--10), all pages rendered and inspected; no replacement glyphs, unresolved refs, font warnings or overfull boxes. Extracted release into a clean directory; all3 protocol checks and full analysis regeneration passed. Archive contains114 NPZ files (102 trajectories +6 model files +6 split files) and no seed9 smoke artifacts.
