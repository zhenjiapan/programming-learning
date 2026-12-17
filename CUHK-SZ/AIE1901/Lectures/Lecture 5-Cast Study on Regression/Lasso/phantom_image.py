"""Generate the modified Shepp--Logan input used by ``test2d_lasso.m``.

This is a numerical recreation of ``phantom(128)``, not a crop of the supplied
screenshot: that screenshot shows the three solvers' reconstructed images.
The image is sampled directly from ten ellipses, without resizing or filtering.

MathWorks documents the default model, additive ellipse convention, [-1, 1]
domain, and double-precision output here:
https://www.mathworks.com/help/images/ref/phantom.html

The standard coefficients are the modified Shepp--Logan model described in
P. A. Toft, The Radon Transform: Theory and Implementation (1996), Appendix B.
https://orbit.dtu.dk/en/publications/the-radon-transform-theory-and-implementation/

The endpoint-inclusive grid and row orientation follow the historical MATLAB
phantom implementation (MathWorks revision 1.13.4.2, 2003), visible in the
Numerical Tours source archive:
https://github.com/gpeyre/numerical-tours/blob/master/matlab/toolbox_signal/phantom.m

No MATLAB runtime or original .mat data was supplied, so bit-for-bit equality
against the particular MATLAB release that produced the screenshot has not
been independently tested.  The numerical array retains floating-point
round-off from the successive additive ellipse intensities; only the PNG is
clipped and quantized for display.
"""

from __future__ import annotations

from numbers import Integral
from pathlib import Path

import numpy as np


def modified_shepp_logan_ellipses() -> np.ndarray:
    """Return the ten rows [amplitude, a, b, x_center, y_center, angle_degrees].

    ``a`` and ``b`` are semiaxes. Angles are counterclockwise in Cartesian
    coordinates, where positive y points toward the top of the displayed image.
    A fresh float64 array is returned so callers cannot mutate global defaults.
    """
    return np.array(
        [
            [1.0, 0.6900, 0.9200, 0.000, 0.0000, 0.0],
            [-0.8, 0.6624, 0.8740, 0.000, -0.0184, 0.0],
            [-0.2, 0.1100, 0.3100, 0.220, 0.0000, -18.0],
            [-0.2, 0.1600, 0.4100, -0.220, 0.0000, 18.0],
            [0.1, 0.2100, 0.2500, 0.000, 0.3500, 0.0],
            [0.1, 0.0460, 0.0460, 0.000, 0.1000, 0.0],
            [0.1, 0.0460, 0.0460, 0.000, -0.1000, 0.0],
            [0.1, 0.0460, 0.0230, -0.080, -0.6050, 0.0],
            [0.1, 0.0230, 0.0230, 0.000, -0.6060, 0.0],
            [0.1, 0.0230, 0.0460, 0.060, -0.6050, 0.0],
        ],
        dtype=np.float64,
    )


def matlab_phantom(n: int = 128) -> np.ndarray:
    """Return an n-by-n float64 modified Shepp--Logan phantom.

    For zero-based row ``r`` and column ``c``, the coordinates are
    ``x = (c - (n - 1)/2) / ((n - 1)/2)`` and
    ``y = ((n - 1)/2 - r) / ((n - 1)/2)``. Thus the first/last
    columns sample x=-1/+1 and the first/last rows sample y=+1/-1.
    The ellipse boundary is included. Ellipses are added in table order.

    ``n`` must be an integer of at least 2. This implementation deliberately
    excludes n=1 because the historical MATLAB sampling formula is singular.
    """
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, Integral) or n < 2:
        raise ValueError("n must be an integer of at least 2")
    n = int(n)
    half_width = (n - 1) / 2.0
    coordinates = (np.arange(n, dtype=np.float64) - half_width) / half_width
    x = coordinates[np.newaxis, :]
    y = coordinates[::-1, np.newaxis]
    result = np.zeros((n, n), dtype=np.float64)

    for amplitude, a, b, x_center, y_center, angle in modified_shepp_logan_ellipses():
        theta = angle * np.pi / 180.0
        cos_theta, sin_theta = np.cos(theta), np.sin(theta)
        dx, dy = x - x_center, y - y_center
        u = dx * cos_theta + dy * sin_theta
        v = dy * cos_theta - dx * sin_theta
        inside = u**2 / a**2 + v**2 / b**2 <= 1.0
        result[inside] += amplitude

    return result


def save_phantom(output_dir: str | Path, n: int = 128) -> tuple[Path, Path]:
    """Save exact float64 values in .npy and a native-resolution grayscale PNG.

    The PNG uses a fixed display range [0, 1], with no axes, border, labels,
    interpolation, or antialiasing. Use the .npy data for numerical work.
    """
    from PIL import Image

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    result = matlab_phantom(n)
    data_path = output_dir / "phantom_image.npy"
    image_path = output_dir / "phantom_image.png"
    np.save(data_path, result, allow_pickle=False)
    pixels = np.rint(255.0 * np.clip(result, 0.0, 1.0)).astype(np.uint8)
    Image.fromarray(pixels).save(image_path)
    return data_path, image_path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=128)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    for path in save_phantom(args.output_dir, args.size):
        print(path)
