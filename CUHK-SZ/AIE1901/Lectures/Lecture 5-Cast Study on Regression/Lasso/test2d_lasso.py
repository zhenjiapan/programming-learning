"""Reconstruct the MATLAB phantom with primal ADMM, FISTA, and dual ADMM.

Run: python test2d_lasso.py
The supplied MATLAB yall1.p and yzFISTA.p are not portable Python sources;
the figure names the actual open Python implementations being run.
"""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from lasso_solvers import myADMMp, myADMMd, myFISTA
from operators import partial_dct
from phantom_image import matlab_phantom


def image_snr(reconstruction, truth):
    """Match MATLAB snr(x, x-xs), including x rather than xs in the numerator."""
    error_norm = np.linalg.norm(reconstruction - truth)
    if error_norm == 0:
        return float("inf")
    return 20.0 * np.log10(np.linalg.norm(reconstruction) / error_norm)


def save_gray(path, image):
    """Save a display PNG; raw floating-point data are saved separately."""
    pixels = np.rint(255 * np.clip(image, 0, 1)).astype(np.uint8)
    Image.fromarray(pixels).save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=2019)
    parser.add_argument("--rho", type=float, default=1e-3)
    parser.add_argument("--sigma", type=float, default=1e-3)
    parser.add_argument("--tol", type=float, default=1e-5)
    parser.add_argument("--maxiter", type=int, default=10000)
    parser.add_argument("--primal-beta", type=float, default=0.1,
                        help="primal ADMM penalty for this small-rho image problem")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parent / "results_2d")
    parser.add_argument("--show", action="store_true",
                        help="open the saved comparison image after the run")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    image = matlab_phantom(args.size)
    # MATLAB Img(:) and reshape(x,[size size]) use column-major ordering.
    x_true = image.reshape(-1, order="F")
    n = x_true.size
    m = int(np.floor(0.75 * n))
    # MATLAB's factory-default family is MT19937. Its randperm and randn
    # algorithms still differ from NumPy's: this is not bitwise MATLAB RNG.
    rng = np.random.RandomState(args.seed)
    indices = rng.permutation(n)[:m]
    # Preserve the source's special inclusion of MATLAB row 1 (Python row 0).
    if not np.any(indices == 0):
        indices[0] = 0
    # Source: A = dctmtx(n)'; A = A(p,:). This is NOT a separable 2D DCT.
    A = partial_dct(n, indices, transpose=True)
    b = A @ x_true + args.sigma * rng.standard_normal(m)

    save_gray(args.output / "phantom_image.png", image)
    np.save(args.output / "phantom_image.npy", image)
    np.savez_compressed(args.output / "measurement_data.npz",
                        image=image, x_true=x_true, b=b,
                        indices_0based=indices, seed=args.seed,
                        rho=args.rho, sigma=args.sigma, rng="NumPy RandomState MT19937",
                        operator="sampled_dct_transpose", vector_order="F")

    options = dict(rho=args.rho, tol=args.tol, nonorth=False,
                   maxiter=args.maxiter)
    solvers = [("Primal ADMM", myADMMp), ("FISTA", myFISTA),
               ("Dual ADMM", myADMMd)]
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 4.1))
    fig.patch.set_facecolor("#f1f1f1")
    records, solutions = [], {}
    print(f"Image: {args.size} x {args.size}; n={n}, m={m}; "
          f"rho={args.rho:g}, sigma={args.sigma:g}")
    print("All solvers use the same data, objective, and stopping criteria.")
    print(f"{'Method':<15} {'Iter':>6} {'Objective':>12} {'Rel. error':>12} "
          f"{'SNR (dB)':>10} {'Gap':>10} {'Time (s)':>10}")

    for ax, (label, solver) in zip(axes, solvers):
        solver_options = dict(options)
        if solver is myADMMp:
            solver_options["beta"] = args.primal_beta
        x, out = solver(A, b, solver_options)
        recovered = x.reshape(image.shape, order="F")
        name = solver.__name__
        solutions[name] = recovered
        snr = image_snr(x, x_true)
        rel_error = np.linalg.norm(x - x_true) / np.linalg.norm(x_true)
        row = dict(method=label, function=name, iterations=out["iter"],
                   objective=out["objective"], relative_error=rel_error,
                   snr_db=snr, relative_gap=out["relative_gap"],
                   kkt_residual=out["kkt_residual"],
                   seconds=out["elapsed"], converged=out["converged"])
        records.append(row)
        print(f"{label:<15} {row['iterations']:6d} {row['objective']:12.6f} "
              f"{rel_error:12.3e} {snr:10.2f} {row['relative_gap']:10.2e} "
              f"{row['seconds']:10.3f}" +
              ("" if row["converged"] else "  [iteration limit]"))
        save_gray(args.output / f"reconstruction_{name}.png", recovered)
        history = out["history"]
        with (args.output / f"history_{name}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(history[0]))
            writer.writeheader()
            writer.writerows(history)
        # Match imshow(reshape(x,xsize),[]) by scaling each display separately.
        ax.imshow(recovered, cmap="gray", interpolation="nearest",
                  vmin=float(recovered.min()), vmax=float(recovered.max()))
        ax.set_title(label, fontsize=17, fontweight="bold", pad=10)
        ax.set_xlabel(f"SNR = {snr:.2f} dB", fontsize=15, labelpad=15)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    fig.subplots_adjust(left=.025, right=.975, bottom=.18, top=.86, wspace=.17)
    fig.savefig(args.output / "reconstruction_comparison.png", dpi=180,
                facecolor=fig.get_facecolor())
    fig.savefig(args.output / "reconstruction_comparison.pdf",
                facecolor=fig.get_facecolor())
    plt.close(fig)
    np.savez_compressed(args.output / "reconstructions.npz", **solutions)
    with (args.output / "solver_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    print(f"Saved images, numerical data, and results to {args.output}")
    if args.show:
        Image.open(args.output / "reconstruction_comparison.png").show()


if __name__ == "__main__":
    main()
