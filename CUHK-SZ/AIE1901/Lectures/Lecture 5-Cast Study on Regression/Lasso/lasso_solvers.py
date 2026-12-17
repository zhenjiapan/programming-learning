"""Four solvers for ``rho * ||x||_1 + 0.5 * ||A x - b||_2**2``.

This is a corrected Python translation of the four user-supplied MATLAB
functions.  The public function names and ``(x, myout)`` interface are retained.
Only NumPy and SciPy are required.  ``A`` may be a real dense matrix, a SciPy
sparse matrix, or a ``scipy.sparse.linalg.LinearOperator`` with an adjoint.

Common ``myinp`` options
----------------------
rho : float, required
    Positive coefficient of the l1 penalty in the objective above.
tol : float, default 1e-5
    Both the normalized proximal KKT residual and relative primal-dual gap
    must be at most this value before a solver reports convergence.
nonorth : bool, default True
    Set False only when ``A @ A.T == I``.  This is a promise by the caller;
    the solvers exploit it without constructing or checking a Gram matrix.
maxiter : int, default 2000
    Maximum number of outer iterations; zero evaluates only the initial point.
check_every : int, default 10
    Evaluate convergence every this many iterations, and at the final iteration.
x0 : array_like, optional
    Initial primal vector.  The default is deterministic: the zero vector.

Proximal methods accept ``L`` or ``tau`` (initial Lipschitz estimate or step
size, mutually exclusive), and ``backtracking_factor`` (default 2).  A power
iteration supplies an initial estimate if needed; every proximal step verifies
the exact quadratic majorization inequality and increases L if necessary.
FISTA also accepts ``restart=True`` for optional adaptive gradient restarts.

ADMM accepts ``beta`` (positive penalty) and ``gamma`` (multiplier step,
default 1).  Primal ADMM also accepts ``alpha`` (relaxation, default 1).
The default beta is 2.5 for primal ADMM and mean(abs(b)) for dual ADMM, with
a positive guard at zero.  Dense general matrices use a cached Cholesky
factorization.  General sparse matrices and LinearOperators use warm-started
conjugate gradients with ``linear_tol`` (default min(1e-9, .01*tol)) and
``linear_maxiter``.  The orthonormal-row case uses exact closed-form updates.

All functions return a flat NumPy vector and a dictionary with ``iter``,
``converged``, ``objective``, ``dual_objective``, ``duality_gap``,
``relative_gap``, ``kkt_residual``, ``elapsed`` (seconds, including setup),
and ``history`` (a list of dictionaries at convergence checkpoints).

For r=b-Ax, dual feasibility is ||A.T u||_inf <= rho.  We use
u=r*min(1, rho/||A.T r||_inf) and D=b.T u-||u||_2**2/2.  The reported gap is
(P-D)/max(1, abs(P), abs(D)), clipped at zero only for roundoff.  The normalized
KKT residual is ||x-soft(x+A.T r, rho)||_inf/max(1, ||x||_inf).
These criteria assess the returned primal point, not just a small iterate change.
"""

from __future__ import annotations

from collections.abc import Mapping
from time import perf_counter

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse import issparse
from scipy.sparse.linalg import LinearOperator, aslinearoperator, cg

__all__ = ["myProxG", "myFISTA", "myADMMp", "myADMMd"]


def _soft(x, threshold):
    """Elementwise soft thresholding (the proximal map of threshold*||x||_1)."""
    return np.sign(x) * np.maximum(np.abs(x) - threshold, 0.0)


def _positive(value, name):
    value = float(value)
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive number")
    return value


def _integer(value, name, minimum):
    number = int(value)
    if number != value or number < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return number


def _vector(value, length, name):
    value = np.asarray(value)
    if np.iscomplexobj(value):
        raise ValueError(f"{name} must be real")
    if value.ndim not in (1, 2) or (value.ndim == 2 and 1 not in value.shape):
        raise ValueError(f"{name} must be a vector or a single row/column")
    value = np.asarray(value, dtype=float).reshape(-1)
    if value.size != length or not np.all(np.isfinite(value)):
        raise ValueError(f"{name} must have {length} finite entries")
    return value.copy()


class _Problem:
    """Input validation, matrix-free products, and shared optimality diagnostics."""

    def __init__(self, A, b, myinp):
        self.started = perf_counter()
        if not isinstance(myinp, Mapping):
            raise TypeError("myinp must be a dictionary or another mapping")
        self.options = dict(myinp)
        if "rho" not in self.options:
            raise ValueError("myinp must contain the positive LASSO parameter rho")
        self.rho = _positive(self.options["rho"], "rho")
        self.tol = _positive(self.options.get("tol", 1e-5), "tol")
        self.maxiter = _integer(self.options.get("maxiter", 2000), "maxiter", 0)
        self.check_every = _integer(self.options.get("check_every", 10), "check_every", 1)
        nonorth = self.options.get("nonorth", True)
        if nonorth not in (True, False, 0, 1):
            raise ValueError("nonorth must be True/1 or False/0")
        self.nonorth = bool(nonorth)

        self.dense = None
        if not isinstance(A, LinearOperator) and not issparse(A):
            A = np.asarray(A)
            if np.iscomplexobj(A):
                raise ValueError("A must be real")
            A = np.asarray(A, dtype=float)
            if A.ndim != 2 or not np.all(np.isfinite(A)):
                raise ValueError("A must be a finite two-dimensional matrix")
            self.dense = A
        elif A.dtype is not None and np.issubdtype(A.dtype, np.complexfloating):
            raise ValueError("A must be real")
        if issparse(A) and not np.all(np.isfinite(A.data)):
            raise ValueError("A must have finite entries")
        self.A = aslinearoperator(A)
        self.m, self.n = self.A.shape
        if min(self.m, self.n) <= 0:
            raise ValueError("A must have at least one row and one column")
        self.b = _vector(b, self.m, "b")
        self.x0 = _vector(self.options["x0"], self.n, "x0") if "x0" in self.options else np.zeros(self.n)
        self.history = []

    def forward(self, x):
        return np.asarray(self.A.matvec(x), dtype=float).reshape(-1)

    def adjoint(self, y):
        return np.asarray(self.A.rmatvec(y), dtype=float).reshape(-1)

    def evaluate(self, x, iteration, residual=None):
        # Internal residuals have the least-squares sign Ax-b.
        residual = self.forward(x) - self.b if residual is None else residual
        gradient = self.adjoint(residual)
        grad_inf = float(np.linalg.norm(gradient, ord=np.inf))
        scale = min(1.0, self.rho / grad_inf) if grad_inf else 1.0
        dual = -scale * residual
        primal = self.rho * float(np.linalg.norm(x, ord=1)) + 0.5 * float(residual @ residual)
        dual_value = float(self.b @ dual - 0.5 * (dual @ dual))
        gap = max(0.0, primal - dual_value)
        kkt = float(np.linalg.norm(x - _soft(x - gradient, self.rho), ord=np.inf))
        kkt /= max(1.0, float(np.linalg.norm(x, ord=np.inf)))
        metrics = {
            "iter": int(iteration),
            "objective": primal,
            "dual_objective": dual_value,
            "duality_gap": gap,
            "relative_gap": gap / max(1.0, abs(primal), abs(dual_value)),
            "kkt_residual": kkt,
            "elapsed": perf_counter() - self.started,
        }
        if not all(np.isfinite(metrics[key]) for key in metrics):
            raise FloatingPointError("Non-finite solver iterate or diagnostic; check A, b, and algorithm parameters")
        self.history.append(metrics)
        return metrics

    def satisfied(self, metrics):
        return metrics["kkt_residual"] <= self.tol and metrics["relative_gap"] <= self.tol

    def finish(self, x, metrics, algorithm, **extra):
        result = dict(metrics)
        result.update(
            converged=bool(self.satisfied(metrics)),
            elapsed=perf_counter() - self.started,
            algorithm=algorithm,
            history=self.history,
            **extra,
        )
        return x.copy(), result


def _initial_lipschitz(problem):
    options = problem.options
    if "L" in options and "tau" in options:
        raise ValueError("Supply L or tau, not both")
    if "L" in options:
        return _positive(options["L"], "L")
    if "tau" in options:
        return 1.0 / _positive(options["tau"], "tau")
    if not problem.nonorth:
        return 1.0
    # This estimate need not be an upper bound: backtracking verifies each step.
    v = np.random.default_rng(0).standard_normal(problem.n)
    v /= np.linalg.norm(v)
    estimate = 0.0
    for _ in range(20):
        w = problem.adjoint(problem.forward(v))
        norm_w = float(np.linalg.norm(w))
        if norm_w == 0.0:
            return 1.0
        estimate = float(v @ w)
        v = w / norm_w
    return max(estimate, np.finfo(float).tiny)


def _proximal_step(problem, point, residual, gradient, lipschitz, factor):
    """Check ||A d||^2 <= L ||d||^2, the exact least-squares majorizer."""
    for reductions in range(100):
        candidate = _soft(point - gradient / lipschitz, problem.rho / lipschitz)
        direction = candidate - point
        image_direction = problem.forward(direction)
        lhs = float(image_direction @ image_direction)
        rhs = lipschitz * float(direction @ direction)
        if np.isfinite(lhs) and np.isfinite(rhs) and lhs <= rhs * (1.0 + 1e-12) + 1e-30:
            return candidate, residual + image_direction, lipschitz, reductions
        lipschitz *= factor
        if not np.isfinite(lipschitz):
            break
    raise RuntimeError("Proximal backtracking failed; check the operator and the supplied L/tau")


def _proximal_solver(A, b, myinp, accelerated):
    problem = _Problem(A, b, myinp)
    x = problem.x0.copy()
    residual_x = problem.forward(x) - problem.b
    metrics = problem.evaluate(x, 0, residual_x)
    algorithm = "FISTA" if accelerated else "proximal gradient"
    if problem.satisfied(metrics) or problem.maxiter == 0:
        return problem.finish(x, metrics, algorithm)
    lipschitz = _initial_lipschitz(problem)
    factor = _positive(problem.options.get("backtracking_factor", 2.0), "backtracking_factor")
    if factor <= 1:
        raise ValueError("backtracking_factor must exceed 1")
    point, residual_point, momentum = x.copy(), residual_x.copy(), 1.0
    backtracking_steps, restarts = 0, 0
    restart = bool(problem.options.get("restart", False))
    for iteration in range(1, problem.maxiter + 1):
        gradient = problem.adjoint(residual_point)
        candidate, residual_new, lipschitz, reductions = _proximal_step(
            problem, point, residual_point, gradient, lipschitz, factor
        )
        backtracking_steps += reductions
        if iteration % problem.check_every == 0 or iteration == problem.maxiter:
            # Recompute at checkpoints to prevent accumulated residual roundoff
            # from influencing the certificate for the returned primal vector.
            residual_new = problem.forward(candidate) - problem.b
            metrics = problem.evaluate(candidate, iteration, residual_new)
            if problem.satisfied(metrics):
                x = candidate
                break
            if accelerated:
                # Momentum uses two residuals.  Refresh both together: resetting
                # only the new one can amplify the old one's roundoff error.
                residual_x = problem.forward(x) - problem.b
        if accelerated:
            momentum_new = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * momentum**2))
            weight = (momentum - 1.0) / momentum_new
            if restart and float((point - candidate) @ (candidate - x)) > 0.0:
                momentum_new, weight = 1.0, 0.0
                restarts += 1
            point = candidate + weight * (candidate - x)
            residual_point = residual_new + weight * (residual_new - residual_x)
            momentum = momentum_new
        else:
            point, residual_point = candidate, residual_new
        x, residual_x = candidate, residual_new
    return problem.finish(
        x, metrics, algorithm, L=lipschitz, step_size=1.0 / lipschitz,
        backtracking_steps=backtracking_steps, restarts=restarts,
    )


def myProxG(A, b, myinp):
    """Proximal gradient (ISTA) with verified, matrix-free backtracking steps."""
    return _proximal_solver(A, b, myinp, accelerated=False)


def myFISTA(A, b, myinp):
    """FISTA with t_0=1; return the proximal point, not the extrapolated point."""
    return _proximal_solver(A, b, myinp, accelerated=True)


def _shifted_normal_solver(problem, shift, rows):
    """Build a reusable solver for (A A.T + shift I) or (A.T A + shift I)."""
    dimension = problem.m if rows else problem.n
    if problem.dense is not None:
        A = problem.dense
        gram = A @ A.T if rows else A.T @ A
        gram.flat[:: dimension + 1] += shift
        factor = cho_factor(gram, lower=True, check_finite=False)

        def solve(rhs):
            return cho_solve(factor, rhs, check_finite=False)

        return solve, "Cholesky"

    def product(v):
        if rows:
            return problem.forward(problem.adjoint(v)) + shift * v
        return problem.adjoint(problem.forward(v)) + shift * v

    normal = LinearOperator((dimension, dimension), matvec=product, rmatvec=product, dtype=float)
    linear_tol = _positive(problem.options.get("linear_tol", min(1e-9, 0.01 * problem.tol)), "linear_tol")
    linear_maxiter = _integer(
        problem.options.get("linear_maxiter", max(200, min(5 * dimension, 5000))),
        "linear_maxiter", 1,
    )
    previous = np.zeros(dimension)

    def solve(rhs):
        nonlocal previous
        answer, status = cg(normal, rhs, x0=previous, rtol=linear_tol, atol=0.0, maxiter=linear_maxiter)
        if status != 0 or not np.all(np.isfinite(answer)):
            raise RuntimeError(
                f"ADMM's conjugate-gradient solve did not converge (info={status}); "
                "increase linear_maxiter or use an explicit dense matrix for Cholesky"
            )
        previous = answer
        return answer

    return solve, "conjugate gradient"


def _admm_parameters(problem, default_beta):
    beta = _positive(problem.options.get("beta", default_beta), "beta")
    gamma = _positive(problem.options.get("gamma", 1.0), "gamma")
    if gamma >= (1.0 + np.sqrt(5.0)) / 2.0:
        raise ValueError("gamma must be smaller than (1+sqrt(5))/2; gamma=1 is the standard ADMM update")
    return beta, gamma


def myADMMp(A, b, myinp):
    """Primal splitting x=z; return its sparse proximal block z as the solution.

    x solves (A.T A + beta I)x=A.T b+beta(z-u),
    z=soft(alpha*x+(1-alpha)*z_old+u, rho/beta), and
    u += gamma*(alpha*x+(1-alpha)*z_old-z).
    No scaling of b or of the objective is performed.
    """
    problem = _Problem(A, b, myinp)
    z, u = problem.x0.copy(), np.zeros(problem.n)
    metrics = problem.evaluate(z, 0)
    if problem.satisfied(metrics) or problem.maxiter == 0:
        return problem.finish(z, metrics, "primal ADMM")
    beta, gamma = _admm_parameters(problem, 2.5)
    alpha = _positive(problem.options.get("alpha", 1.0), "alpha")
    if alpha >= 2.0:
        raise ValueError("alpha must be smaller than 2; alpha=1 is standard ADMM")
    Atb = problem.adjoint(problem.b)
    if not problem.nonorth:
        linear_solver = "orthonormal-row closed form"

        def x_update(rhs):
            return rhs / beta - problem.adjoint(problem.forward(rhs)) / (beta * (beta + 1.0))

    elif problem.m <= problem.n:
        solve, linear_solver = _shifted_normal_solver(problem, beta, rows=True)

        def x_update(rhs):
            return (rhs - problem.adjoint(solve(problem.forward(rhs)))) / beta

    else:
        x_update, linear_solver = _shifted_normal_solver(problem, beta, rows=False)

    for iteration in range(1, problem.maxiter + 1):
        x = x_update(Atb + beta * (z - u))
        relaxed = alpha * x + (1.0 - alpha) * z
        z = _soft(relaxed + u, problem.rho / beta)
        u = u + gamma * (relaxed - z)
        if iteration % problem.check_every == 0 or iteration == problem.maxiter:
            metrics = problem.evaluate(z, iteration)
            if problem.satisfied(metrics):
                break
    return problem.finish(z, metrics, "primal ADMM", beta=beta, gamma=gamma, alpha=alpha, linear_solver=linear_solver)


def myADMMd(A, b, myinp):
    """ADMM on the scaled dual, with exact (or tightly solved) y updates.

    The scaled dual is min rho/2*||y||^2-b.T y+I_{||z||_inf<=1}(z)
    subject to A.T y=z.  Its unscaled multiplier x is the original primal
    variable.  In particular, the returned x is NOT multiplied by rho.
    """
    problem = _Problem(A, b, myinp)
    x, z = problem.x0.copy(), np.zeros(problem.n)
    metrics = problem.evaluate(x, 0)
    if problem.satisfied(metrics) or problem.maxiter == 0:
        return problem.finish(x, metrics, "dual ADMM")
    mean_b = float(np.mean(np.abs(problem.b)))
    beta, gamma = _admm_parameters(problem, mean_b if mean_b > 0 else 1.0)
    shift = problem.rho / beta
    if not problem.nonorth:
        linear_solver = "orthonormal-row closed form"

        def solve(rhs):
            return rhs / (1.0 + shift)

    else:
        solve, linear_solver = _shifted_normal_solver(problem, shift, rows=True)
    for iteration in range(1, problem.maxiter + 1):
        scaled_x = x / beta
        y = solve(problem.forward(z - scaled_x) + problem.b / beta)
        Aty = problem.adjoint(y)
        z = np.clip(Aty + scaled_x, -1.0, 1.0)
        x = x + (gamma * beta) * (Aty - z)
        if iteration % problem.check_every == 0 or iteration == problem.maxiter:
            metrics = problem.evaluate(x, iteration)
            if problem.satisfied(metrics):
                break
    return problem.finish(x, metrics, "dual ADMM", beta=beta, gamma=gamma, linear_solver=linear_solver)
