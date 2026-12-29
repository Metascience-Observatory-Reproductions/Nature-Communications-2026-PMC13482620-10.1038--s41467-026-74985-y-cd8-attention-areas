"""Compare the Fig. 5d source data with the published Fig. 5d bar chart.

Reads the Fig. 5 image embedded in the article PDF (sources/10.1038--s41467-026-74985-y.pdf,
PMC Open Access copy, PMC13482620), the transcribed source data (fig5d_source_data.csv) and
compare.csv. Panel d's bar chart is a raster image: horizontal bars (mean) with SD error bars and
the individual values as dots, x axis "CD8+ T cells /mm2", 0-150.

The x axis is calibrated on the panel's own tick marks (0 and 150; 50 and 100 are used as a
check), never on the data. On the published panel it measures, for each bar: the span of the
bar's right outline, the spans of the two error-bar caps, and the leftmost and rightmost dot.
It then states whether the file's mean, mean - SD, mean + SD, minimum and maximum fall within
those spans (figure_comparison.csv).

Outputs
- figure_comparison.csv: one row per measured feature.
- overlays/figure_5d_replot.png: the source-data values replotted on the panel's axis, with
  the positions measured on the published panel marked (no published pixels; the article is
  CC BY-NC-ND 4.0, which does not allow sharing adapted material).
- sources/overlays_local/figure_5d_overlay.png: the published panel and the same panel with
  the file's values drawn on it (kept locally, not committed).
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import fitz  # PyMuPDF  # noqa: E402
from scipy import ndimage  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-026-74985-y.pdf"

# Fig. 5 is the full-page image on PDF page 8 (index 7); 1967 x 2500 pixels.
FIG_PAGE = 7
# Crop of panel d's bar chart, in pixels of the embedded image (x0, y0, x1, y1).
CROP = (1080, 1360, 1960, 1830)
# Axis calibration from the panel's own tick marks (pixel x of the tick centre, full image).
# The tick marks are 5 px wide: "0" spans x 1203-1207, "150" spans x 1800-1805.
TICK_0_PX = 1205.0
TICK_150_PX = 1802.5
CHECK_TICKS = {50: 1404.0, 100: 1604.0}    # tick "50" spans 1402-1406, "100" 1602-1606
# Rows (full image) inside each bar, between its top and bottom outlines.
BANDS = {"Weak area": (1360 + 63, 1360 + 151), "Strong area": (1360 + 214, 1360 + 301)}
FILE_COL = {"Weak area": "Group1", "Strong area": "Group2"}   # by the bar means (observation 1)


def px_to_val(x):
    return (x - TICK_0_PX) * 150.0 / (TICK_150_PX - TICK_0_PX)


def val_to_px(v):
    return TICK_0_PX + v * (TICK_150_PX - TICK_0_PX) / 150.0


def load_image():
    doc = fitz.open(PDF)
    page = doc[FIG_PAGE]
    xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = fitz.Pixmap(fitz.csRGB, fitz.Pixmap(doc, xref))
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]


def runs(mask_col):
    best = cur = 0
    for v in mask_col:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def column_groups(xs):
    """Split sorted column indices into contiguous groups -> list of (first, last)."""
    out = []
    for x in xs:
        if out and x == out[-1][1] + 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return [tuple(g) for g in out]


def measure(img):
    grey = img.mean(axis=2)
    res = {}
    for bar, (ya, yb) in BANDS.items():
        band_dark = grey[ya:yb] < 100
        # tall vertical strokes inside the bar rows: the bar's right outline and the two caps
        tall = [x for x in range(int(TICK_0_PX) + 10, CROP[2]) if runs(band_dark[:, x]) >= 40]
        tall = [g for g in column_groups(tall) if g[0] < val_to_px(140)]   # drop the significance bracket
        # near-black pixels (dots and strokes); dots are the small connected components
        nb = img[ya:yb].max(axis=2) < 90
        nb[:, :int(TICK_0_PX) + 10] = False   # the y axis
        cut = int(val_to_px(142))
        nb[:, cut:] = False                    # the significance bracket and asterisks (x 146 and beyond)
        lab, n = ndimage.label(nb)
        xs = []
        for sl in ndimage.find_objects(lab):
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            # dots are 3-4 px across; skip caps and outlines (tall), the bracket arms (flat, 4 px
            # high) and anything cut off at the bracket
            if h < 30 and w <= 2 * h + 2 and sl[1].stop < cut:
                xs += [sl[1].start, sl[1].stop - 1]
        res[bar] = {"strokes": tall, "dot_px": (min(xs), max(xs))}
    return res


def main():
    img = load_image()
    data = {c: [] for c in ("Group1", "Group2")}
    for r in csv.DictReader(open(HERE / "fig5d_source_data.csv", encoding="utf-8")):
        for c in data:
            data[c].append(float(r[c]))
    reproduced = {c: 0 for c in data}
    for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
        for c in data:
            if round(float(r[f"{c}_generated"]), 1) == float(r[f"{c}_published"]):
                reproduced[c] += 1

    # calibration check on the two middle ticks
    for v, px in CHECK_TICKS.items():
        assert abs(val_to_px(v) - px) <= 1.0, (v, val_to_px(v), px)

    meas = measure(img)
    DOT_R = 2.0   # dot radius in px (isolated dots are 3-4 px across)
    rows = []
    for bar, m in meas.items():
        col = FILE_COL[bar]
        v = np.array(data[col])
        mean, sd = v.mean(), v.std(ddof=1)
        strokes = m["strokes"]
        assert len(strokes) == 3, (bar, strokes)
        (c1, c2, c3) = sorted(strokes)
        # the bar's right outline is the tallest of the three strokes (full bar height);
        # the two error-bar caps are about half as tall
        heights = []
        ya, yb = BANDS[bar]
        for g in (c1, c2, c3):
            heights.append(max(runs(img[ya - 8:yb + 8, x].mean(axis=1) < 100) for x in range(g[0], g[1] + 1)))
        end_i = int(np.argmax(heights))
        bar_end = (c1, c2, c3)[end_i]
        caps = [g for i, g in enumerate((c1, c2, c3)) if i != end_i]
        feats = [
            ("bar end (mean)", bar_end, mean),
            ("lower error-bar cap (mean - SD)", caps[0], mean - sd),
            ("upper error-bar cap (mean + SD)", caps[1], mean + sd),
        ]
        lo_px, hi_px = m["dot_px"]
        feats.append(("leftmost dot (minimum)", (lo_px, lo_px + 2 * DOT_R), v.min()))
        feats.append(("rightmost dot (maximum)", (hi_px - 2 * DOT_R, hi_px), v.max()))
        for name, (p0, p1), fv in feats:
            lo, hi = px_to_val(p0 - 0.5), px_to_val(p1 + 0.5)
            rows.append({"panel": "Fig. 5d", "bar": bar, "file_column": col, "feature": name,
                         "published_from": f"{lo:.1f}", "published_to": f"{hi:.1f}",
                         "file_value": f"{fv:.2f}", "within": "yes" if lo <= fv <= hi else "no",
                         "n_file_values": len(v), "n_reproduced": reproduced[col]})

    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n_in = sum(r["within"] == "yes" for r in rows)
    title = (f"Fig. 5d: {n_in} of {len(rows)} measured bar ends, error-bar caps and outermost dots "
             f"match the source data (within the drawn stroke; 1 px = 0.25 cells/mm²)")
    print(title)

    # ---- committed replot: file values + measured published positions, no published pixels
    (HERE / "overlays").mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(8.5, 5.0), dpi=150)
    ypos = {"Weak area": 1.0, "Strong area": 0.0}
    colour = {"Weak area": "#3f7f93", "Strong area": "#b0414a"}
    rng_offsets = np.linspace(-0.25, 0.25, 9)
    for bar, y in ypos.items():
        col = FILE_COL[bar]
        v = np.array(data[col])
        mean, sd = v.mean(), v.std(ddof=1)
        ax.barh(y, mean, height=0.6, color=colour[bar], alpha=0.35, edgecolor=colour[bar])
        for i, x in enumerate(v):   # strip of the file's values; vertical offset only spreads them
            ax.plot([x, x], [y + rng_offsets[i % 9] - 0.02, y + rng_offsets[i % 9] + 0.02],
                    color="red", lw=0.8)
        ax.errorbar(mean, y, xerr=sd, fmt="o", mfc="white", mec="black", ecolor="black",
                    capsize=8, lw=1.2, zorder=5)
        for r in rows:
            if r["bar"] == bar:
                a, b = float(r["published_from"]), float(r["published_to"])
                ax.add_patch(plt.Rectangle((a, y + 0.33), b - a, 0.08, color="black", zorder=6))
    ax.set_yticks([0, 1], ["Strong area\n(Group2)", "Weak area\n(Group1)"])
    ax.set_xlim(0, 150)
    ax.set_xticks([0, 50, 100, 150])
    ax.set_xlabel("CD8+ T cells /mm²")
    ax.set_ylim(-0.6, 1.6)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    ax.legend(handles=[
        Line2D([], [], color="red", lw=1, label=f"source-data value reproduced by the generator ({reproduced['Group1'] + reproduced['Group2']} of 320)"),
        Line2D([], [], marker="o", mfc="white", mec="black", color="black", label="mean ± SD recomputed from the file"),
        Patch(color="black", label="span measured on the published panel\n(bar end, caps, outermost dots)"),
    ], loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=7, frameon=False)
    ax.set_title(f"Fig. 5d replotted from the source data: {n_in} of {len(rows)} measured positions\n"
                 "of the published panel match the file (within the drawn stroke)", fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "overlays" / "figure_5d_replot.png")
    plt.close(fig)

    # ---- local overlay on the published panel (not committed: CC BY-NC-ND)
    loc = HERE / "sources" / "overlays_local"
    loc.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = CROP
    crop = img[y0:y1, x0:x1]
    fig, axs = plt.subplots(1, 2, figsize=(2 * (x1 - x0) / 120, (y1 - y0) / 120), dpi=120)
    for a in axs:
        a.imshow(crop)
        a.axis("off")
    axs[0].set_title("Fig. 5d as published")
    axs[1].set_title(title.replace(" match", "\nmatch"), fontsize=8)
    for bar, (ya, yb) in BANDS.items():
        v = np.array(data[FILE_COL[bar]])
        for x in v:
            axs[1].plot([val_to_px(x) - x0] * 2, [ya - y0 + 10, yb - y0 - 10], color="red", lw=0.4, alpha=0.7)
        mean, sd = v.mean(), v.std(ddof=1)
        ym = (ya + yb) / 2 - y0
        axs[1].plot([val_to_px(mean) - x0], [ym], "o", mfc="none", mec="yellow", ms=9, mew=2)
        for e in (mean - sd, mean + sd):
            axs[1].plot([val_to_px(e) - x0] * 2, [ym - 30, ym + 30], color="yellow", lw=1.5)
    fig.tight_layout()
    fig.savefig(loc / "figure_5d_overlay.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
