"""Convert the existing revision's AC current colorbars from nA to nS.

Run using a Python environment with PyMuPDF and matplotlib. Only colorbar
text changes: existing data, colors, sample annotations, and layouts are
preserved. Original PDFs remain available for the submitted manuscript.
Figure 1's PowerPoint assembly is intentionally deferred. Regenerate the
AC/DC comparison separately with plot_228_4_opposite_ecm.py.
"""

import argparse
from collections import Counter
import os
from pathlib import Path
import re
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/paper2-matplotlib")

import fitz
from matplotlib.font_manager import findfont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/core_scripts"))
from ecm_units import conductance_ns

SOURCES = (
    "before_and_after", "argon_revised", "chem_results", "ghgs",
    "extra_chem_revised", "particle_concentration_log",
)


def spans(page):
    return [span for block in page.get_text("dict")["blocks"]
            for line in block.get("lines", []) for span in line["spans"]]


def convert(source, destination):
    doc = fitz.open(source)
    page = doc[0]
    original = spans(page)
    labels = [s for s in original if s["text"] == "AC Current (nA)"]
    if len(doc) != 1 or len(labels) != 1:
        raise ValueError(f"Expected exactly one AC current colorbar: {source}")
    label = labels[0]
    # Ticks occupy a single horizontal row just above the colorbar label.
    ticks = [s for s in original
             if re.fullmatch(r"\d+(?:\.\d+)?", s["text"])
             and 5 < label["origin"][1] - s["origin"][1] < 20
             and abs((s["bbox"][0] + s["bbox"][2]) / 2
                     - (label["bbox"][0] + label["bbox"][2]) / 2) < 120]
    if len(ticks) < 3:
        raise ValueError(f"Could not identify colorbar ticks: {source}")
    replacements = [(label, "AC conductance (nS)")]
    replacements += [(s, f"{conductance_ns(float(s['text']) * 1e-9):g}")
                     for s in ticks]
    # Change text only; retain every vector path and embedded image.
    for span, _ in replacements:
        page.add_redact_annot(fitz.Rect(span["bbox"]), fill=False)
    page.apply_redactions(images=0, graphics=0)
    fontfile = findfont("DejaVu Sans")
    font = fitz.Font(fontfile=fontfile)
    page.insert_font(fontname="ConductanceSans", fontfile=fontfile)
    for span, text in replacements:
        center = (span["bbox"][0] + span["bbox"][2]) / 2
        x = center - font.text_length(text, fontsize=span["size"]) / 2
        page.insert_text((x, span["origin"][1]), text,
                         fontsize=span["size"], fontname="ConductanceSans")
    expected = Counter(s["text"] for s in original)
    for old, new in replacements:
        expected.subtract([old["text"]])
        expected.update([new])
    actual = Counter(s["text"] for s in spans(page))
    if +expected != actual:
        raise AssertionError(f"Unexpected text changes: {source}: {expected - actual}, {actual - expected}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    doc.save(destination, garbage=4, deflate=True)
    print(destination)
    doc.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure-dir", type=Path,
                        default=ROOT.parent / "review_1/complex_basal_revisions/figures")
    args = parser.parse_args()
    for name in SOURCES:
        convert(args.figure_dir / f"{name}.pdf",
                args.figure_dir / f"{name}_conductance.pdf")


if __name__ == "__main__":
    main()
