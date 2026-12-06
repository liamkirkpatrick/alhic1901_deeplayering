"""Plot opposite-face AC/DC ECM using the existing 10 mm median processing.

Run with the ECM environment. Depth offset and end trimming follow
sample_proccessing/proccess_oppface.ipynb. No dip adjustment is applied.
"""

import os
from pathlib import Path
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/paper2-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import ScalarFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/core_scripts"))
from ECMclass import ECM
from ecm_units import conductance_ns


def main():
    data = []
    for mode in ("AC", "DC"):
        face = ECM("alhic1901", "228_4", "o", mode,
                   str(ROOT / "data/ecm/raw") + "/")
        face.depth += 155.12
        face.rem_ends(15)
        face.smooth(10)
        data.append(face)

    fig, axes = plt.subplots(1, 2, figsize=(10.4, 6.4))
    fig.subplots_adjust(left=0.085, right=0.98, top=0.94,
                        bottom=0.26, wspace=0.28)
    depth_min = min(f.depth_s.min() for f in data)
    depth_max = max(f.depth_s.max() for f in data)
    for ax, face in zip(axes, data):
        midpoint = (face.y_left + face.y_right) / 2
        conductance = conductance_ns(face.meas_s, face.ACorDC)
        good = np.isfinite(conductance)
        lo, hi = np.percentile(conductance[good], [10, 90])
        norm = Normalize(lo, hi)
        for track in face.y_vec:
            idx = face.y_s == track
            order = np.argsort(face.depth_s[idx])
            depth = face.depth_s[idx][order]
            values = conductance[idx][order]
            depth_edges = np.r_[depth[0] - np.diff(depth)[0] / 2,
                                (depth[:-1] + depth[1:]) / 2,
                                depth[-1] + np.diff(depth)[-1] / 2]
            # Midpoints preserve irregular spacing of the last track.
            k = np.flatnonzero(face.y_vec == track)[0]
            left = ((face.y_vec[k-1] + track) / 2 if k else
                    track - face.y_space / 2)
            right = ((face.y_vec[k+1] + track) / 2
                     if k + 1 < len(face.y_vec) else track + face.y_space / 2)
            shown = np.ma.masked_invalid(values[:, None])
            cmap = matplotlib.colormaps["Spectral"].copy()
            # Mirror the opposite face while keeping the axis increasing left to right.
            x_edges = (midpoint - np.array([left, right])) / 1000
            ax.pcolormesh(x_edges, depth_edges, shown,
                          cmap=cmap, norm=norm, shading="flat", rasterized=True)
        ax.set_box_aspect(1)
        ax.set_xlim(-0.12, 0.12)
        ax.set_xticks(np.linspace(-0.12, 0.12, 5))
        ax.set_ylim(depth_max + 0.003, depth_min - 0.003)
        ax.set_xlabel("Distance across core (m)")
        ax.set_ylabel("Depth (m)")
        ax.ticklabel_format(axis="y", style="plain", useOffset=False)
        ax.set_title(face.ACorDC, weight="bold", pad=12)
        formatter = ScalarFormatter(useMathText=True)
        formatter.set_scientific(False)
        formatter.set_useOffset(False)
        colorbar = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap),
                                ax=ax, orientation="horizontal", fraction=0.075,
                                pad=0.16, aspect=22, extend="both", format=formatter)
        colorbar.set_label(f"{face.ACorDC} conductance (nS)")
    fig.canvas.draw()
    for ax in axes:
        bounds = ax.get_window_extent()
        assert abs(bounds.width / bounds.height - 1) < 1e-6
    out = ROOT / "figures/ecm"
    out.mkdir(parents=True, exist_ok=True)
    for suffix in ("png", "pdf"):
        path = out / f"228_4_opposite_AC_DC_conductance.{suffix}"
        fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
        print(path)
    plt.close(fig)


if __name__ == "__main__":
    main()
