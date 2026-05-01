# AutoResearch Agent for Improving EDM Sampling on CIFAR-10

## 1. Setup and Baseline

The assignment fixes the dataset, pretrained checkpoint, model architecture, model weights, and random seeds. I used the course checkpoint `baseline-cifar10-32x32-uncond-vp.pkl`, seeds `0-4999`, and 5,000 generated samples per experiment. FID was computed against `https://nvlabs-fi-cdn.nvidia.com/edm/fid-refs/cifar10-32x32.npz`.

The baseline sampler is the deterministic EDM Heun sampler in `generate.py`. Under an NFE budget, standard Heun uses one model call for the Euler prediction and one extra model call for the second-order correction on all but the final step, so `NFE = 2 * steps - 1`. I therefore used 25 steps for the `NFE <= 50` case and 10 steps for the `NFE <= 20` case.

| Case | Baseline sampler | NFE | FID |
| --- | --- | ---: | ---: |
| Moderate budget | EDM Heun, 25 steps | 49 | 7.6491 |
| Low budget | EDM Heun, 10 steps | 19 | 8.82001 |

## 2. AutoResearch Agent

The AutoResearch loop is implemented in `autoresearch_sampler.py`. It reads a fixed list of sampler hypotheses, runs `generate.py`, runs `fid.py calc`, appends `results.tsv`, and adds a human-readable entry to `research_log.md`. The loop keeps the pretrained network fixed and only changes sampler-related arguments.

I also added an NFE-aware sampler extension in `generate.py`: `--heun_corrections` and `--heun_schedule`. This allows spending a fixed number of second-order correction calls at early, late, or evenly spaced positions while using more total time points. For this custom sampler, `NFE = steps + heun_corrections`.

The environment had a NumPy/PyTorch ABI mismatch: PyTorch could not call `Tensor.numpy()` with the installed NumPy 2.x. I patched only IO/evaluation boundaries so experiments could run reproducibly without changing the conda environment or model behavior.

## 3. Experiments Tried

The agent tried three groups of modifications:

| Group | Examples | Outcome |
| --- | --- | --- |
| Timestep shape | `rho=5`, `rho=9` | `rho=9` improved both budgets; `rho=5` hurt especially at low NFE. |
| Solver and discretization | Euler-only, VP discretization/schedule/scaling | Euler-only was worse despite more time points. VP discretization was much worse for this checkpoint. |
| Stochasticity | `S_churn=5`, `S_min=0.05`, `S_max=50`, `S_noise=1.003` | Best NFE 50 result, but worse at NFE 20. |
| Partial Heun corrections | early, late, evenly-spaced correction allocation | Worse than standard Heun in both budgets. |

The strongest successful methods were:

| Case | Best sampler | NFE | FID | Improvement |
| --- | --- | ---: | ---: | ---: |
| NFE <= 50 | EDM Heun with small stochastic churn | 49 | 7.52138 | 0.12772 FID |
| NFE <= 20 | EDM Heun with `rho=9` | 19 | 8.6729 | 0.14711 FID |

## 4. Interpretation

The best moderate-budget result came from adding a small amount of stochasticity in the high-to-mid noise region. With enough model evaluations, this appears to help the sampler explore slightly better trajectories before the low-noise denoising phase. However, the same stochasticity hurt the low-budget case, likely because there are too few later evaluations to correct injected noise.

Increasing `rho` from 7 to 9 helped in both budgets, and especially provided the best low-budget result. This suggests that, for this CIFAR-10 baseline checkpoint, allocating more resolution near lower noise levels is more valuable than spending more resolution at high noise. The `rho=5` results support the same interpretation because shifting resolution toward higher noise worsened FID.

Euler-only sampling performed worse even though it used more distinct time points. This indicates that the second-order correction is more valuable than simply visiting more noise levels under these budgets. The custom partial-correction sampler tested that tradeoff more directly: all partial correction placements were worse than the standard Heun baseline, so the extra time points did not compensate for fewer second-order corrections.

The VP discretization/schedule/scaling ablation was dramatically worse. This is consistent with the EDM paper's observation that sampler design choices interact strongly with the model and preconditioning. For this fixed baseline checkpoint, the EDM-style schedule is a much better fit than the VP ablation setting.

## 5. Reproducibility

Run from the EDM repo on a GPU node:

```bash
cd /grp01/ids_compcog/zhangrui/edm
conda activate edm
interactive edm_autoresearch
```

Then run:

```bash
python autoresearch_sampler.py --phase baseline
python autoresearch_sampler.py --phase cli
python autoresearch_sampler.py --phase custom
```

The complete experiment table is in `results.tsv`, and the chronological experiment log is in `research_log.md`. Generated images and raw command logs are under `assignment_runs/`.

