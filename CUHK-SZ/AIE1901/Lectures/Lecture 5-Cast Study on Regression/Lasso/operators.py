"""Sampled orthonormal DCT operators matching the supplied MATLAB scripts."""

import numpy as np
from scipy.fft import dct, idct
from scipy.sparse.linalg import LinearOperator


def partial_dct(n, indices, transpose=False):
    """Return D[indices, :] or D.T[indices, :] without constructing D.

    D is MATLAB's dctmtx(n), the orthonormal type-II DCT matrix.
    indices are distinct, zero-based row indices.
    test1d_lasso.m uses transpose=False; test2d_lasso.m uses True.
    """
    indices = np.asarray(indices, dtype=np.int64)
    if indices.ndim != 1 or np.unique(indices).size != indices.size:
        raise ValueError("indices must be a vector of distinct row indices")
    if np.any(indices < 0) or np.any(indices >= n):
        raise ValueError("row indices must lie between 0 and n-1")

    forward = idct if transpose else dct
    adjoint = dct if transpose else idct

    def matvec(x):
        x = np.asarray(x, dtype=float).reshape(-1)
        return forward(x, type=2, norm="ortho")[indices]

    def rmatvec(y):
        full = np.zeros(n, dtype=float)
        full[indices] = np.asarray(y, dtype=float).reshape(-1)
        return adjoint(full, type=2, norm="ortho")

    return LinearOperator((indices.size, n), matvec=matvec,
                          rmatvec=rmatvec, dtype=np.float64)


def sparse_signal_problem(n=1000, nonorth=False, seed=0, sigma=0.05):
    """Build the 1D problem from test0_lasso.m and test1d_lasso.m.

    The Gaussian noise has ||noise|| / ||A x_true|| = sigma.
    NumPy's random stream is reproducible, but is not MATLAB's rng stream.
    """
    # MT19937 matches MATLAB's factory-default generator family, while NumPy's
    # permutation/normal routines still do not reproduce MATLAB's exact stream.
    rng = np.random.RandomState(seed)
    m = n // 2
    k = m // 5
    permutation = rng.permutation(n)
    x_true = np.zeros(n)
    x_true[permutation[:k]] = rng.standard_normal(k)
    if nonorth:
        A = rng.standard_normal((m, n))
        A /= np.linalg.norm(A, axis=0)
    else:
        A = partial_dct(n, permutation[:m], transpose=False)
    clean = A @ x_true
    noise = rng.standard_normal(m)
    b = clean + sigma * np.linalg.norm(clean) / np.linalg.norm(noise) * noise
    rho = 0.1 * np.linalg.norm(A.T @ b, ord=np.inf)
    return A, b, x_true, rho
