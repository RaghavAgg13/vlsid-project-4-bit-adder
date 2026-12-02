import os
import io
import time
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
from matplotlib.patches import FancyArrowPatch
import numpy as np

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Colors matched to Magic SCN6M_DEEP.09.tech27 & Prof. Abhishek Srivastava's Magic Tutorial Slides
COLORS = {
    "nwell_fill": "#FEF9C3",
    "nwell_edge": "#D97706",
    "pdiff": "#9A5B13",        # brown (pdiffusion)
    "ndiff": "#16A34A",        # green (ndiffusion)
    "poly": "#DC2626",         # red (poly-silicon)
    "pfet": "#D97706",         # p-MOSFET channel (ptransistor)
    "nfet": "#65A30D",         # n-MOSFET channel (ntransistor)
    "m1": "#2563EB",           # blue (metal-1)
    "m2": "#9333EA",           # purple (metal-2)
    "diff_contact": "#111827", # black X (pdcontact / ndcontact: diff <-> metal-1, 4x4 lambda)
    "poly_contact": "#7E22CE", # purple X (polycontact: poly-silicon <-> metal-1, 4x4 lambda, Slide 11 & 19)
    "m2_bg": "#3730A3",        # indigo + (m2contact: metal-1 <-> metal-2, 5x5 lambda)
    "m2_edge": "#6366F1",
    "nwsc": "#4ADE80",         # nsubstratencontact
    "psc": "#B45309",          # psubstratepcontact
}


def get_aspect_scale(ax):
    """Compute data-units ratio (dx_per_inch / dy_per_inch) so squares and circles render true-to-aspect."""
    fig = ax.figure
    bbox = ax.get_window_extent().transformed(fig.dpi_scale_trans.inverted())
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    dx_per_in = (xlim[1] - xlim[0]) / max(bbox.width, 1e-6)
    dy_per_in = (ylim[1] - ylim[0]) / max(bbox.height, 1e-6)
    return dx_per_in / dy_per_in, 1.0


def draw_diff_contact(ax, x, y, size=0.33, sx=1.0):
    """Draw pdcontact / ndcontact (diffusion <-> metal-1, 4x4 lambda): dark square with white X."""
    w, h = size * sx, size
    rect = patches.Rectangle(
        (x - w / 2, y - h / 2), w, h,
        facecolor=COLORS["diff_contact"], edgecolor="#FFFFFF", linewidth=0.9, zorder=8
    )
    ax.add_patch(rect)
    dx, dy = w * 0.33, h * 0.33
    ax.plot([x - dx, x + dx], [y - dy, y + dy], color="#FFFFFF", lw=1.3, zorder=9)
    ax.plot([x - dx, x + dx], [y + dy, y - dy], color="#FFFFFF", lw=1.3, zorder=9)


def draw_polycontact(ax, x, y, size=0.34, sx=1.0):
    """Draw polycontact (poly-silicon <-> metal-1, Slide 11 & 19): purple square with white X."""
    w, h = size * sx, size
    rect = patches.Rectangle(
        (x - w / 2, y - h / 2), w, h,
        facecolor=COLORS["poly_contact"], edgecolor="#FFFFFF", linewidth=0.95, zorder=8
    )
    ax.add_patch(rect)
    dx, dy = w * 0.33, h * 0.33
    ax.plot([x - dx, x + dx], [y - dy, y + dy], color="#FFFFFF", lw=1.35, zorder=9)
    ax.plot([x - dx, x + dx], [y + dy, y - dy], color="#FFFFFF", lw=1.35, zorder=9)


def draw_m2contact(ax, x, y, size=0.36, sx=1.0):
    """Draw m2contact (metal-1 <-> metal-2 via, 5x5 lambda): indigo box with white +."""
    w, h = size * sx, size
    outer = patches.Rectangle(
        (x - w / 2, y - h / 2), w, h,
        facecolor=COLORS["m2_bg"], edgecolor=COLORS["m2_edge"], linewidth=1.25, zorder=9
    )
    ax.add_patch(outer)
    dx, dy = w * 0.33, h * 0.33
    ax.plot([x - dx, x + dx], [y, y], color="#FFFFFF", lw=1.45, zorder=10)
    ax.plot([x, x], [y - dy, y + dy], color="#FFFFFF", lw=1.45, zorder=10)


def draw_tap(ax, x, y, kind="nsc", size=0.40, sx=1.0):
    """Draw nsubstratencontact (nwell tap) or psubstratepcontact (substrate tap)."""
    w, h = size * sx, size
    fc = COLORS["nwsc"] if kind == "nsc" else COLORS["psc"]
    ec = "#166534" if kind == "nsc" else "#78350F"
    rect = patches.Rectangle(
        (x - w / 2, y - h / 2), w, h,
        facecolor=fc, edgecolor=ec, linewidth=1.3, hatch="///", zorder=8
    )
    ax.add_patch(rect)
    dx, dy = w * 0.30, h * 0.30
    ax.plot([x - dx, x + dx], [y - dy, y + dy], color="#111827", lw=1.2, zorder=9)
    ax.plot([x - dx, x + dx], [y + dy, y - dy], color="#111827", lw=1.2, zorder=9)


def draw_m1_diff_drop(ax, x, y_diff, y_target, sx=1.0, lw=3.6):
    """Connect pdiffusion/ndiffusion straight in metal-1 (zero m2contact/metal-2 when no wires cross)."""
    draw_diff_contact(ax, x, y_diff, sx=sx)
    ax.plot([x, x], [y_diff, y_target], color=COLORS["m1"], lw=lw, solid_capstyle="butt", zorder=5)


def draw_m2_diff_bridge(ax, x, y_diff, y_via, y_target, sx=1.0, via_at_target=False, lw_m1=3.6, lw_m2=3.3):
    """Inline crossover strap: pdcontact/ndcontact -> short metal-1 neck off diffusion -> m2contact (5x5) -> vertical metal-2."""
    draw_diff_contact(ax, x, y_diff, sx=sx)
    ax.plot([x, x], [y_diff, y_via], color=COLORS["m1"], lw=lw_m1, solid_capstyle="butt", zorder=5)
    draw_m2contact(ax, x, y_via, sx=sx)
    ax.plot([x, x], [y_via, y_target], color=COLORS["m2"], lw=lw_m2, solid_capstyle="butt", zorder=6)
    if via_at_target:
        draw_m2contact(ax, x, y_target, sx=sx)


def draw_fet(ax, x, y, kind="pfet", label="", label_dy=0.64, sx=1.0, fontsize=7.1):
    """Draw p-MOSFET or n-MOSFET gate intersection with W/L annotation."""
    w, h = 0.48 * sx, 0.56
    fc = COLORS["pfet"] if kind == "pfet" else COLORS["nfet"]
    ec = "#7C2D12" if kind == "pfet" else "#365314"
    rect = patches.Rectangle(
        (x - w / 2, y - h / 2), w, h,
        facecolor=fc, edgecolor=ec, linewidth=1.2, hatch="xxx", zorder=6
    )
    ax.add_patch(rect)
    if label:
        ax.text(
            x, y + label_dy, label,
            ha="center", va="center", fontsize=fontsize, fontweight="bold",
            color="#111827",
            bbox=dict(boxstyle="round,pad=0.13", fc="#FFFFFF", ec="#D1D5DB", alpha=0.95, lw=0.7),
            zorder=12
        )


def draw_diff_badge(ax, x, y, text, dy=0.52, dx=0.0):
    ax.text(
        x + dx, y + dy, text,
        ha="center", va="center", fontsize=6.8, fontweight="bold",
        color="#1F2937",
        bbox=dict(boxstyle="round,pad=0.11", fc="#F9FAFB", ec="#9CA3AF", alpha=0.95, lw=0.6),
        zorder=11
    )


def draw_net_tag(ax, x, y, text, color=COLORS["m1"], ha="center"):
    ax.text(
        x, y, text,
        ha=ha, va="center", fontsize=7.1, fontweight="bold",
        color=color,
        bbox=dict(boxstyle="round,pad=0.16", fc="#FFFFFF", ec=color, alpha=0.96, lw=0.75),
        zorder=12
    )


def draw_graph_panel(ax, title, nodes, edges, odd_nodes, trail_text):
    """Draw Pull-Up / Pull-Down Euler graph panel."""
    ax.set_xlim(-0.8, 10.8)
    ax.set_ylim(-0.75, 4.35)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title(title, fontsize=9.8, fontweight="bold", color="#111827", pad=4)

    frame = FancyBboxPatch(
        (-0.6, -0.60), 11.2, 4.75,
        boxstyle="round,pad=0.12", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.0, zorder=0
    )
    ax.add_patch(frame)

    for item in edges:
        if len(item) == 5:
            u, v, lbl, rad, step = item
            t_pos = 0.5
        else:
            u, v, lbl, rad, step, t_pos = item
        x1, y1 = nodes[u]
        x2, y2 = nodes[v]
        if abs(rad) < 1e-6:
            ax.plot([x1, x2], [y1, y2], color="#334155", lw=1.8, zorder=2)
            mx = x1 + t_pos * (x2 - x1)
            my = y1 + t_pos * (y2 - y1)
        else:
            patch = FancyArrowPatch(
                (x1, y1), (x2, y2),
                connectionstyle=f"arc3,rad={rad}",
                arrowstyle="-", color="#334155", lw=1.8, zorder=2
            )
            ax.add_patch(patch)
            dx, dy = x2 - x1, y2 - y1
            cx = (x1 + x2) / 2.0 + rad * dy
            cy = (y1 + y2) / 2.0 - rad * dx
            t = t_pos
            mx = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2
            my = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2

        badge = f"{step}:{lbl}" if step else lbl
        ax.text(
            mx, my, badge,
            ha="center", va="center", fontsize=6.9, fontweight="bold",
            color="#991B1B" if step else "#1E293B",
            bbox=dict(boxstyle="round,pad=0.13", fc="#FEF2F2" if step else "#FFFFFF",
                      ec="#FCA5A5" if step else "#94A3B8", lw=0.8),
            zorder=5
        )

    for name, (nx, ny) in nodes.items():
        is_odd = name in odd_nodes
        fc = "#FEE2E2" if is_odd else "#E0F2FE"
        ec = "#DC2626" if is_odd else "#0369A1"
        lw = 2.0 if is_odd else 1.4
        circ = patches.Circle((nx, ny), radius=0.40, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=4)
        ax.add_patch(circ)
        ax.text(nx, ny, name, ha="center", va="center", fontsize=7.6, fontweight="bold", color="#0F172A", zorder=6)

    ax.text(
        5.0, -0.30, trail_text,
        ha="center", va="center", fontsize=7.4, fontweight="bold", color="#0F172A",
        bbox=dict(boxstyle="round,pad=0.17", fc="#EFF6FF", ec="#93C5FD", lw=0.8),
        zorder=6
    )


def draw_legend_bar(ax, note_text=None):
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    box = FancyBboxPatch((0.3, 0.3), 99.4, 6.6, boxstyle="round,pad=0.2",
                         facecolor="#F9FAFB", edgecolor="#D1D5DB", linewidth=1.0)
    ax.add_patch(box)

    items = [
        ("nwell", "nwell\n(N-well)"),
        ("pdiff", "pdiffusion\n(brown)"),
        ("ndiff", "ndiffusion\n(green)"),
        ("poly", "poly-silicon\n(red)"),
        ("pfet", "p-MOSFET\n(ptransistor)"),
        ("nfet", "n-MOSFET\n(ntransistor)"),
        ("m1", "metal-1\n(direct / H)"),
        ("m2", "metal-2\n(crossover V)"),
        ("dc", "pdcontact /\nndcontact (4x4)"),
        ("pc", "polycontact\n(4x4, poly-M1)"),
        ("m2c", "m2contact\n(5x5, M1-M2)"),
        ("tap", "nsubstrate / psub-\nstratepcontact"),
    ]

    sx, _ = get_aspect_scale(ax)
    xs = np.linspace(3.4, 93.0, len(items))
    for i, (kind, lbl) in enumerate(items):
        xc = xs[i]
        yc = 4.65
        if kind == "nwell":
            p = patches.Rectangle((xc - 1.05, yc - 0.8), 2.1, 1.6, fc=COLORS["nwell_fill"], ec=COLORS["nwell_edge"], hatch="///", lw=1.0)
            ax.add_patch(p)
        elif kind == "pdiff":
            ax.plot([xc - 1.05, xc + 1.05], [yc, yc], color=COLORS["pdiff"], lw=5.0, solid_capstyle="butt")
        elif kind == "ndiff":
            ax.plot([xc - 1.05, xc + 1.05], [yc, yc], color=COLORS["ndiff"], lw=5.0, solid_capstyle="butt")
        elif kind == "poly":
            ax.plot([xc, xc], [yc - 0.9, yc + 0.9], color=COLORS["poly"], lw=3.0, solid_capstyle="butt")
        elif kind == "pfet":
            p = patches.Rectangle((xc - 0.78, yc - 0.8), 1.56, 1.6, fc=COLORS["pfet"], ec="#7C2D12", hatch="xxx", lw=1.0)
            ax.add_patch(p)
        elif kind == "nfet":
            p = patches.Rectangle((xc - 0.78, yc - 0.8), 1.56, 1.6, fc=COLORS["nfet"], ec="#365314", hatch="xxx", lw=1.0)
            ax.add_patch(p)
        elif kind == "m1":
            ax.plot([xc - 1.05, xc + 1.05], [yc, yc], color=COLORS["m1"], lw=3.5, solid_capstyle="butt")
        elif kind == "m2":
            ax.plot([xc, xc], [yc - 0.9, yc + 0.9], color=COLORS["m2"], lw=3.5, solid_capstyle="butt")
        elif kind == "dc":
            draw_diff_contact(ax, xc, yc, size=1.55, sx=sx)
        elif kind == "pc":
            draw_polycontact(ax, xc, yc, size=1.55, sx=sx)
        elif kind == "m2c":
            draw_m2contact(ax, xc, yc, size=1.60, sx=sx)
        elif kind == "tap":
            draw_tap(ax, xc - 0.65, yc, "nsc", size=1.35, sx=sx)
            draw_tap(ax, xc + 0.65, yc, "psc", size=1.35, sx=sx)

        ax.text(xc, 1.90, lbl, ha="center", va="center", fontsize=6.3, fontweight="bold", color="#374151", linespacing=1.05)


def setup_stick_canvas(ax, xmin, xmax, ymin, ymax, nwell_box, vdd_y, gnd_y, vdd_span, gnd_span):
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.axis("off")

    sx, _ = get_aspect_scale(ax)

    for gx in range(int(math.ceil(xmin)), int(math.floor(xmax)) + 1):
        ax.axvline(gx, color="#F3F4F6", lw=0.6, zorder=0)

    nx, ny, nw, nh = nwell_box
    nwell = patches.Rectangle(
        (nx, ny), nw, nh,
        facecolor=COLORS["nwell_fill"], edgecolor=COLORS["nwell_edge"],
        hatch="///", linewidth=0.0, zorder=1
    )
    ax.add_patch(nwell)
    ax.text(nx + 0.3, ny + 0.25, "nwell", fontsize=7.8, fontweight="bold", color="#92400E", zorder=2)

    ax.plot(vdd_span, [vdd_y, vdd_y], color=COLORS["m1"], lw=6.0, solid_capstyle="butt", zorder=5)
    ax.plot(gnd_span, [gnd_y, gnd_y], color=COLORS["m1"], lw=6.0, solid_capstyle="butt", zorder=5)
    ax.text(vdd_span[0] + 0.1, vdd_y + 0.42, "VDD (metal-1)", fontsize=8.4, fontweight="bold", color="#1D4ED8", zorder=7)
    ax.text(gnd_span[0] + 0.1, gnd_y - 0.62, "GND (metal-1)", fontsize=8.4, fontweight="bold", color="#1D4ED8", zorder=7)
    return sx


def make_figure(title, subtitle, p_graph, n_graph, stick_fn, legend_note, filename, figsize=(15, 10.8)):
    fig_h = round(figsize[1] * 0.65, 2)
    fig = plt.figure(figsize=(figsize[0], fig_h), facecolor="#FFFFFF")
    fig.suptitle(title, fontsize=14.5, fontweight="bold", color="#0F172A", y=0.955)

    ax_st = fig.add_axes([0.03, 0.155, 0.94, 0.762])
    ax_lg = fig.add_axes([0.02, 0.020, 0.96, 0.115])

    stick_fn(ax_st)
    draw_legend_bar(ax_lg, legend_note)

    out_path = os.path.join(OUT_DIR, filename)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220)
    plt.close(fig)
    data = buf.getvalue()
    tmp_path = out_path + ".tmp"
    for attempt in range(5):
        try:
            with open(tmp_path, "wb") as f:
                f.write(data)
            os.replace(tmp_path, out_path)
            break
        except (OSError, PermissionError):
            if attempt == 4:
                raise
            time.sleep(0.25)
    print("Generated:", out_path)


# ==============================================================================
# 1. GENERATE BLOCK (and.cir: NAND2 + CMOS Inverter, 6T, 0 breaks)
# ==============================================================================
def build_generate():
    p_nodes = {"vdd": (1.5, 1.50), "x": (4.8, 3.35), "out": (8.6, 1.50)}
    p_edges = [
        ("vdd", "x", "M1:a (3/2)", 0.22, "1", 0.50),
        ("x", "vdd", "M2:b (3/2)", 0.28, "2", 0.50),
        ("vdd", "out", "X1p:x (4/2)", 0.14, "3", 0.50),
    ]
    n_nodes = {"x": (1.2, 2.1), "y": (3.8, 2.1), "gnd": (6.4, 2.1), "out": (9.0, 2.1)}
    n_edges = [
        ("x", "y", "M3:a (3/2)", 0.0, "1"),
        ("y", "gnd", "M4:b (3/2)", 0.0, "2"),
        ("gnd", "out", "X1n:x (3/2)", 0.0, "3"),
    ]
    p_graph = ("Pull-Up Network (p-MOSFET) — 2 Odd Vertices {vdd, out}", p_nodes, p_edges, {"vdd", "out"},
               "Euler Path (0 breaks):  vdd —(a)— x —(b)— vdd —(x)— out   [Order: a - b - x]")
    n_graph = ("Pull-Down Network (n-MOSFET) — 2 Odd Vertices {x, out}", n_nodes, n_edges, {"x", "out"},
               "Euler Path (0 breaks):  x —(a)— y —(b)— gnd —(x)— out   [Common: a - b - x]")

    def draw_stick(ax):
        sx = setup_stick_canvas(ax, -0.5, 13.8, -1.0, 11.6, (0.2, 7.0, 13.0, 3.9), 10.3, 0.0, (-0.1, 13.4), (-0.1, 13.4))
        y_p, y_n = 8.4, 1.8

        ax.plot([1.1, 10.9], [y_p, y_p], color=COLORS["pdiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([1.1, 10.9], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)

        for gx, glbl, plbl, nlbl in [
            (3.0, "a", "M1 (3/2)", "M3 (3/2)"),
            (6.0, "b", "M2 (3/2)", "M4 (3/2)"),
            (9.0, "x", "X1p (4/2)", "X1n (3/2)"),
        ]:
            ax.plot([gx, gx], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
            draw_fet(ax, gx, y_p, "pfet", plbl, label_dy=0.64, sx=sx)
            draw_fet(ax, gx, y_n, "nfet", nlbl, label_dy=-0.64, sx=sx)
            ax.text(gx + 0.18, 6.7, glbl, fontsize=8.4, fontweight="bold", color="#991B1B")

        ax.plot([0.0, 3.0], [6.2, 6.2], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 3.0, 6.2, sx=sx)
        draw_net_tag(ax, -0.05, 6.2, "in: a")

        ax.plot([0.0, 6.0], [5.2, 5.2], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 6.0, 5.2, sx=sx)
        draw_net_tag(ax, -0.05, 5.2, "in: b")

        # x (metal-1): direct metal-1 from M3 drain (1.5) & metal-2 jumper from M1/M2 (4.5) to X1 polycontact (9.0)
        ax.plot([1.5, 9.0], [4.1, 4.1], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 9.0, 4.1, sx=sx)
        draw_net_tag(ax, 7.2, 4.48, "x (metal-1)")

        # x=1.5: vdd -> direct metal-1 up; x -> direct metal-1 up to 4.1 (zero crossings!)
        draw_m1_diff_drop(ax, 1.5, y_p, 10.3, sx=sx)
        draw_diff_badge(ax, 1.5, y_p, "vdd", dy=-0.52)

        draw_m1_diff_drop(ax, 1.5, y_n, 4.1, sx=sx)
        draw_diff_badge(ax, 1.5, y_n, "x", dy=-0.52)

        # x=4.5: M1/M2 drain (x) crosses in: b (5.2) -> only crossover! Inline metal-2 bridge at x=4.5; NMOS y has no contact
        draw_m2_diff_bridge(ax, 4.5, y_p, y_p - 1.05, 4.1, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 4.5, y_p, "x", dy=0.52)
        draw_diff_badge(ax, 4.5, y_n, "y (no contact)", dy=0.45)

        # x=7.5: vdd -> direct metal-1 up; gnd -> direct metal-1 down (zero crossings!)
        draw_m1_diff_drop(ax, 7.5, y_p, 10.3, sx=sx)
        draw_diff_badge(ax, 7.5, y_p, "vdd", dy=-0.52)

        draw_m1_diff_drop(ax, 7.5, y_n, 0.0, sx=sx)
        draw_diff_badge(ax, 7.5, y_n, "gnd", dy=0.52)

        # x=10.5: out -> direct metal-1 straight down between X1p & X1n -> out (G) (nothing crosses right of X1!)
        draw_m1_diff_drop(ax, 10.5, y_p, y_n, sx=sx)
        draw_diff_contact(ax, 10.5, y_n, sx=sx)
        ax.plot([10.5, 12.9], [3.3, 3.3], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_diff_badge(ax, 10.5, y_p, "out", dy=0.52)
        draw_diff_badge(ax, 10.5, y_n, "out", dy=-0.52)
        draw_net_tag(ax, 12.95, 3.3, "out (G)")

        draw_tap(ax, 12.0, 10.3, "nsc", sx=sx)
        ax.text(12.0, 9.7, "nsubstratencontact", ha="center", fontsize=6.5, color="#166534", fontweight="bold")
        draw_tap(ax, 12.0, 0.0, "psc", sx=sx)
        ax.text(12.0, 0.6, "psubstratepcontact", ha="center", fontsize=6.5, color="#78350F", fontweight="bold")

    make_figure(
        "1. Generate Block (and.cir: NAND2 + CMOS Inverter)",
        "Static CMOS NAND2 + Inverter (6T) | 1 Continuous pdiffusion + 1 Continuous ndiffusion (0 Breaks) | Note: clk port unused in and.cir",
        p_graph, n_graph, draw_stick,
        "Direct metal-1 for VDD, GND, M3(x), and out(G); inline m2contact + metal-2 ONLY on M1/M2(x) crossing in: b.",
        "01_generate_and.png",
        figsize=(15.0, 10.0)
    )


# ==============================================================================
# 2. SUM BLOCK (sum_block.cir: CMOS Inverter + TG-MUX XOR, 6T, 0 breaks)
# ==============================================================================
def build_sum():
    p_nodes = {"vdd": (1.0, 2.2), "a_": (3.8, 2.2), "out": (6.6, 2.2), "a": (9.2, 2.2)}
    p_edges = [
        ("vdd", "a_", "X1p:a (4/2)", 0.0, "1"),
        ("a_", "out", "M4:b_ (3/2)", 0.0, "2"),
        ("out", "a", "M3:b (3/2)", 0.0, "3"),
    ]
    n_nodes = {"gnd": (1.0, 2.2), "a_": (3.8, 2.2), "out": (6.6, 2.2), "a": (9.2, 2.2)}
    n_edges = [
        ("gnd", "a_", "X1n:a (3/2)", 0.0, "1"),
        ("a_", "out", "M2:b (3/2)", 0.0, "2"),
        ("out", "a", "M1:b_ (3/2)", 0.0, "3"),
    ]
    p_graph = ("Pull-Up Network (p-MOSFET) — 2 Odd Vertices {vdd, a}", p_nodes, p_edges, {"vdd", "a"},
               "Euler Path (0 breaks):  vdd —(a)— a_ —(b_)— out —(b)— a")
    n_graph = ("Pull-Down Network (n-MOSFET) — 2 Odd Vertices {gnd, a}", n_nodes, n_edges, {"gnd", "a"},
               "Euler Path (0 breaks):  gnd —(a)— a_ —(b)— out —(b_)— a   [b/b_ swap across rows]")

    def draw_stick(ax):
        sx = setup_stick_canvas(ax, -0.6, 15.0, -1.0, 13.0, (0.2, 8.2, 14.0, 4.2), 11.7, 0.0, (-0.1, 14.6), (-0.1, 14.6))
        y_p, y_n = 9.5, 1.8

        ax.plot([1.1, 10.9], [y_p, y_p], color=COLORS["pdiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([1.1, 10.9], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)

        ax.plot([3.0, 3.0], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 3.0, y_p, "pfet", "X1p:a (4/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 3.0, y_n, "nfet", "X1n:a (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([6.0, 6.0], [7.4, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        ax.plot([6.0, 6.0], [y_n - 0.65, 6.4], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 6.0, y_p, "pfet", "M4:b_ (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 6.0, y_n, "nfet", "M2:b (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([9.0, 9.0], [6.4, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        ax.plot([9.0, 9.0], [y_n - 0.65, 5.4], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 9.0, y_p, "pfet", "M3:b (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 9.0, y_n, "nfet", "M1:b_ (3/2)", label_dy=-0.64, sx=sx)

        # Horizontal metal-1 tracks (ordered cleanly so x=7.5 bottom & x=10.5 bottom/middle need fewer vias)
        ax.plot([0.0, 12.1], [7.4, 7.4], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 6.0, 7.4, sx=sx)
        draw_net_tag(ax, -0.05, 7.4, "in: b_ (~Ci)")

        ax.plot([0.0, 9.0], [6.4, 6.4], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 6.0, 6.4, sx=sx)
        draw_polycontact(ax, 9.0, 6.4, sx=sx)
        draw_net_tag(ax, -0.05, 6.4, "in: b (Ci)")

        ax.plot([9.0, 12.1], [5.4, 5.4], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 9.0, 5.4, sx=sx)
        draw_net_tag(ax, 10.6, 5.75, "b_ (metal-1)")

        # Put out (Si) at 4.3 (x=7.5 -> 14.3) and in: a (Pi) at 3.2 (x=0.0 -> 10.5)
        ax.plot([7.5, 14.3], [4.3, 4.3], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_net_tag(ax, 14.35, 4.3, "out (Si)")

        ax.plot([0.0, 10.5], [3.2, 3.2], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 3.0, 3.2, sx=sx)
        draw_net_tag(ax, -0.05, 3.2, "in: a (Pi)")

        # vdd / gnd at x=1.5 -> direct vertical metal-1 (zero crossings!)
        draw_m1_diff_drop(ax, 1.5, y_p, 11.7, sx=sx)
        draw_diff_badge(ax, 1.5, y_p, "vdd", dy=-0.52)

        draw_m1_diff_drop(ax, 1.5, y_n, 0.0, sx=sx)
        draw_diff_badge(ax, 1.5, y_n, "gnd", dy=0.52)

        # a_ at x=4.5 -> inline metal-2 bridge between y_p and y_n (crosses in: b_, in: b, in: a)
        draw_m2_diff_bridge(ax, 4.5, y_p, y_p - 1.05, y_n + 1.05, sx=sx, via_at_target=True)
        ax.plot([4.5, 4.5], [y_n, y_n + 1.05], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_diff_contact(ax, 4.5, y_n, sx=sx)
        draw_diff_badge(ax, 4.5, y_p, "a_", dy=0.52)
        draw_diff_badge(ax, 4.5, y_n, "a_", dy=-0.52)

        # out at x=7.5 -> top half crosses in: b_ & in: b (inline metal-2 to 4.3); bottom half crosses in: a (3.2) -> inline metal-2 up to 4.3
        draw_m2_diff_bridge(ax, 7.5, y_p, y_p - 1.05, 4.3, sx=sx, via_at_target=True)
        draw_m2_diff_bridge(ax, 7.5, y_n, y_n + 0.72, 4.3, sx=sx, via_at_target=False)
        draw_diff_badge(ax, 7.5, y_p, "out", dy=0.52)
        draw_diff_badge(ax, 7.5, y_n, "out", dy=-0.52)

        # a at x=10.5 -> bottom (y_n to 3.2) crosses NOTHING -> direct metal-1! Top (y_p to 3.2) crosses in: b_ & out -> inline metal-2!
        draw_m1_diff_drop(ax, 10.5, y_n, 3.2, sx=sx)
        draw_m2_diff_bridge(ax, 10.5, y_p, y_p - 1.05, 3.2, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 10.5, y_p, "a", dy=0.52)
        draw_diff_badge(ax, 10.5, y_n, "a", dy=-0.52)

        # metal-2 swap for b_ at x=12.1
        ax.plot([12.1, 12.1], [5.4, 7.4], color=COLORS["m2"], lw=3.5, zorder=6)
        draw_m2contact(ax, 12.1, 7.4, sx=sx)
        draw_m2contact(ax, 12.1, 5.4, sx=sx)
        ax.text(12.35, 6.4, "b_ (metal-2)", fontsize=7.1, fontweight="bold", color=COLORS["m2"], va="center")

        draw_tap(ax, 13.0, 11.7, "nsc", sx=sx)
        ax.text(13.0, 11.1, "nsubstratencontact", ha="center", fontsize=6.5, color="#166534", fontweight="bold")
        draw_tap(ax, 13.0, 0.0, "psc", sx=sx)
        ax.text(13.0, 0.6, "psubstratepcontact", ha="center", fontsize=6.5, color="#78350F", fontweight="bold")

    make_figure(
        "2. Sum Block (sum_block.cir: CMOS Inverter + TG-MUX XOR)",
        "Inverter + Transmission-Gate MUX XOR (6T) | 1 Continuous pdiffusion (a-b_-b) + 1 Continuous ndiffusion (a-b-b_) | 0 Breaks",
        p_graph, n_graph, draw_stick,
        "Direct metal-1 for VDD, GND, and non-crossing a(NMOS)->in: a; inline metal-2 bridges only across crossing channel tracks (0 sideways shifts).",
        "02_sum_block.png",
        figsize=(15.4, 10.2)
    )


# ==============================================================================
# 3. CARRY GATE 1 (carry.cir: C1, C2 Domino Stage - 15T, 0 core breaks)
# ==============================================================================
def build_carry_gate1():
    p_nodes = {"vdd": (5.0, 1.45), "x1": (2.2, 3.35), "x2": (7.8, 3.35), "c1": (0.7, 0.6), "c2": (9.3, 0.6)}
    p_edges = [
        ("vdd", "x1", "Mk1:c1 (3/9)", -0.28, "P1"),
        ("x1", "vdd", "M1:clk (4/2)", -0.28, "P2"),
        ("vdd", "x2", "M4:clk (4/2)", -0.28, "P3"),
        ("x2", "vdd", "Mk2:c2 (3/9)", -0.28, "P4"),
        ("vdd", "c1", "X1p:x1 (12/2)", 0.0, "S1"),
        ("vdd", "c2", "X2p:x2 (12/2)", 0.0, "S2"),
    ]
    n_nodes = {"z1": (4.9, 0.65), "y1": (0.35, 2.15), "x1": (2.35, 3.55), "x2": (9.5, 2.35), "gnd": (5.3, 3.55)}
    n_edges = [
        ("z1", "y1", "M3:c0 (10)", -0.18, "1", 0.50),
        ("y1", "x1", "M2:p0 (10)", -0.15, "2", 0.50),
        ("x1", "z1", "M5:g0 (6)", 0.18, "3", 0.52),
        ("z1", "gnd", "M8:clk (10)", -0.30, "4", 0.52),
        ("gnd", "z1", "M9:clk (10)", -0.32, "5", 0.56),
        ("z1", "x2", "M6:g1 (4)", 0.18, "6", 0.55),
        ("x2", "x1", "M7:p1 (10)", 0.10, "7", 0.45),
    ]
    p_graph = ("Pull-Up Network (p-MOSFET) — Precharge+Keepers (1 strip) + X1/X2 Inv", p_nodes, p_edges, {"c1", "c2"},
               "Core (0 brk): vdd—c1—x1—clk—vdd—clk—x2—c2—vdd | Inv: c1—x1—vdd—x2—c2")
    n_graph = ("Pull-Down Network (n-MOSFET, 7T) — 2 Odd Vertices {z1, x1} => 1 Strip!", n_nodes, n_edges, {"z1", "x1"},
               "Euler (0 brk): z1—(c0)—y1—(p0)—x1—(g0)—z1—(clk)—gnd—(clk)—z1—(g1)—x2—(p1)—x1")

    def draw_stick(ax):
        u = 1.5
        col = lambda k: k * u
        xmax = col(24.5)
        sx = setup_stick_canvas(ax, -0.6, xmax, -2.0, 15.2, (0.3, 10.2, xmax - 1.0, 4.3), 13.9, 0.0, (-0.1, xmax - 0.4), (-0.1, xmax - 0.4))
        y_p, y_n = 11.6, 3.0

        ax.plot([col(4.75), col(13.45)], [y_p, y_p], color=COLORS["pdiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([col(16.75), col(21.45)], [y_p, y_p], color=COLORS["pdiff"], lw=10.5, solid_capstyle="butt", zorder=3)
        ax.text(col(19.0), 14.6, "Skewed Inverters X1, X2 (inv_sk: Wp=12/2, Wn=3/2)", ha="center", fontsize=7.6, fontweight="bold", color="#7C2D12")

        ax.plot([col(1.05), col(15.45)], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([col(16.75), col(21.45)], [y_n, y_n], color=COLORS["ndiff"], lw=6.0, solid_capstyle="butt", zorder=3)

        # Eval n-MOSFET gates: poly-silicon passes straight under GND (metal-1) -> inline polycontact below GND (no m2contact/shifts!)
        for k, glbl, fet_lbl in [
            (2, "c0", "M3 (10/2)"),
            (4, "p0", "M2 (10/2)"),
            (6, "g0", "M5 (6/2)"),
            (12, "g1", "M6 (4/2)"),
            (14, "p1", "M7 (10/2)"),
        ]:
            gx = col(k)
            ax.plot([gx, gx], [-1.05, y_n + 0.45], color=COLORS["poly"], lw=3.6, zorder=4)
            draw_fet(ax, gx, y_n, "nfet", fet_lbl, label_dy=-0.76, sx=sx, fontsize=7.0)
            draw_polycontact(ax, gx, -1.05, sx=sx)
            draw_net_tag(ax, gx, -1.58, f"in: {glbl}", color=COLORS["poly_contact"])

        # Keeper gates down to c1 / c2 tracks
        ax.plot([col(6), col(6)], [9.8, y_p + 0.65], color=COLORS["poly"], lw=4.2, zorder=4)
        draw_fet(ax, col(6), y_p, "pfet", "Mk1:c1 (3/9)", label_dy=0.66, sx=sx)
        ax.plot([col(12), col(12)], [9.0, y_p + 0.65], color=COLORS["poly"], lw=4.2, zorder=4)
        draw_fet(ax, col(12), y_p, "pfet", "Mk2:c2 (3/9)", label_dy=0.66, sx=sx)

        # Shared clock poly-silicon gates across both rows (carry.cir uses clk for all M1/M4/M8/M9)
        for k, plbl, nlbl in [(8, "M1:clk (4/2)", "M8:clk (10/2)"), (10, "M4:clk (4/2)", "M9:clk (10/2)")]:
            gx = col(k)
            ax.plot([gx, gx], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
            draw_fet(ax, gx, y_p, "pfet", plbl, label_dy=0.66, sx=sx)
            draw_fet(ax, gx, y_n, "nfet", nlbl, label_dy=-0.70, sx=sx)

        # Skewed inverters X1, X2: poly-silicon extends straight under GND to inline bottom pins out: x1, out: x2
        for k, plbl, nlbl, olbl in [
            (18, "X1p (12/2)", "X1n (3/2)", "out: x1"),
            (20, "X2p (12/2)", "X2n (3/2)", "out: x2"),
        ]:
            gx = col(k)
            ax.plot([gx, gx], [-1.05, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
            draw_fet(ax, gx, y_p, "pfet", plbl, label_dy=0.66, sx=sx)
            draw_fet(ax, gx, y_n, "nfet", nlbl, label_dy=-0.76, sx=sx)
            draw_polycontact(ax, gx, -1.05, sx=sx)
            draw_net_tag(ax, gx, -1.58, olbl, color=COLORS["poly_contact"])

        # Horizontal metal-1 channel tracks
        ax.plot([col(6), col(17)], [9.8, 9.8], color=COLORS["m1"], lw=3.4, zorder=5)
        draw_polycontact(ax, col(6), 9.8, sx=sx)
        draw_net_tag(ax, col(11.5), 10.12, "c1 (metal-1)")

        ax.plot([col(12), col(21)], [9.0, 9.0], color=COLORS["m1"], lw=3.4, zorder=5)
        draw_polycontact(ax, col(12), 9.0, sx=sx)
        draw_net_tag(ax, col(15.5), 9.32, "c2 (metal-1)")

        ax.plot([col(5), col(18)], [8.2, 8.2], color=COLORS["m1"], lw=3.4, zorder=5)
        draw_polycontact(ax, col(18), 8.2, sx=sx)
        draw_net_tag(ax, col(14.0), 8.52, "x1 (metal-1)")

        ax.plot([col(11), col(20)], [7.4, 7.4], color=COLORS["m1"], lw=3.4, zorder=5)
        draw_polycontact(ax, col(20), 7.4, sx=sx)
        draw_net_tag(ax, col(16.2), 7.72, "x2 (metal-1)")

        ax.plot([0.0, col(10)], [6.4, 6.4], color=COLORS["m1"], lw=3.4, zorder=5)
        draw_polycontact(ax, col(8), 6.4, sx=sx)
        draw_polycontact(ax, col(10), 6.4, sx=sx)
        draw_net_tag(ax, 0.0, 6.4, "in: clk", ha="left")

        ax.plot([col(1), col(11)], [5.4, 5.4], color=COLORS["m1"], lw=3.4, zorder=5)
        draw_net_tag(ax, col(3.2), 5.72, "z1 (metal-1)")

        # Diffusion straps (direct metal-1 wherever unobstructed; inline metal-2 only at crossovers)
        # z1 (col 1, 7, 11) -> 5.4: bottommost track -> direct metal-1 (zero crossings!)
        for k in [1, 7, 11]:
            draw_m1_diff_drop(ax, col(k), y_n, 5.4, sx=sx)
            draw_diff_badge(ax, col(k), y_n, "z1", dy=0.52)

        draw_diff_badge(ax, col(3), y_n, "y1 (no contact)", dy=0.52)

        # x1 on NMOS: col(5) crosses clk & z1; col(15) crosses x2 (7.4) -> inline metal-2 bridges
        draw_m2_diff_bridge(ax, col(5), y_n, y_n + 1.05, 8.2, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(5), y_n, "x1", dy=0.52)
        draw_m2_diff_bridge(ax, col(15), y_n, y_n + 1.05, 8.2, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(15), y_n, "x1", dy=0.52)

        # gnd on NMOS: col(9) & col(19) -> direct metal-1 straight to GND (0.0)
        draw_m1_diff_drop(ax, col(9), y_n, 0.0, sx=sx)
        draw_diff_badge(ax, col(9), y_n, "gnd", dy=0.52)

        # x2 on NMOS: col(13) -> 7.4: z1/clk end at col(11/10) -> direct metal-1!
        draw_m1_diff_drop(ax, col(13), y_n, 7.4, sx=sx)
        draw_diff_badge(ax, col(13), y_n, "x2", dy=0.52)

        # vdd on PMOS: col(5, 9, 13, 19) -> direct metal-1 straight to VDD (13.9)
        for k in [5, 9, 13]:
            draw_m1_diff_drop(ax, col(k), y_p, 13.9, sx=sx)
            draw_diff_badge(ax, col(k), y_p, "vdd", dy=-0.52)

        # x1, x2 on PMOS: col(7) crosses c1; col(11) crosses c1 & x1 -> inline metal-2 bridges
        draw_m2_diff_bridge(ax, col(7), y_p, y_p - 0.95, 8.2, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(7), y_p, "x1", dy=0.52)
        draw_m2_diff_bridge(ax, col(11), y_p, y_p - 0.95, 7.4, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(11), y_p, "x2", dy=0.52)

        # X1/X2 straps: c1 (col 17) crosses c2/x1/x2 -> direct M1 to 9.8, then inline M2 through to out: c1
        draw_m1_diff_drop(ax, col(17), y_p, 9.8, sx=sx)
        draw_m2contact(ax, col(17), 9.8, sx=sx)
        ax.plot([col(17), col(17)], [4.05, 9.8], color=COLORS["m2"], lw=3.2, zorder=6)
        draw_m2contact(ax, col(17), 4.05, sx=sx)
        ax.plot([col(17), col(17)], [1.95, 4.05], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_diff_contact(ax, col(17), y_n, sx=sx)
        draw_m2contact(ax, col(17), 1.95, sx=sx)
        ax.plot([col(17), col(17)], [-1.05, 1.95], color=COLORS["m2"], lw=3.2, zorder=6)
        draw_diff_badge(ax, col(17), y_p, "c1", dy=0.52)
        draw_net_tag(ax, col(17), -1.58, "out: c1", color=COLORS["m2"])

        draw_m1_diff_drop(ax, col(19), y_p, 13.9, sx=sx)
        draw_m1_diff_drop(ax, col(19), y_n, 0.0, sx=sx)
        draw_diff_badge(ax, col(19), y_p, "vdd", dy=-0.52)
        draw_diff_badge(ax, col(19), y_n, "gnd", dy=0.52)

        # c2 (col 21): NOTHING horizontal crosses col(21) between y_p and y_n -> direct metal-1 all the way!
        # Only crosses GND (0.0) in metal-2 down to out: c2
        draw_m1_diff_drop(ax, col(21), y_p, 1.95, sx=sx)
        draw_diff_contact(ax, col(21), y_n, sx=sx)
        draw_m2contact(ax, col(21), 1.95, sx=sx)
        ax.plot([col(21), col(21)], [-1.05, 1.95], color=COLORS["m2"], lw=3.2, zorder=6)
        draw_diff_badge(ax, col(21), y_p, "c2", dy=0.52)
        draw_net_tag(ax, col(21), -1.58, "out: c2", color=COLORS["m2"])

        draw_tap(ax, col(23.1), 13.9, "nsc", sx=sx)
        ax.text(col(23.0), 13.25, "nsubstratencontact", ha="center", fontsize=6.3, color="#166534", fontweight="bold")
        draw_tap(ax, col(23.1), 0.0, "psc", sx=sx)
        ax.text(col(23.0), 0.65, "psubstratepcontact", ha="center", fontsize=6.3, color="#78350F", fontweight="bold")

    make_figure(
        "3. Carry Block — Gate 1: C1, C2 (carry.cir)",
        "Footed MODL Domino Stage (7T n-MOSFET + 4T p-MOSFET Precharge/Keepers + Skewed Inverters X1, X2 = 15T) | Core NMOS: 1 Continuous Strip (0 Breaks)",
        p_graph, n_graph, draw_stick,
        "Direct metal-1 for VDD, GND, z1(all), x2(NMOS), c2(P-N); poly-silicon runs straight under GND to bottom polycontact pins; inline metal-2 only at crossovers.",
        "03_carry_gate1_c1c2.png",
        figsize=(17.5, 11.2)
    )


# ==============================================================================
# 4. CARRY GATE 2 (carry.cir: C3, C4 Domino Stage - 19T, Min 1 Break in 11T NMOS)
# ==============================================================================
def build_carry_gate2():
    p_nodes = {"vdd": (5.0, 1.45), "x3": (2.2, 3.35), "x4": (7.8, 3.35), "c3": (0.7, 0.6), "c4": (9.3, 0.6)}
    p_edges = [
        ("vdd", "x3", "Mk3:c3 (3/9)", -0.28, "P1"),
        ("x3", "vdd", "M10:clk (7/2)", -0.28, "P2"),
        ("vdd", "x4", "M22:clk (7/2)", -0.28, "P3"),
        ("x4", "vdd", "Mk4:c4 (3/9)", -0.28, "P4"),
        ("vdd", "c3", "X3p:x3 (12/2)", 0.0, "S3"),
        ("vdd", "c4", "X4p:x4 (12/2)", 0.0, "S4"),
    ]
    n_nodes = {
        "y3_3": (0.0, 1.8), "y3_2": (1.6, 3.45), "z2": (4.6, 0.65),
        "gnd": (4.6, 3.60), "y3_1": (7.3, 2.25), "x3": (9.6, 3.45), "x4": (9.7, 0.75)
    }
    n_edges = [
        ("z2", "y3_3", "c0 (14)", -0.16, "A1", 0.50),
        ("y3_3", "y3_2", "p0 (14)", -0.15, "A2", 0.50),
        ("y3_2", "z2", "g0 (7)", 0.15, "A3", 0.52),
        ("z2", "gnd", "clk (14)", -0.34, "A4", 0.45),
        ("gnd", "z2", "clk (14)", -0.34, "A5", 0.40),
        ("z2", "y3_1", "g1 (5)", 0.18, "A6", 0.55),
        ("y3_2", "y3_1", "p1 (14)", -0.26, "B1", 0.65),
        ("y3_1", "x3", "p2 (14)", -0.20, "B2", 0.50),
        ("x3", "z2", "g2 (4)", 0.14, "B3", 0.42),
        ("z2", "x4", "g3 (3)", 0.12, "B4", 0.50),
        ("x4", "x3", "p3 (14)", 0.0, "B5", 0.50),
    ]
    p_graph = ("Pull-Up Network (p-MOSFET) — Precharge+Keepers (1 strip) + X3/X4 Inv", p_nodes, p_edges, {"c3", "c4"},
               "Core (0 brk): vdd—c3—x3—clk—vdd—clk—x4—c4—vdd | Inv: c3—x3—vdd—x4—c4")
    n_graph = ("Pull-Down Network (n-MOSFET, 11T) — 4 Odd Vertices {z2, y3_2, y3_1, x3} => Min 2 Strips", n_nodes, n_edges, {"z2", "y3_2", "y3_1", "x3"},
               "Strip A (6T): z2—c0—y3_3—p0—y3_2—g0—z2—clk—gnd—clk—z2—g1—y3_1 | Strip B (5T): y3_2—p1—y3_1—p2—x3—g2—z2—g3—x4—p3—x3")

    def draw_stick(ax):
        u = 1.5
        col = lambda k: k * u
        xmax = col(35.0)
        sx = setup_stick_canvas(ax, -0.6, xmax, -2.0, 16.8, (0.3, 11.8, xmax - 1.0, 4.3), 15.5, 0.0, (-0.1, xmax - 0.4), (-0.1, xmax - 0.4))
        y_p, y_n = 13.2, 3.0

        ax.plot([col(4.75), col(13.45)], [y_p, y_p], color=COLORS["pdiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([col(26.75), col(31.65)], [y_p, y_p], color=COLORS["pdiff"], lw=10.5, solid_capstyle="butt", zorder=3)
        ax.text(col(29.0), 16.2, "Skewed Inverters X3, X4 (inv_sk: Wp=12/2, Wn=3/2)", ha="center", fontsize=7.6, fontweight="bold", color="#7C2D12")

        ax.plot([col(0.85), col(13.45)], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([col(14.75), col(25.45)], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([col(26.75), col(31.65)], [y_n, y_n], color=COLORS["ndiff"], lw=6.0, solid_capstyle="butt", zorder=3)
        ax.text(col(14.1), y_n + 0.3, "break\n(min)", ha="center", va="bottom", fontsize=6.8, color="#6B7280", style="italic")

        # Eval n-MOSFET gates: poly-silicon passes straight under GND -> inline polycontact below GND
        eval_gates = [
            (2, "c0", "M17 (14)"), (4, "p0", "M16 (14)"), (6, "g0", "M18 (7)"),
            (12, "g1", "M19 (5)"), (16, "p1", "M15 (14)"), (18, "p2", "M14 (14)"),
            (20, "g2", "M20 (4)"), (22, "g3", "M31 (3)"), (24, "p3", "M23 (14)")
        ]
        for k, glbl, flbl in eval_gates:
            gx = col(k)
            ax.plot([gx, gx], [-1.05, y_n + 0.45], color=COLORS["poly"], lw=3.5, zorder=4)
            draw_fet(ax, gx, y_n, "nfet", flbl, label_dy=-0.76, sx=sx, fontsize=6.6)
            draw_polycontact(ax, gx, -1.05, sx=sx)
            draw_net_tag(ax, gx, -1.58, f"in:{glbl}", color=COLORS["poly_contact"])

        ax.plot([col(6), col(6)], [11.4, y_p + 0.65], color=COLORS["poly"], lw=4.2, zorder=4)
        draw_fet(ax, col(6), y_p, "pfet", "Mk3:c3 (3/9)", label_dy=0.66, sx=sx, fontsize=6.8)
        ax.plot([col(12), col(12)], [10.6, y_p + 0.65], color=COLORS["poly"], lw=4.2, zorder=4)
        draw_fet(ax, col(12), y_p, "pfet", "Mk4:c4 (3/9)", label_dy=0.66, sx=sx, fontsize=6.8)

        for k, plbl, nlbl in [(8, "M10:clk (7/2)", "M32:clk (14)"), (10, "M22:clk (7/2)", "M33:clk (14)")]:
            gx = col(k)
            ax.plot([gx, gx], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
            draw_fet(ax, gx, y_p, "pfet", plbl, label_dy=0.66, sx=sx, fontsize=6.8)
            draw_fet(ax, gx, y_n, "nfet", nlbl, label_dy=-0.70, sx=sx, fontsize=6.6)

        # X3 (poly goes straight down across GND -> polycontact out: x3), X4 (terminates cleanly at 9.8)
        ax.plot([col(28), col(28)], [-1.05, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, col(28), y_p, "pfet", "X3p (12/2)", label_dy=0.66, sx=sx, fontsize=6.8)
        draw_fet(ax, col(28), y_n, "nfet", "X3n (3/2)", label_dy=-0.76, sx=sx, fontsize=6.8)
        draw_polycontact(ax, col(28), -1.05, sx=sx)
        draw_net_tag(ax, col(28), -1.58, "out: x3", color=COLORS["poly_contact"])

        ax.plot([col(30), col(30)], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, col(30), y_p, "pfet", "X4p (12/2)", label_dy=0.66, sx=sx, fontsize=6.8)
        draw_fet(ax, col(30), y_n, "nfet", "X4n (3/2)", label_dy=-0.76, sx=sx, fontsize=6.8)

        # Horizontal metal-1 channel tracks (put x4 at 9.8 and x3 at 9.0 so col(25) connects straight to x3!)
        ax.plot([col(6), col(27)], [11.4, 11.4], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_polycontact(ax, col(6), 11.4, sx=sx)
        draw_net_tag(ax, col(17.5), 11.72, "c3 (metal-1)")

        ax.plot([col(12), col(31)], [10.6, 10.6], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_polycontact(ax, col(12), 10.6, sx=sx)
        draw_net_tag(ax, col(21.5), 10.92, "c4 (metal-1)")

        ax.plot([col(11), col(30)], [9.8, 9.8], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_polycontact(ax, col(30), 9.8, sx=sx)
        draw_net_tag(ax, col(26.2), 10.12, "x4 (metal-1)")

        ax.plot([col(7), col(28)], [9.0, 9.0], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_polycontact(ax, col(28), 9.0, sx=sx)
        draw_net_tag(ax, col(21.5), 9.32, "x3 (metal-1)")

        ax.plot([0.0, col(10)], [8.2, 8.2], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_polycontact(ax, col(8), 8.2, sx=sx)
        draw_polycontact(ax, col(10), 8.2, sx=sx)
        draw_net_tag(ax, 0.0, 8.2, "in: clk", ha="left")

        ax.plot([col(13), col(17)], [7.4, 7.4], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_net_tag(ax, col(15.0), 7.72, "y3_1 (metal-1)")

        ax.plot([col(5), col(15)], [6.4, 6.4], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_net_tag(ax, col(10.0), 6.72, "y3_2 (metal-1)")

        ax.plot([col(1), col(21)], [5.4, 5.4], color=COLORS["m1"], lw=3.3, zorder=5)
        draw_net_tag(ax, col(3.2), 5.72, "z2 (metal-1)")

        # Diffusion straps: z2 (5.4) is bottommost -> all 4 columns (1, 7, 11, 21) use direct metal-1!
        for k in [1, 7, 11, 21]:
            draw_m1_diff_drop(ax, col(k), y_n, 5.4, sx=sx)
            draw_diff_badge(ax, col(k), y_n, "z2", dy=0.52)

        draw_diff_badge(ax, col(3), y_n, "y3_3 (no cont.)", dy=0.52)

        # y3_2 (col 5, 15) -> crosses z2 (5.4) -> inline metal-2
        for k in [5, 15]:
            draw_m2_diff_bridge(ax, col(k), y_n, y_n + 1.05, 6.4, sx=sx, via_at_target=True)
            draw_diff_badge(ax, col(k), y_n, "y3_2", dy=0.52)

        draw_m1_diff_drop(ax, col(9), y_n, 0.0, sx=sx)
        draw_diff_badge(ax, col(9), y_n, "gnd", dy=0.52)

        # y3_1 (col 13, 17) -> crosses z2 / y3_2 -> inline metal-2
        for k in [13, 17]:
            draw_m2_diff_bridge(ax, col(k), y_n, y_n + 1.05, 7.4, sx=sx, via_at_target=True)
            draw_diff_badge(ax, col(k), y_n, "y3_1", dy=0.52)

        # x3 on NMOS: col(19) crosses z2 (5.4) -> inline metal-2; col(25) crosses NOTHING (all lower tracks stop <= 21) -> direct metal-1!
        draw_m2_diff_bridge(ax, col(19), y_n, y_n + 1.05, 9.0, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(19), y_n, "x3", dy=0.52)
        draw_m1_diff_drop(ax, col(25), y_n, 9.0, sx=sx)
        draw_diff_badge(ax, col(25), y_n, "x3", dy=0.52)

        # x4 on NMOS (col 23) crosses x3 (9.0) -> inline metal-2
        draw_m2_diff_bridge(ax, col(23), y_n, y_n + 1.05, 9.8, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(23), y_n, "x4", dy=0.52)

        # x3, x4 on PMOS: col(7) crosses c3/c4/x4; col(11) crosses c3/c4 -> inline metal-2
        draw_m2_diff_bridge(ax, col(7), y_p, y_p - 0.95, 9.0, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(7), y_p, "x3", dy=0.52)
        draw_m2_diff_bridge(ax, col(11), y_p, y_p - 0.95, 9.8, sx=sx, via_at_target=True)
        draw_diff_badge(ax, col(11), y_p, "x4", dy=0.52)

        for k in [5, 9, 13]:
            draw_m1_diff_drop(ax, col(k), y_p, 15.5, sx=sx)
            draw_diff_badge(ax, col(k), y_p, "vdd", dy=-0.52)

        # X3/X4 straps: c3 (col 27) direct M1 to 11.4, inline M2 across c4/x4/x3 down to ndcontact & out: c3
        draw_m1_diff_drop(ax, col(27), y_p, 11.4, sx=sx)
        draw_m2contact(ax, col(27), 11.4, sx=sx)
        ax.plot([col(27), col(27)], [4.05, 11.4], color=COLORS["m2"], lw=3.2, zorder=6)
        draw_m2contact(ax, col(27), 4.05, sx=sx)
        ax.plot([col(27), col(27)], [1.95, 4.05], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_diff_contact(ax, col(27), y_n, sx=sx)
        draw_m2contact(ax, col(27), 1.95, sx=sx)
        ax.plot([col(27), col(27)], [-1.05, 1.95], color=COLORS["m2"], lw=3.2, zorder=6)
        draw_diff_badge(ax, col(27), y_p, "c3", dy=0.52)
        draw_net_tag(ax, col(27), -1.58, "out: c3", color=COLORS["m2"])

        draw_m1_diff_drop(ax, col(29), y_p, 15.5, sx=sx)
        draw_m1_diff_drop(ax, col(29), y_n, 0.0, sx=sx)
        draw_diff_badge(ax, col(29), y_p, "vdd", dy=-0.52)
        draw_diff_badge(ax, col(29), y_n, "gnd", dy=0.52)

        # c4 (col 31): zero channel tracks cross col(31) -> direct metal-1 from y_p through 10.6 down to y_n, then inline M2 across GND to out: c4
        draw_m1_diff_drop(ax, col(31), y_p, 1.95, sx=sx)
        draw_diff_contact(ax, col(31), y_n, sx=sx)
        draw_m2contact(ax, col(31), 1.95, sx=sx)
        ax.plot([col(31), col(31)], [-1.05, 1.95], color=COLORS["m2"], lw=3.2, zorder=6)
        draw_diff_badge(ax, col(31), y_p, "c4", dy=0.52)
        draw_net_tag(ax, col(31), -1.58, "out: c4", color=COLORS["m2"])

        draw_tap(ax, col(33.6), 15.5, "nsc", sx=sx)
        ax.text(col(33.4), 14.85, "nsubstratencontact", ha="center", fontsize=6.1, color="#166534", fontweight="bold")
        draw_tap(ax, col(33.6), 0.0, "psc", sx=sx)
        ax.text(col(33.4), 0.65, "psubstratepcontact", ha="center", fontsize=6.1, color="#78350F", fontweight="bold")

    make_figure(
        "4. Carry Block — Gate 2: C3, C4 (carry.cir)",
        "Footed MODL Domino Stage (11T n-MOSFET + 4T p-MOSFET Precharge/Keepers + Skewed Inverters X3, X4 = 19T) | Min 1 Break in 11T NMOS",
        p_graph, n_graph, draw_stick,
        "Direct metal-1 for VDD, GND, z2(all 4), M23(x3), c4(P-N); eval & x3 poly-silicon pass straight under GND to bottom polycontact pins (0 shifts).",
        "04_carry_gate2_c3c4.png",
        figsize=(19.5, 11.4)
    )


# ==============================================================================
# 5. PROPAGATE BLOCK (xor.cir: 8T Buffered Pass-Gate XNOR + Output Inv)
# ==============================================================================
def build_propagate():
    p_nodes = {
        "vdd": (1.6, 3.15), "b_": (3.6, 1.15), "a": (5.8, 3.15),
        "xn": (6.4, 1.15), "out": (9.4, 3.15),
    }
    p_edges = [
        ("vdd", "b_", "X1p:b (3/2)", 0.0, "P1", 0.50),
        ("b_", "xn", "M4:a (3/2)", 0.0, "P2", 0.50),
        ("xn", "a", "M3:b_ (3/2)", 0.0, "P3", 0.52),
        ("vdd", "out", "X2p:xn (7/2)", -0.26, "P4", 0.65),
    ]
    n_nodes = {
        "gnd": (1.5, 3.15), "b_": (1.5, 1.10),
        "a": (4.2, 3.15), "xn": (5.8, 1.15), "b": (7.4, 3.15),
        "out": (9.5, 1.35),
    }
    n_edges = [
        ("gnd", "b_", "X1n:b (3/2)", 0.0, "1", 0.50),
        ("a", "xn", "M1:b (3/2)", 0.0, "2", 0.52),
        ("xn", "b", "M2:a (3/2)", 0.0, "3", 0.52),
        ("gnd", "out", "X2n:xn (4/2)", -0.30, "4", 0.72),
    ]
    p_graph = ("Pull-Up Network (p-MOSFET) — X1/X2 Inverters + Pass-Gate XNOR (8T)", p_nodes, p_edges, {"a", "out"},
               "X1: vdd—(b)—b_ (3/2) | XNOR: a—(b_)—xn—(a)—b_ (3/2) | X2: vdd—(xn)—out (7/2)")
    n_graph = ("Pull-Down Network (n-MOSFET) — X1/X2 Inverters + Pass-Gate XNOR (8T)", n_nodes, n_edges, {"b_", "a", "b", "out"},
               "X1: gnd—(b)—b_ (3/2) | XNOR: a—(b)—xn—(a)—b (3/2) | X2: gnd—(xn)—out (4/2)")

    def draw_stick(ax):
        sx = setup_stick_canvas(ax, -0.6, 18.6, -1.0, 12.6, (0.2, 7.6, 17.6, 4.3), 11.3, 0.0, (-0.1, 18.2), (-0.1, 18.2))
        y_p, y_n = 9.0, 1.8

        ax.plot([1.1, 4.9], [y_p, y_p], color=COLORS["pdiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([6.1, 11.9], [y_p, y_p], color=COLORS["pdiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([13.1, 16.5], [y_p, y_p], color=COLORS["pdiff"], lw=8.5, solid_capstyle="butt", zorder=3)

        ax.plot([1.1, 4.9], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([6.1, 11.9], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)
        ax.plot([13.1, 16.5], [y_n, y_n], color=COLORS["ndiff"], lw=7.5, solid_capstyle="butt", zorder=3)

        ax.plot([3.0, 3.0], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 3.0, y_p, "pfet", "X1p:b (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 3.0, y_n, "nfet", "X1n:b (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([7.5, 7.5], [5.8, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 7.5, y_p, "pfet", "M3:b_ (3/2)", label_dy=0.64, sx=sx)
        ax.plot([7.5, 7.5], [y_n - 0.65, 6.8], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 7.5, y_n, "nfet", "M1:b (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([10.5, 10.5], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 10.5, y_p, "pfet", "M4:a (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 10.5, y_n, "nfet", "M2:a (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([14.8, 14.8], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 14.8, y_p, "pfet", "X2p:xn (7/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 14.8, y_n, "nfet", "X2n:xn (4/2)", label_dy=-0.64, sx=sx)

        ax.plot([0.0, 11.6], [6.8, 6.8], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 3.0, 6.8, sx=sx)
        draw_polycontact(ax, 7.5, 6.8, sx=sx)
        draw_net_tag(ax, -0.05, 6.8, "in: b")

        ax.plot([4.5, 11.6], [5.8, 5.8], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 7.5, 5.8, sx=sx)
        draw_net_tag(ax, 5.8, 6.15, "b_ (metal-1)")

        ax.plot([0.0, 10.5], [4.6, 4.6], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 10.5, 4.6, sx=sx)
        draw_net_tag(ax, -0.05, 4.6, "in: a")

        ax.plot([9.0, 14.8], [3.5, 3.5], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, 14.8, 3.5, sx=sx)
        draw_net_tag(ax, 12.6, 3.85, "xn (metal-1)")

        draw_m1_diff_drop(ax, 1.5, y_p, 11.3, sx=sx)
        draw_diff_badge(ax, 1.5, y_p, "vdd", dy=-0.52)
        draw_m1_diff_drop(ax, 1.5, y_n, 0.0, sx=sx)
        draw_diff_badge(ax, 1.5, y_n, "gnd", dy=0.52)

        draw_m2_diff_bridge(ax, 4.5, y_p, y_p - 1.05, 5.8, sx=sx, via_at_target=True)
        draw_m2_diff_bridge(ax, 4.5, y_n, y_n + 1.05, 5.8, sx=sx, via_at_target=False)
        draw_diff_badge(ax, 4.5, y_p, "b_", dy=0.52)
        draw_diff_badge(ax, 4.5, y_n, "b_", dy=-0.52)

        draw_m1_diff_drop(ax, 6.4, y_n, 4.6, sx=sx)
        draw_m2_diff_bridge(ax, 6.4, y_p, y_p - 1.05, 4.6, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 6.4, y_p, "a", dy=0.52)
        draw_diff_badge(ax, 6.4, y_n, "a", dy=-0.52)

        draw_m1_diff_drop(ax, 9.0, y_n, 3.5, sx=sx)
        draw_m2_diff_bridge(ax, 9.0, y_p, y_p - 1.05, 3.5, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 9.0, y_p, "xn", dy=0.52)
        draw_diff_badge(ax, 9.0, y_n, "xn", dy=-0.52)

        draw_m2_diff_bridge(ax, 11.6, y_p, y_p - 1.05, 5.8, sx=sx, via_at_target=True)
        draw_m2_diff_bridge(ax, 11.6, y_n, y_n + 1.05, 6.8, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 11.6, y_p, "b_", dy=0.52)
        draw_diff_badge(ax, 11.6, y_n, "b", dy=-0.52)

        draw_m1_diff_drop(ax, 13.5, y_p, 11.3, sx=sx)
        draw_diff_badge(ax, 13.5, y_p, "vdd", dy=-0.52)
        draw_m1_diff_drop(ax, 13.5, y_n, 0.0, sx=sx)
        draw_diff_badge(ax, 13.5, y_n, "gnd", dy=0.52)

        draw_m1_diff_drop(ax, 16.1, y_p, y_n, sx=sx)
        draw_diff_contact(ax, 16.1, y_n, sx=sx)
        ax.plot([16.1, 17.9], [3.5, 3.5], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_diff_badge(ax, 16.1, y_p, "out", dy=0.52)
        draw_diff_badge(ax, 16.1, y_n, "out", dy=-0.52)
        draw_net_tag(ax, 17.95, 3.5, "out (Pi)")

        draw_tap(ax, 17.2, 11.3, "nsc", sx=sx)
        ax.text(17.1, 10.7, "nsubstratencontact", ha="center", fontsize=6.4, color="#166534", fontweight="bold")
        draw_tap(ax, 17.2, 0.0, "psc", sx=sx)
        ax.text(17.1, 0.6, "psubstratepcontact", ha="center", fontsize=6.4, color="#78350F", fontweight="bold")

    make_figure(
        "5. Propagate Block (xor.cir: 8T Buffered Pass-Gate XOR)",
        "8T Buffered XOR (Inverter X1 on b + 4T Pass-Gate XNOR + Restoring Output Inverter X2: 4/2 n, 7/2 p)",
        p_graph, n_graph, draw_stick,
        "Restoring inverter X2 isolates inputs from CARRY interconnect and guarantees full rail-to-rail drive onto dynamic carry stacks.",
        "05_propagate_xor.png",
        figsize=(16.8, 10.2)
    )


# ==============================================================================
# 6. D FLIP-FLOP (dff.cir: Dynamic TG Master-Slave, 8T, Min 1 Break)
# ==============================================================================
def build_dff():
    p_nodes = {"d": (0.4, 2.2), "m": (2.5, 2.2), "q_": (4.3, 3.1), "qm": (6.1, 1.3), "vdd": (8.0, 3.1), "out": (9.7, 1.3)}
    p_edges = [
        ("d", "m", "M1:clk", 0.0, "P1"),
        ("q_", "qm", "M3:clk_", 0.0, "P2"),
        ("qm", "vdd", "X1p:m", 0.0, "P3"),
        ("vdd", "out", "X2p:q_", 0.0, "P4"),
    ]
    n_nodes = {"d": (0.4, 2.2), "m": (2.5, 2.2), "q_": (4.3, 3.1), "qm": (6.1, 1.3), "gnd": (8.0, 3.1), "out": (9.7, 1.3)}
    n_edges = [
        ("d", "m", "M2:clk_", 0.0, "N1"),
        ("q_", "qm", "M4:clk", 0.0, "N2"),
        ("qm", "gnd", "X1n:m", 0.0, "N3"),
        ("gnd", "out", "X2n:q_", 0.0, "N4"),
    ]
    p_graph = ("Pull-Up Network (p-MOSFET) — 2 Disjoint Components (Min 1 Break)", p_nodes, p_edges, {"d", "m", "q_", "out"},
               "Strip 1: d—(clk)—m (3/2) | [break] | Strip 2: q_—(clk_,3/2)—qm—(m,3/2)—vdd—(q_,4/2)—out")
    n_graph = ("Pull-Down Network (n-MOSFET) — 2 Disjoint Components (Min 1 Break)", n_nodes, n_edges, {"d", "m", "q_", "out"},
               "Strip 1: d—(clk_)—m (3/2) | [break] | Strip 2: q_—(clk,3/2)—qm—(m,3/2)—gnd—(q_,3/2)—out")

    def draw_stick(ax):
        xmax = 19.2
        sx = setup_stick_canvas(ax, -1.6, xmax, -1.0, 13.0, (0.3, 8.2, xmax - 1.1, 4.3), 11.9, 0.0, (-0.5, xmax - 0.5), (-0.5, xmax - 0.5))
        y_p, y_n = 9.6, 1.8

        for yrow, col, lw in [(y_p, COLORS["pdiff"], 7.5), (y_n, COLORS["ndiff"], 7.5)]:
            ax.plot([1.1, 4.9], [yrow, yrow], color=col, lw=lw, solid_capstyle="butt", zorder=3)
            ax.plot([6.8, 16.6], [yrow, yrow], color=col, lw=lw, solid_capstyle="butt", zorder=3)
        ax.text(5.85, y_p + 0.52, "break", ha="center", fontsize=6.8, color="#6B7280", style="italic")
        ax.text(5.85, y_n - 0.62, "break", ha="center", fontsize=6.8, color="#6B7280", style="italic")

        # Gates at 3.0 (M1/M2), 8.7 (M3/M4), 11.7 (X1), 14.7 (X2)
        ax.plot([3.0, 3.0], [7.4, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        ax.plot([3.0, 3.0], [y_n - 0.65, 6.6], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 3.0, y_p, "pfet", "M1:clk (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 3.0, y_n, "nfet", "M2:clk_ (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([8.7, 8.7], [6.6, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        ax.plot([8.7, 8.7], [y_n - 0.65, 5.8], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 8.7, y_p, "pfet", "M3:clk_ (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 8.7, y_n, "nfet", "M4:clk (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([11.7, 11.7], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 11.7, y_p, "pfet", "X1p:m (3/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 11.7, y_n, "nfet", "X1n:m (3/2)", label_dy=-0.64, sx=sx)

        ax.plot([14.7, 14.7], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.6, zorder=4)
        draw_fet(ax, 14.7, y_p, "pfet", "X2p:q_ (4/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, 14.7, y_n, "nfet", "X2n:q_ (3/2)", label_dy=-0.64, sx=sx)

        # Horizontal metal-1 tracks
        ax.plot([-0.4, 3.0], [7.4, 7.4], color=COLORS["m1"], lw=3.5, solid_capstyle="butt", zorder=5)
        draw_polycontact(ax, 3.0, 7.4, sx=sx)
        draw_net_tag(ax, -0.58, 7.4, "in: clk", ha="right")

        ax.plot([-0.4, 8.7], [6.6, 6.6], color=COLORS["m1"], lw=3.5, solid_capstyle="butt", zorder=5)
        draw_polycontact(ax, 3.0, 6.6, sx=sx)
        draw_polycontact(ax, 8.7, 6.6, sx=sx)
        draw_net_tag(ax, -0.58, 6.6, "in: clk_", ha="right")

        ax.plot([0.4, 8.7], [5.8, 5.8], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_polycontact(ax, 8.7, 5.8, sx=sx)
        draw_net_tag(ax, 6.5, 6.12, "clk (metal-1)")

        ax.plot([4.5, 11.7], [4.8, 4.8], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_polycontact(ax, 11.7, 4.8, sx=sx)
        draw_net_tag(ax, 6.5, 5.12, "m (metal-1)")

        ax.plot([7.2, 14.7], [3.9, 3.9], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_polycontact(ax, 14.7, 3.9, sx=sx)
        draw_net_tag(ax, 13.0, 4.24, "q_ (metal-1)")

        ax.plot([0.4, 0.4], [5.8, 7.4], color=COLORS["m2"], lw=3.5, zorder=6)
        draw_m2contact(ax, 0.4, 7.4, sx=sx)
        draw_m2contact(ax, 0.4, 5.8, sx=sx)

        # d (x=1.5): NMOS -> in: d (2.9) crosses NOTHING (direct M1); PMOS crosses clk/clk_ -> inline metal-2!
        draw_m1_diff_drop(ax, 1.5, y_n, 2.9, sx=sx)
        draw_m2_diff_bridge(ax, 1.5, y_p, y_p - 1.05, 2.9, sx=sx, via_at_target=True)
        ax.plot([-0.4, 1.5], [2.9, 2.9], color=COLORS["m1"], lw=3.5, solid_capstyle="butt", zorder=5)
        draw_diff_badge(ax, 1.5, y_p, "d", dy=0.52)
        draw_diff_badge(ax, 1.5, y_n, "d", dy=-0.52)
        draw_net_tag(ax, -0.58, 2.9, "in: d", ha="right")

        # m (x=4.5): NMOS -> 4.8 crosses NOTHING (direct M1); PMOS crosses clk_/clk -> inline metal-2!
        draw_m1_diff_drop(ax, 4.5, y_n, 4.8, sx=sx)
        draw_m2_diff_bridge(ax, 4.5, y_p, y_p - 1.05, 4.8, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 4.5, y_p, "m", dy=0.52)
        draw_diff_badge(ax, 4.5, y_n, "m", dy=-0.52)

        # q_ (x=7.2): NMOS -> 3.9 crosses NOTHING (direct M1); PMOS crosses clk_/clk/m -> inline metal-2!
        draw_m1_diff_drop(ax, 7.2, y_n, 3.9, sx=sx)
        draw_m2_diff_bridge(ax, 7.2, y_p, y_p - 1.05, 3.9, sx=sx, via_at_target=True)
        draw_diff_badge(ax, 7.2, y_p, "q_", dy=0.52)
        draw_diff_badge(ax, 7.2, y_n, "q_", dy=-0.52)

        # qm (x=10.2): crosses m (4.8) & q_ (3.9) -> inline vertical metal-2 bridge connecting M3/X1p to M4/X1n
        draw_m2_diff_bridge(ax, 10.2, y_p, y_p - 1.05, y_n + 1.05, sx=sx, via_at_target=True)
        ax.plot([10.2, 10.2], [y_n, y_n + 1.05], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_diff_contact(ax, 10.2, y_n, sx=sx)
        draw_diff_badge(ax, 10.2, y_p, "qm", dy=0.52)
        draw_diff_badge(ax, 10.2, y_n, "qm", dy=-0.52)

        # vdd / gnd at x=13.2 -> direct metal-1!
        draw_m1_diff_drop(ax, 13.2, y_p, 11.9, sx=sx)
        draw_diff_badge(ax, 13.2, y_p, "vdd", dy=-0.52)
        draw_m1_diff_drop(ax, 13.2, y_n, 0.0, sx=sx)
        draw_diff_badge(ax, 13.2, y_n, "gnd", dy=0.52)

        # out at x=16.2 -> ZERO tracks cross right of X2 -> direct metal-1!
        draw_m1_diff_drop(ax, 16.2, y_p, y_n, sx=sx)
        draw_diff_contact(ax, 16.2, y_n, sx=sx)
        ax.plot([16.2, xmax - 0.8], [3.0, 3.0], color=COLORS["m1"], lw=3.5, zorder=5)
        draw_diff_badge(ax, 16.2, y_p, "out", dy=0.52)
        draw_diff_badge(ax, 16.2, y_n, "out", dy=-0.52)
        draw_net_tag(ax, xmax - 0.75, 3.0, "out: q")

        draw_tap(ax, 17.6, 11.9, "nsc", sx=sx)
        ax.text(17.5, 11.3, "nsubstratencontact", ha="center", fontsize=6.4, color="#166534", fontweight="bold")
        draw_tap(ax, 17.6, 0.0, "psc", sx=sx)
        ax.text(17.5, 0.6, "psubstratepcontact", ha="center", fontsize=6.4, color="#78350F", fontweight="bold")

    make_figure(
        "6. D Flip-Flop (dff.cir: Dynamic TG Master-Slave)",
        "Dynamic Transmission-Gate Master-Slave DFF (8T: TG1 + Inv X1 + TG2 + Inv X2) | 2 Strips per Row (Min 1 Break)",
        p_graph, n_graph, draw_stick,
        "Direct metal-1 for VDD, GND, out: q, and non-crossing NMOS legs (d, m, q_); inline metal-2 only over crossing horizontal tracks.",
        "06_dff_tg_ms.png",
        figsize=(16.5, 10.6)
    )


# ==============================================================================
# 7. CMOS INVERTER (inv.cir / inv_sk) - Reference Cell (2T, 0 breaks)
# ==============================================================================
def build_inverter():
    p_nodes = {"vdd": (1.8, 2.2), "y": (8.2, 2.2)}
    p_edges = [("vdd", "y", "M2:x (Wp/2)", 0.0, "1")]
    n_nodes = {"gnd": (1.8, 2.2), "y": (8.2, 2.2)}
    n_edges = [("gnd", "y", "M1:x (Wn/2)", 0.0, "1")]
    p_graph = ("Pull-Up Network (p-MOSFET) — 1 Edge (0 Breaks)", p_nodes, p_edges, {"vdd", "y"},
               "Euler Path: vdd —(x)— y")
    n_graph = ("Pull-Down Network (n-MOSFET) — 1 Edge (0 Breaks)", n_nodes, n_edges, {"gnd", "y"},
               "Euler Path: gnd —(x)— y")

    def draw_stick(ax):
        sx = setup_stick_canvas(ax, -0.4, 5.8, -1.0, 9.8, (0.65, 5.2, 3.95, 3.9), 8.5, 0.0, (0.40, 4.90), (0.40, 4.90))
        y_p, y_n = 6.6, 1.8
        x_src, x_gate, x_drain, x_tap = 1.60, 2.42, 3.24, 4.05

        ax.plot([1.28, 3.56], [y_p, y_p], color=COLORS["pdiff"], lw=8.0, solid_capstyle="butt", zorder=3)
        ax.plot([1.28, 3.56], [y_n, y_n], color=COLORS["ndiff"], lw=8.0, solid_capstyle="butt", zorder=3)

        ax.plot([x_gate, x_gate], [y_n - 0.65, y_p + 0.65], color=COLORS["poly"], lw=3.8, zorder=4)
        draw_fet(ax, x_gate, y_p, "pfet", "M2: p-MOSFET (Wp/2)", label_dy=0.64, sx=sx)
        draw_fet(ax, x_gate, y_n, "nfet", "M1: n-MOSFET (Wn/2)", label_dy=-0.64, sx=sx)

        ax.plot([0.50, x_gate], [4.2, 4.2], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_polycontact(ax, x_gate, 4.2, sx=sx)
        draw_net_tag(ax, 0.45, 4.2, "in: x")

        # Direct metal-1 everywhere (zero crossings inside a single inverter — matches inv.mag & Slide 21!)
        draw_m1_diff_drop(ax, x_src, y_p, 8.5, sx=sx)
        draw_diff_badge(ax, x_src, y_p, "PMOS Source (vdd)", dy=-0.52)

        draw_m1_diff_drop(ax, x_src, y_n, 0.0, sx=sx)
        draw_diff_badge(ax, x_src, y_n, "NMOS Source (gnd)", dy=0.52)

        draw_m1_diff_drop(ax, x_drain, y_p, y_n, sx=sx)
        draw_diff_contact(ax, x_drain, y_n, sx=sx)
        ax.plot([x_drain, 4.70], [4.2, 4.2], color=COLORS["m1"], lw=3.6, zorder=5)
        draw_diff_badge(ax, x_drain, y_p, "PMOS Drain (y)", dy=0.54)
        draw_diff_badge(ax, x_drain, y_n, "NMOS Drain (y)", dy=-0.54)
        draw_net_tag(ax, 4.75, 4.2, "out: y")

        draw_tap(ax, x_tap, 8.5, "nsc", sx=sx)
        ax.text(x_tap, 7.9, "nsubstratencontact", ha="center", fontsize=6.5, color="#166534", fontweight="bold")
        draw_tap(ax, x_tap, 0.0, "psc", sx=sx)
        ax.text(x_tap, 0.6, "psubstratepcontact", ha="center", fontsize=6.5, color="#78350F", fontweight="bold")

    make_figure(
        "7. CMOS Inverter (inv.cir / inv_sk)",
        "Used for c0 -> x0 (Wn=3, Wp=5), Carry Skewed Buffers inv_sk (Wn=3, Wp=12), and Output Load Inverters (Wn=10, Wp=20)",
        p_graph, n_graph, draw_stick,
        "Zero crossings => zero m2contact/metal-2 transitions: pure metal-1 connects VDD, GND, and PMOS/NMOS Drain (matching inv.mag & Slide 21).",
        "07_inverter.png",
        figsize=(12.0, 9.6)
    )


if __name__ == "__main__":
    build_generate()
    build_sum()
    build_carry_gate1()
    build_carry_gate2()
    build_propagate()
    build_dff()
    build_inverter()
