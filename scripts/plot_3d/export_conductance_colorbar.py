"""Export Figure 1's AC conductance colorbar using its shared panel color range.

Run from any directory using the ECM environment. Only notebook setup,
data loading, and colorbar cells execute; 3D panels are exported separately
with the manuscript's figure1_panels/export_panels.py script.
"""

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/paper2-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, StrMethodFormatter

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "figures/figure1")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    notebook = Path(__file__).with_name("three_dim_publication-ready.ipynb")
    cells = json.loads(notebook.read_text())["cells"]
    os.chdir(notebook.parent)
    namespace = {}
    for index in (2, 4, 5, 7, 8, 9, 12, 14):
        exec(compile("".join(cells[index]["source"]),
                     f"{notebook}:cell {index}", "exec"), namespace)
    fig = namespace["fig"]
    colorbar = namespace["cbar"]
    colorbar.locator = MultipleLocator(1)
    colorbar.formatter = StrMethodFormatter("{x:g}")
    colorbar.update_ticks()
    for extension in ("png", "pdf"):
        destination = output / f"AC_conductance_colorbar.{extension}"
        fig.savefig(destination, dpi=600, bbox_inches="tight", pad_inches=0.04)
        print(destination)
    print("Shared conductance limits (nS):", namespace["norm"].vmin, namespace["norm"].vmax)
    plt.close(fig)


if __name__ == "__main__":
    main()
