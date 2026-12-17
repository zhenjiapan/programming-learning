"""Compare all four Python LASSO solvers over signal sizes."""

import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from lasso_solvers import myADMMp, myADMMd, myFISTA, myProxG
from operators import sparse_signal_problem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[6000, 8000, 10000])
    parser.add_argument("--nonorth", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--tol", type=float, default=1e-5)
    parser.add_argument("--maxiter", type=int, default=3000)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parent / "results_1d")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    records = []
    solvers = (myADMMp, myADMMd, myProxG, myFISTA)
    for i, n in enumerate(args.sizes):
        A, b, _, rho = sparse_signal_problem(n, args.nonorth, args.seed + i)
        opts = dict(rho=rho, tol=args.tol, nonorth=args.nonorth,
                    maxiter=args.maxiter)
        for solver in solvers:
            _, out = solver(A, b, opts)
            row = dict(n=n, m=A.shape[0], solver=solver.__name__, rho=rho,
                       iterations=out["iter"], objective=out["objective"],
                       relative_gap=out["relative_gap"],
                       kkt_residual=out["kkt_residual"],
                       seconds=out["elapsed"], converged=out["converged"])
            records.append(row)
            print(f"n={n:5d} {solver.__name__:10s} "
                  f"f={out['objective']:.6f} iter={out['iter']:5d} "
                  f"time={out['elapsed']:.3f}s gap={out['relative_gap']:.2e}" +
                  ("" if out["converged"] else " [iteration limit]"))
    with (args.output / "solver_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    fig, ax = plt.subplots(figsize=(7.5, 4.7))
    for solver in solvers:
        rows = [r for r in records if r["solver"] == solver.__name__]
        ax.plot([r["n"] for r in rows], [r["seconds"] for r in rows],
                "o-", label=solver.__name__)
    ax.set(xlabel="Signal dimension n", ylabel="Time (seconds)",
           title="Column-normalized Gaussian A" if args.nonorth else "Sampled DCT: AAᵀ = I")
    ax.grid(alpha=.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.output / "runtime_comparison.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
