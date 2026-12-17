"""Small LASSO comparison, corresponding to test0_lasso.m."""

import argparse
from lasso_solvers import myADMMp, myADMMd, myFISTA, myProxG
from operators import sparse_signal_problem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=1000)
    parser.add_argument("--nonorth", action="store_true",
                        help="use a column-normalized Gaussian matrix")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--tol", type=float, default=1e-5)
    parser.add_argument("--maxiter", type=int, default=3000)
    args = parser.parse_args()
    A, b, _, rho = sparse_signal_problem(args.n, args.nonorth, args.seed)
    options = dict(rho=rho, tol=args.tol, nonorth=args.nonorth,
                   maxiter=args.maxiter)
    print(f"n={A.shape[1]}, m={A.shape[0]}, rho={rho:.6g}, "
          f"row_orthonormal={not args.nonorth}")
    print(f"{'Solver':<12} {'Iter':>6} {'Objective':>13} {'Gap':>11} "
          f"{'KKT':>11} {'Seconds':>9}")
    for solver in (myADMMp, myADMMd, myProxG, myFISTA):
        _, out = solver(A, b, options)
        print(f"{solver.__name__:<12} {out['iter']:6d} "
              f"{out['objective']:13.6f} {out['relative_gap']:11.2e} "
              f"{out['kkt_residual']:11.2e} {out['elapsed']:9.3f}" +
              ("" if out["converged"] else "  [iteration limit]"))


if __name__ == "__main__":
    main()
