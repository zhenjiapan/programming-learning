# Python conversion of the MATLAB LASSO project

This package converts the readable MATLAB solvers and test workflows supplied in
`Code.zip`. The image experiment is based on `test2d_lasso.m` (Yin Zhang, S2020)
and solves

\[
\min_x\;\tfrac12\|Ax-b\|_2^2+\rho\|x\|_1.
\]

## Run the image experiment

Use Python 3.10 or newer. From this folder, run:

```bash
python -m pip install -r requirements.txt
python test2d_lasso.py
```

The program saves the source image, the recovered images, the comparison figure,
the measurements, solver histories, and a numerical results table in `results_2d/`.
That directory also contains the results from the verified run supplied with this
package. Rerunning writes new results into the same directory. Choose a separate
directory with `--output another_run` if you want to retain the supplied outputs.

```bash
python test2d_lasso.py --output another_run --show
```

The image demo has the source MATLAB settings:

| Setting | Value |
|---|---:|
| Image dimensions | 128 by 128 |
| Signal dimension n | 16,384 |
| Measurements m | 12,288 = floor(0.75 n) |
| Regularization rho | 0.001 |
| Additive measurement-noise standard deviation sigma | 0.001 |
| Python random seed | 2019 |
| Python random generator | NumPy RandomState (MT19937) |

The comparison uses **Primal ADMM, FISTA, and Dual ADMM**, each with the same
objective, data, and default tolerance `1e-5`. The solver names on the figure
describe the Python algorithms actually executed.
The image driver uses primal-ADMM penalty `beta=0.1` for this small-regularization
problem; change it with `--primal-beta`. This changes convergence speed, not
the LASSO objective. It permits at most 10,000 iterations and reports whether
the common accuracy criteria were met.

## The image data

The MATLAB file creates its input with:

```matlab
Img = phantom(128);
xs = Img(:);
```

There is no separate image file or `.mat` input array in the supplied archive.
MathWorks documents the default as the **modified Shepp–Logan phantom**. It is
a synthetic image formed by adding the intensities of ten ellipses. The attached
screenshot shows solver reconstructions of that input.

Included input files:

- `phantom_image.png`: native 128-by-128 grayscale display image.
- `phantom_image.npy`: the full 128-by-128 float64 numerical image, suitable for
  optimization; load with `np.load("phantom_image.npy")`.
- `phantom_image.py`: regenerates the image directly from its ellipse parameters.

The numerical recreation uses the historical MATLAB endpoint-inclusive grid on
`[-1,1]` in both coordinates, with positive y at the top of the displayed image.
It does not resize a different phantom image. The `.npy` data preserves tiny
floating-point residuals from adding overlapping ellipses; the PNG alone is
clipped to `[0,1]` and quantized to 8 bits for viewing. Use `.npy`, rather than
reading the PNG, to reproduce the numerical experiment.

The original MATLAB release was not available for execution, so bitwise equality
against that particular release has not been tested. The Python demos explicitly
use MT19937, MATLAB's factory-default random-generator family. NumPy's permutation
and Gaussian-generation routines still differ from MATLAB's, so the stream and
the numerical values in the screenshot are not reproduced exactly. The sampled
rows can substantially affect reconstruction quality; the package saves the
actual indices and measurements for a reproducible Python experiment.

```python
import numpy as np
from phantom_image import matlab_phantom

image = matlab_phantom(128)                 # or np.load("phantom_image.npy")
x_true = image.reshape(-1, order="F")       # MATLAB Img(:)
image_again = x_true.reshape((128, 128), order="F")
```

Regenerate only the input image and array:

```bash
python phantom_image.py --size 128 --output-dir images
```

## A conversion detail that affects the inverse problem

The image script uses

```matlab
A = dctmtx(n)';
A = A(p,:);
```

If `D = dctmtx(n)`, this is **sampled rows of D transpose**, applied to the
column-major flattened image. The implementation therefore uses an orthonormal
one-dimensional inverse DCT for `A @ x` and a DCT after zero-filling for `A.T @ y`.
It preserves this exact linear map without allocating a 16,384-by-16,384 matrix.
It is not a separable two-dimensional image DCT. The original forced inclusion
of MATLAB row 1 is preserved as Python row index 0.

The 1D script instead uses rows of `D`, and `operators.py` handles that distinct
convention through `partial_dct(..., transpose=False)`.

The SNR label matches the original call `snr(x,x-xs)`:

\[
\mathrm{SNR}=20\log_{10}\frac{\|x\|_2}{\|x-x_{\rm true}\|_2}.
\]

Thus the numerator uses the reconstruction, as in the supplied MATLAB script.
`relative_error` in the results table separately uses
`norm(x-x_true)/norm(x_true)`. The comparison plot scales each reconstructed
image to its own minimum/maximum, matching MATLAB `imshow(image,[])`; saved
individual PNGs use the common display range `[0,1]`. The unmodified recovered
pixel arrays are in `results_2d/reconstructions.npz`.

## Source-file mapping

| MATLAB source | Python equivalent |
|---|---|
| `myADMMp.m` | `myADMMp` in `lasso_solvers.py` |
| `myADMMd.m` | `myADMMd` in `lasso_solvers.py` |
| `myProxG.m` | `myProxG` in `lasso_solvers.py` |
| `myFISTA.m` | `myFISTA` in `lasso_solvers.py` |
| `test0_lasso.m` | `test0_lasso.py`: quick configurable comparison |
| `test1d_lasso.m` | `test1d_lasso.py`: dimension sweep and runtime plot |
| `test2d_lasso.m` | `test2d_lasso.py`: image reconstruction and comparison |
| `phantom(128)` | `matlab_phantom(128)` in `phantom_image.py` |
| `dctmtx(n)` / transpose with row sampling | `partial_dct` in `operators.py` |

`yall1.p`, `yzFISTA.p`, and `yzProxG.p` are MATLAB P-code files. Their readable
source is not present, so they are not translated, decompiled, or silently
aliased to other algorithms. In particular, the Python primal ADMM implementation
is not presented as YALL1, and the Python FISTA is based on the readable
`myFISTA.m` and the standard accelerated proximal update, not the protected
`yzFISTA.p` implementation.

## Numerical corrections made during conversion

The algorithm families and LASSO objective are retained. Several implementation
errors are corrected instead of reproduced:

1. **Primal ADMM scaling:** the MATLAB file divides `b` by its maximum absolute
   value while leaving `rho` unchanged, then rescales `x`. That changes the
   effective regularization. The Python solver works on the original objective.
2. **FISTA:** use the standard momentum initialization and return the proximal
   iterate. The MATLAB file initializes momentum at zero and returns an
   extrapolated point.
3. **General-matrix step sizes:** the fixed MATLAB proximal steps do not guarantee
   stability for arbitrary matrices. Python checks the quadratic majorization
   condition by backtracking.
4. **General dual ADMM:** solve the y-update system. The source's extrapolation
   is ineffective because the previous value is reset at each iteration, and
   its fixed step relies on an unverified spectral bound.
5. **Zero measurements:** avoid dividing by zero when scaling or choosing beta.
6. **Fair termination checks:** all solvers report a dual-feasible lower bound,
   relative primal-dual gap, and normalized proximal KKT residual. Both the
   latter two measures must satisfy the requested tolerance before convergence
   is reported. They are checked every 10 iterations by default.
7. **Test-script bookkeeping:** fix the incorrect options argument, wrong
   solution variable in the objective, nonexistent history field, and mismatched
   algorithm label in `test0_lasso.m`.

Initialization is deterministic. Standard ADMM relaxation parameters are used
by default; `alpha` and `gamma` can be set explicitly through the solver options.
These corrections, common tolerances, and different random streams can change
iteration counts, run times, and reported SNR compared with the screenshot.

## Use a solver directly

```python
from lasso_solvers import myFISTA
from operators import sparse_signal_problem

A, b, x_true, rho = sparse_signal_problem(n=1000, nonorth=False, seed=0)
x, out = myFISTA(A, b, {
    "rho": rho,
    "tol": 1e-5,
    "nonorth": False,       # asserts A @ A.T = I
    "maxiter": 3000,
})
print(out["objective"], out["relative_gap"], out["converged"])
```

The solvers accept NumPy arrays, SciPy sparse matrices, or real SciPy
`LinearOperator` objects. Set `nonorth=False` only when the matrix has orthonormal
rows; the solvers use the resulting exact linear-solve shortcut.

## Other experiments

```bash
python test0_lasso.py
python test0_lasso.py --n 600 --nonorth
python test1d_lasso.py
python test1d_lasso.py --sizes 400 800 1200 --nonorth --output results_gaussian
```

The 1D orthonormal experiment uses the original sizes 6000, 8000, and 10000.
The general Gaussian case stores the dense sensing matrix and factors a linear
system, so smaller dimensions are useful for a first run. Runtime measurements
depend on the machine and BLAS threading.

## Data in the supplied image experiment

`measurement_data.npz` contains `image`, the column-major `x_true`, noisy `b`,
`indices_0based`, `rho`, `sigma`, `seed`, and the operator/ordering labels.
`reconstructions.npz` contains one raw image per solver. These files preserve
the actual numerical inputs and outputs of the Python run, rather than display
pixel values. `solver_results.csv` and each `history_*.csv` record accuracy and
termination information.

## Verified results

The supplied 128-by-128 image run used the default settings above. All three
methods met both termination criteria at tolerance `1e-5`:

| Method | Iterations | Objective | SNR (dB) | Relative primal-dual gap |
|---|---:|---:|---:|---:|
| Primal ADMM | 190 | 1.9909483544 | 45.384004 | 4.93e-6 |
| FISTA | 390 | 1.9909483544 | 45.384003 | 7.85e-6 |
| Dual ADMM | 960 | 1.9909483544 | 45.384005 | 1.58e-6 |

The nearly identical final SNR values are expected: these algorithms minimize
the same objective on the same measurements to a common accuracy. Their
iteration counts differ. These are measured Python results, not the numbers
copied from the supplied screenshot.

The converted transform operators passed 10 comparisons with independently
constructed cosine-formula matrices, including adjoint checks. All four solvers
passed 24 comparisons with an independent scikit-learn coordinate-descent LASSO
implementation (using `alpha=rho/m` and no intercept). The largest relative
objective discrepancy was 9.44e-15. Additional checks covered zero measurements,
scaled and general sensing matrices, and long accelerated runs. The three
supplied driver programs were also executed successfully, including the
6,000/8,000/10,000-variable 1D sweep and a general Gaussian-matrix example.
scikit-learn was used only for verification and is not a runtime dependency.

## References and provenance

- User-supplied `Code.zip`, including the four readable solver files, three
  MATLAB test scripts, and `lasso-assign.pdf` (CUHK-SZ, S2020).
- MathWorks, phantom defaults and ellipse definition:
  https://www.mathworks.com/help/images/ref/phantom.html
- Historical MATLAB phantom grid/ellipse table in the Numerical Tours archive:
  https://github.com/gpeyre/numerical-tours/blob/master/matlab/toolbox_signal/phantom.m
- MathWorks, orthonormal DCT matrix and transpose convention:
  https://www.mathworks.com/help/images/ref/dctmtx.html
- SciPy, orthonormal DCT and inverse transforms:
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.fft.dct.html
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.fft.idct.html
- MathWorks, two-input SNR definition:
  https://www.mathworks.com/help/signal/ref/snr.html
- MathWorks, MATLAB P-code format:
  https://www.mathworks.com/help/matlab/ref/pcode.html
- MathWorks and NumPy, random-generator conventions:
  https://www.mathworks.com/help/matlab/ref/rng.html
  https://numpy.org/doc/stable/reference/random/legacy.html
