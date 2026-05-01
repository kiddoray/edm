# DATA8003 EDM AutoResearch Run Instructions

## Setup

From the EDM repo:

```bash
cd /grp01/ids_compcog/zhangrui/edm
conda activate edm
interactive edm_autoresearch
```

The runner uses the local `baseline-cifar10-32x32-uncond-vp.pkl` checkpoint if it is present in this directory. If it is not present, pass its path explicitly:

```bash
python autoresearch_sampler.py --network /path/to/baseline-cifar10-32x32-uncond-vp.pkl --phase baseline
```

## Required Runs

Run the two baseline evaluations:

```bash
python autoresearch_sampler.py --phase baseline
```

Run the sampler search using existing EDM CLI options:

```bash
python autoresearch_sampler.py --phase cli
```

Run the custom NFE allocation sampler variants:

```bash
python autoresearch_sampler.py --phase custom
```

Or run everything:

```bash
python autoresearch_sampler.py --phase all
```

## Outputs

- `results.tsv`: tab-separated experiment table with FID and NFE.
- `research_log.md`: human-readable hypothesis, result, and log links for each experiment.
- `assignment_runs/images/`: generated samples for each experiment.
- `assignment_runs/logs/`: generation and FID command logs.
- `report.md`: final short report after all experiments finish.

## NFE Accounting

For Euler-style steps, `NFE = steps`. For standard Heun, `NFE = 2 * steps - 1`. The custom partial-correction sampler uses `NFE = steps + heun_corrections`, which allows more time points while staying within `NFE <= 50` or `NFE <= 20`.

