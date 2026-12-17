# AIRS-hjh: Token Communication for Wireless Semantic Classification

**When Is Feedback Worth Its Bits? A Controlled Study of Token Selection for Wireless Semantic Communication**

English paper formatted with the official CVPR 2026 author kit. This is a controlled empirical study constructed with the ARIS workflow, with real executed experiments and explicit scope limits. It is not a claim of CVPR acceptance.

## Files

- `token_communication.pdf`: manuscript including all tested budget curves as supplementary tables.
- `paper.zip`: editable LaTeX, official style, bibliography, generated tables and vector figures.
- `results.zip`: full metrics, predictions, routes, model arrays, splits, and environment. Extract it into the repository root to create `results/`.
- `run_experiments.py`: tokenizer, receiver, five selection rules, and BPSK--AWGN simulator.
- `download_data.py`: download official MNIST and Fashion-MNIST IDX files; write source hashes.
- `analyze_results.py`: regenerate figures, mean/standard deviation summaries and LaTeX tables.
- `test_protocol.py`: Gaussian-update, communication-budget, BPSK error-rate and trajectory checks.
- `ARIS_REVIEW.md`, `WORKFLOW_LOG.md`: review and construction provenance.

## Reproduce

Python 3.12 is the recorded environment. CPU-only; one BLAS thread. No GPU or model API is needed.

```shell
python -m pip install -r requirements.txt
python -m zipfile -e results.zip .
python -m zipfile -e paper.zip .
python download_data.py
python run_experiments.py
python analyze_results.py
python test_protocol.py
cd paper
tectonic main.tex --keep-logs
```

For a quick demonstration, run `python run_experiments.py --train 1000 --test 100 --seeds 9 --datasets mnist` in a separate copy: it overwrites `results/metrics.csv` with the reduced run. The manuscript uses the default full run, not this demonstration. The analysis and artifact checks require all default settings.

## Protocol

Each 28x28 image has sixteen 7x7 patches. Each token is four separately fitted PCA coefficients. Four corner tokens are local; twelve remote tokens are available. Models use 12,000 stratified training examples, and each seed evaluates 1,000 official test examples. Three seeds: 0, 1, 2. All fitting uses training data only. Policies share test samples, source quantization and channel realizations.

Settings: 8-bit coefficients at Eb/N0 = 8, 4 and 0 dB; 4-bit coefficients at 8 dB; and 20% erasures at 8 dB / 8 bit. Main setting compares all five policies. Four stress settings compare fixed relevance, task trace and margin feedback. All budgets 0 through 12 are saved: 102 trajectories and 1,326 per-seed accuracy rows.

Each attempted token costs `4*b + 1` logical bits for reproducible schedules, or `4*b + 5` for margin feedback. The extra four bits identify the requested patch. The one-bit acknowledgment is charged for every attempt. Feedback/control is assumed reliable. Framing, channel coding, prior distribution, latency and energy are outside this logical accounting. Payloads use uncoded BPSK and hard AWGN decoding. Channel-noise covariance in the receiver is an approximation; the simulator itself generates actual bit-level signals and noise.

## Main measured result

At four 8-bit remote tokens / 8 dB:

| Dataset | Task trace | Margin feedback | Logical bits (trace / margin) |
|---|---:|---:|---:|
| MNIST | 84.13% | 80.93% | 132 / 148 |
| Fashion-MNIST | 75.47% | 77.70% | 132 / 148 |

These are three-seed means, not general superiority claims. The full manuscript and result tables retain all weaker outcomes. Test subsets overlap across seeds. No neural transceiver or hardware comparison is claimed.

## Attribution

Data: MNIST and [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist), credited in the paper. Formatting: [CVPR 2026 author kit](https://github.com/cvpr-org/author-kit/tree/CVPR2026-v1%28latex%29). Workflow: [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep). Third-party style/data retain their original terms. AI assistance contributed to implementation, analysis and manuscript drafting.
