# EDM Sampler AutoResearch Log

This log records hypotheses, commands, outcomes, and decisions for the DATA8003 assignment. The model weights, dataset, random seeds, and FID reference are fixed; only sampling choices are changed.

## Setup

- Target repo: `edm`
- Environment: `conda activate edm`
- GPU node: request with `interactive <job_name>` before running experiments
- Model: local `baseline-cifar10-32x32-uncond-vp.pkl` when available, otherwise the NVIDIA baseline URL
- Reference stats: `https://nvlabs-fi-cdn.nvidia.com/edm/fid-refs/cifar10-32x32.npz`
- Seeds: `0-4999`
- Samples per evaluation: `5000`
- Budgets: `NFE <= 50` and `NFE <= 20`


## 2026-04-30T20:26:27 - baseline_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: Baseline EDM Heun sampler at the largest step count under NFE 50.
- Result: status=generate_failed, FID=n/a
- Logs: `assignment_runs/logs/baseline_b50.generate.log`, `assignment_runs/logs/baseline_b50.fid.log`

## 2026-04-30T20:26:32 - baseline_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Baseline EDM Heun sampler at the largest step count under NFE 20.
- Result: status=generate_failed, FID=n/a
- Logs: `assignment_runs/logs/baseline_b20.generate.log`, `assignment_runs/logs/baseline_b20.fid.log`

## 2026-04-30T20:31:50 - baseline_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: Baseline EDM Heun sampler at the largest step count under NFE 50.
- Result: status=fid_failed, FID=n/a
- Logs: `assignment_runs/logs/baseline_b50.generate.log`, `assignment_runs/logs/baseline_b50.fid.log`

## 2026-04-30T20:33:13 - baseline_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Baseline EDM Heun sampler at the largest step count under NFE 20.
- Result: status=fid_failed, FID=n/a
- Logs: `assignment_runs/logs/baseline_b20.generate.log`, `assignment_runs/logs/baseline_b20.fid.log`

## 2026-05-01T08:52:23 - baseline_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: Baseline EDM Heun sampler at the largest step count under NFE 50.
- Result: status=ok, FID=7.6491
- Logs: `assignment_runs/logs/baseline_b50.generate.log`, `assignment_runs/logs/baseline_b50.fid.log`

## 2026-05-01T08:52:39 - baseline_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Baseline EDM Heun sampler at the largest step count under NFE 20.
- Result: status=ok, FID=8.82001
- Logs: `assignment_runs/logs/baseline_b20.generate.log`, `assignment_runs/logs/baseline_b20.fid.log`

## 2026-05-01T08:57:33 - rho5_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: Lower rho allocates relatively more steps to high noise.
- Result: status=ok, FID=7.65904
- Logs: `assignment_runs/logs/rho5_b50.generate.log`, `assignment_runs/logs/rho5_b50.fid.log`

## 2026-05-01T09:00:51 - rho9_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: Higher rho allocates relatively more steps to low noise.
- Result: status=ok, FID=7.62093
- Logs: `assignment_runs/logs/rho9_b50.generate.log`, `assignment_runs/logs/rho9_b50.fid.log`

## 2026-05-01T09:02:25 - rho5_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Low-budget rho sweep with more high-noise resolution.
- Result: status=ok, FID=10.3304
- Logs: `assignment_runs/logs/rho5_b20.generate.log`, `assignment_runs/logs/rho5_b20.fid.log`

## 2026-05-01T09:03:58 - rho9_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Low-budget rho sweep with more low-noise resolution.
- Result: status=ok, FID=8.6729
- Logs: `assignment_runs/logs/rho9_b20.generate.log`, `assignment_runs/logs/rho9_b20.fid.log`

## 2026-05-01T09:07:21 - euler_b50

- Budget: NFE <= 50; actual NFE: 50; steps: 50
- Hypothesis: Euler spends every model call on a new time point.
- Result: status=ok, FID=9.10636
- Logs: `assignment_runs/logs/euler_b50.generate.log`, `assignment_runs/logs/euler_b50.fid.log`

## 2026-05-01T09:08:57 - euler_b20

- Budget: NFE <= 20; actual NFE: 20; steps: 20
- Hypothesis: Low-budget Euler baseline with maximum time points.
- Result: status=ok, FID=13.7378
- Logs: `assignment_runs/logs/euler_b20.generate.log`, `assignment_runs/logs/euler_b20.fid.log`

## 2026-05-01T09:12:21 - vp_disc_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: EDM ablation sampler using VP discretization.
- Result: status=ok, FID=35.0611
- Logs: `assignment_runs/logs/vp_disc_b50.generate.log`, `assignment_runs/logs/vp_disc_b50.fid.log`

## 2026-05-01T09:13:56 - vp_disc_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Low-budget VP discretization check.
- Result: status=ok, FID=88.561
- Logs: `assignment_runs/logs/vp_disc_b20.generate.log`, `assignment_runs/logs/vp_disc_b20.fid.log`

## 2026-05-01T09:17:15 - churn_b50

- Budget: NFE <= 50; actual NFE: 49; steps: 25
- Hypothesis: Small stochasticity in the high-to-mid noise range.
- Result: status=ok, FID=7.52138
- Logs: `assignment_runs/logs/churn_b50.generate.log`, `assignment_runs/logs/churn_b50.fid.log`

## 2026-05-01T09:18:48 - churn_b20

- Budget: NFE <= 20; actual NFE: 19; steps: 10
- Hypothesis: Low-budget small stochasticity check.
- Result: status=ok, FID=11.0703
- Logs: `assignment_runs/logs/churn_b20.generate.log`, `assignment_runs/logs/churn_b20.fid.log`

## 2026-05-01T09:26:15 - hybrid_even_b50

- Budget: NFE <= 50; actual NFE: 50; steps: 35
- Hypothesis: Custom sampler: 35 time points with 15 evenly-spaced Heun corrections.
- Result: status=fid_failed, FID=n/a
- Logs: `assignment_runs/logs/hybrid_even_b50.generate.log`, `assignment_runs/logs/hybrid_even_b50.fid.log`

## 2026-05-01T09:29:37 - hybrid_early_b50

- Budget: NFE <= 50; actual NFE: 50; steps: 35
- Hypothesis: Custom sampler: spend 15 corrections at high noise.
- Result: status=ok, FID=9.96558
- Logs: `assignment_runs/logs/hybrid_early_b50.generate.log`, `assignment_runs/logs/hybrid_early_b50.fid.log`

## 2026-05-01T09:32:59 - hybrid_late_b50

- Budget: NFE <= 50; actual NFE: 50; steps: 35
- Hypothesis: Custom sampler: spend 15 corrections at low noise.
- Result: status=ok, FID=8.50428
- Logs: `assignment_runs/logs/hybrid_late_b50.generate.log`, `assignment_runs/logs/hybrid_late_b50.fid.log`

## 2026-05-01T09:34:33 - hybrid_even_b20

- Budget: NFE <= 20; actual NFE: 20; steps: 14
- Hypothesis: Custom sampler: 14 time points with 6 evenly-spaced corrections.
- Result: status=fid_failed, FID=n/a
- Logs: `assignment_runs/logs/hybrid_even_b20.generate.log`, `assignment_runs/logs/hybrid_even_b20.fid.log`

## 2026-05-01T09:36:09 - hybrid_early_b20

- Budget: NFE <= 20; actual NFE: 20; steps: 14
- Hypothesis: Custom sampler: spend 6 corrections at high noise.
- Result: status=ok, FID=16.5324
- Logs: `assignment_runs/logs/hybrid_early_b20.generate.log`, `assignment_runs/logs/hybrid_early_b20.fid.log`

## 2026-05-01T09:37:46 - hybrid_late_b20

- Budget: NFE <= 20; actual NFE: 20; steps: 14
- Hypothesis: Custom sampler: spend 6 corrections at low noise.
- Result: status=ok, FID=11.2812
- Logs: `assignment_runs/logs/hybrid_late_b20.generate.log`, `assignment_runs/logs/hybrid_late_b20.fid.log`

## 2026-05-01T10:09:47 - hybrid_even_b50

- Budget: NFE <= 50; actual NFE: 50; steps: 35
- Hypothesis: Custom sampler: 35 time points with 15 evenly-spaced Heun corrections.
- Result: status=fid_failed, FID=n/a
- Logs: `assignment_runs/logs/hybrid_even_b50.generate.log`, `assignment_runs/logs/hybrid_even_b50.fid.log`

## 2026-05-01T10:10:03 - hybrid_even_b20

- Budget: NFE <= 20; actual NFE: 20; steps: 14
- Hypothesis: Custom sampler: 14 time points with 6 evenly-spaced corrections.
- Result: status=ok, FID=11.2294
- Logs: `assignment_runs/logs/hybrid_even_b20.generate.log`, `assignment_runs/logs/hybrid_even_b20.fid.log`

## 2026-05-01T10:13:23 - hybrid_even_b50

- Budget: NFE <= 50; actual NFE: 50; steps: 35
- Hypothesis: Custom sampler: 35 time points with 15 evenly-spaced Heun corrections.
- Result: status=ok, FID=8.7003
- Logs: `assignment_runs/logs/hybrid_even_b50.generate.log`, `assignment_runs/logs/hybrid_even_b50.fid.log`

## Final Summary

- NFE <= 50 baseline: FID 7.6491 with deterministic EDM Heun, 25 steps, NFE 49.
- NFE <= 50 best: FID 7.52138 with small stochastic churn, NFE 49.
- NFE <= 20 baseline: FID 8.82001 with deterministic EDM Heun, 10 steps, NFE 19.
- NFE <= 20 best: FID 8.6729 with `rho=9`, NFE 19.
- Helpful: modest low-noise-biased schedule (`rho=9`) and stochasticity only in the moderate-budget case.
- Not helpful: Euler-only, VP discretization/schedule/scaling, and partial Heun correction allocation.
