"""Small AutoResearch loop for the DATA8003 EDM sampler assignment.

The model and data stay fixed. This script proposes sampler-only changes,
runs image generation plus FID, and appends a reproducible experiment log.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


DEFAULT_NETWORK_URL = "https://nvlabs-fi-cdn.nvidia.com/edm/pretrained/baseline/baseline-cifar10-32x32-uncond-vp.pkl"
DEFAULT_REF = "https://nvlabs-fi-cdn.nvidia.com/edm/fid-refs/cifar10-32x32.npz"
LOCAL_NETWORK = Path("baseline-cifar10-32x32-uncond-vp.pkl")
RESULTS_HEADER = ["time", "budget", "name", "nfe", "steps", "seeds", "samples", "fid", "status", "description", "command"]


@dataclass(frozen=True)
class Experiment:
    name: str
    budget: int
    steps: int
    nfe: int
    description: str
    kwargs: dict[str, object] = field(default_factory=dict)


def experiments() -> list[Experiment]:
    base = [
        Experiment("baseline_b50", 50, 25, 49, "Baseline EDM Heun sampler at the largest step count under NFE 50."),
        Experiment("baseline_b20", 20, 10, 19, "Baseline EDM Heun sampler at the largest step count under NFE 20."),
    ]
    cli_space = [
        Experiment("rho5_b50", 50, 25, 49, "Lower rho allocates relatively more steps to high noise.", {"rho": 5}),
        Experiment("rho9_b50", 50, 25, 49, "Higher rho allocates relatively more steps to low noise.", {"rho": 9}),
        Experiment("rho5_b20", 20, 10, 19, "Low-budget rho sweep with more high-noise resolution.", {"rho": 5}),
        Experiment("rho9_b20", 20, 10, 19, "Low-budget rho sweep with more low-noise resolution.", {"rho": 9}),
        Experiment("euler_b50", 50, 50, 50, "Euler spends every model call on a new time point.", {"heun_corrections": 0}),
        Experiment("euler_b20", 20, 20, 20, "Low-budget Euler baseline with maximum time points.", {"heun_corrections": 0}),
        Experiment("vp_disc_b50", 50, 25, 49, "EDM ablation sampler using VP discretization.", {"solver": "heun", "disc": "vp", "schedule": "vp", "scaling": "vp"}),
        Experiment("vp_disc_b20", 20, 10, 19, "Low-budget VP discretization check.", {"solver": "heun", "disc": "vp", "schedule": "vp", "scaling": "vp"}),
        Experiment("churn_b50", 50, 25, 49, "Small stochasticity in the high-to-mid noise range.", {"S_churn": 5, "S_min": 0.05, "S_max": 50, "S_noise": 1.003}),
        Experiment("churn_b20", 20, 10, 19, "Low-budget small stochasticity check.", {"S_churn": 5, "S_min": 0.05, "S_max": 50, "S_noise": 1.003}),
    ]
    hybrid = [
        Experiment("hybrid_even_b50", 50, 35, 50, "Custom sampler: 35 time points with 15 evenly-spaced Heun corrections.", {"heun_corrections": 15, "heun_schedule": "even"}),
        Experiment("hybrid_early_b50", 50, 35, 50, "Custom sampler: spend 15 corrections at high noise.", {"heun_corrections": 15, "heun_schedule": "early"}),
        Experiment("hybrid_late_b50", 50, 35, 50, "Custom sampler: spend 15 corrections at low noise.", {"heun_corrections": 15, "heun_schedule": "late"}),
        Experiment("hybrid_even_b20", 20, 14, 20, "Custom sampler: 14 time points with 6 evenly-spaced corrections.", {"heun_corrections": 6, "heun_schedule": "even"}),
        Experiment("hybrid_early_b20", 20, 14, 20, "Custom sampler: spend 6 corrections at high noise.", {"heun_corrections": 6, "heun_schedule": "early"}),
        Experiment("hybrid_late_b20", 20, 14, 20, "Custom sampler: spend 6 corrections at low noise.", {"heun_corrections": 6, "heun_schedule": "late"}),
    ]
    return base + cli_space + hybrid


def select_experiments(names: list[str], phase: str) -> list[Experiment]:
    all_experiments = experiments()
    if names:
        by_name = {exp.name: exp for exp in all_experiments}
        return [by_name[name] for name in names]
    if phase == "baseline":
        return [exp for exp in all_experiments if exp.name.startswith("baseline_")]
    if phase == "cli":
        return [exp for exp in all_experiments if not exp.name.startswith("baseline_") and not exp.name.startswith("hybrid_")]
    if phase == "custom":
        return [exp for exp in all_experiments if exp.name.startswith("hybrid_")]
    return all_experiments


def network_path() -> str:
    if LOCAL_NETWORK.exists():
        return str(LOCAL_NETWORK)
    return DEFAULT_NETWORK_URL


def as_cli_options(kwargs: dict[str, object]) -> list[str]:
    args = []
    for key, value in kwargs.items():
        args.extend([f"--{key}", str(value)])
    return args


def run_command(command: list[str], log_path: Path) -> subprocess.CompletedProcess[str]:
    with log_path.open("w") as log_file:
        return subprocess.run(command, text=True, stdout=log_file, stderr=subprocess.STDOUT)


def parse_fid(log_path: Path) -> str:
    for line in reversed(log_path.read_text().splitlines()):
        stripped = line.strip()
        if not stripped:
            continue
        float(stripped)
        return stripped
    return ""


def append_result(path: Path, row: dict[str, object]) -> None:
    exists = path.exists()
    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=RESULTS_HEADER, delimiter="\t")
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def append_research_log(path: Path, exp: Experiment, fid: str, status: str, gen_log: Path, fid_log: Path) -> None:
    with path.open("a") as f:
        f.write(f"\n## {dt.datetime.now().isoformat(timespec='seconds')} - {exp.name}\n\n")
        f.write(f"- Budget: NFE <= {exp.budget}; actual NFE: {exp.nfe}; steps: {exp.steps}\n")
        f.write(f"- Hypothesis: {exp.description}\n")
        f.write(f"- Result: status={status}, FID={fid or 'n/a'}\n")
        f.write(f"- Logs: `{gen_log}`, `{fid_log}`\n")


def run_experiment(exp: Experiment, args: argparse.Namespace) -> None:
    outdir = Path(args.outdir) / exp.name
    logdir = Path(args.logdir)
    logdir.mkdir(parents=True, exist_ok=True)
    if outdir.exists() and args.regenerate:
        shutil.rmtree(outdir)

    seeds = f"{args.seed_start}-{args.seed_start + args.samples - 1}"
    gen_log = logdir / f"{exp.name}.generate.log"
    fid_log = logdir / f"{exp.name}.fid.log"
    generate_cmd = [
        "python", "generate.py",
        "--network", args.network,
        "--outdir", str(outdir),
        "--seeds", seeds,
        "--subdirs",
        "--batch", str(args.batch),
        "--steps", str(exp.steps),
        *as_cli_options(exp.kwargs),
    ]
    fid_cmd = [
        "python", "fid.py", "calc",
        "--images", str(outdir),
        "--ref", args.ref,
        "--num", str(args.samples),
        "--batch", str(args.batch),
    ]

    status = "ok"
    fid = ""
    if not outdir.exists() or args.regenerate:
        gen_result = run_command(generate_cmd, gen_log)
        if gen_result.returncode != 0:
            status = "generate_failed"
    if status == "ok":
        fid_result = run_command(fid_cmd, fid_log)
        if fid_result.returncode == 0:
            fid = parse_fid(fid_log)
        else:
            status = "fid_failed"

    row = {
        "time": dt.datetime.now().isoformat(timespec="seconds"),
        "budget": exp.budget,
        "name": exp.name,
        "nfe": exp.nfe,
        "steps": exp.steps,
        "seeds": seeds,
        "samples": args.samples,
        "fid": fid,
        "status": status,
        "description": exp.description,
        "command": " ".join(generate_cmd),
    }
    append_result(Path(args.results), row)
    append_research_log(Path(args.research_log), exp, fid, status, gen_log, fid_log)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["baseline", "cli", "custom", "all"], default="all")
    parser.add_argument("--experiment", action="append", default=[])
    parser.add_argument("--network", default=network_path())
    parser.add_argument("--ref", default=DEFAULT_REF)
    parser.add_argument("--samples", type=int, default=5000)
    parser.add_argument("--seed-start", type=int, default=0)
    parser.add_argument("--batch", type=int, default=64)
    parser.add_argument("--outdir", default="assignment_runs/images")
    parser.add_argument("--logdir", default="assignment_runs/logs")
    parser.add_argument("--results", default="results.tsv")
    parser.add_argument("--research-log", default="research_log.md")
    parser.add_argument("--regenerate", action="store_true")
    args = parser.parse_args()

    for exp in select_experiments(args.experiment, args.phase):
        run_experiment(exp, args)


if __name__ == "__main__":
    main()
