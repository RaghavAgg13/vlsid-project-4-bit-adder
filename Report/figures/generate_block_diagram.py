import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# Colors for each block type (borderless pastel fills)
DFF_COLOR = "#DBEAFE"
XOR_COLOR = "#E0F2FE"
AND_COLOR = "#DCFCE7"
CARRY_COLOR = "#FEF3C7"
SUM_COLOR = "#FCE7F3"
INV_COLOR = "#F3E8FF"
WIRE_COLOR = "#1E293B"
CLK_COLOR = "#334155"
CLKB_COLOR = "#DC2626"

fig, ax = plt.subplots(figsize=(16, 7.2), dpi=300)
fig.patch.set_facecolor("white")
ax.set_facecolor("white")
ax.set_xlim(0, 16)
ax.set_ylim(0.48, 7.55)
ax.axis("off")

white_bg = dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none")


def draw_box(x, y, w, h, color, z=3):
    # Sharp-cornered filled rectangle with no border
    patch = Rectangle((x, y), w, h, facecolor=color, edgecolor="none", linewidth=0, zorder=z)
    ax.add_patch(patch)


def wire(pts, color=WIRE_COLOR, lw=1.8, arrow=True, dashed=False, halo=False, z=4):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ls = "--" if dashed else "-"

    if halo:
        ax.plot(xs, ys, color="white", lw=lw + 3.4, solid_capstyle="butt", zorder=z - 0.1)

    if arrow:
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, linestyle=ls, zorder=z)
        ax.annotate(
            "", xy=pts[-1], xytext=pts[-2],
            arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                            shrinkA=0, shrinkB=0, mutation_scale=12),
            zorder=z,
        )
    else:
        ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=z)


def bus_tick(x, y, bits="4", dy=0.09):
    ax.plot([x - 0.05, x + 0.05], [y - 0.075, y + 0.075], color=WIRE_COLOR, lw=1.4, zorder=6)
    ax.text(x, y + dy, bits, fontsize=7.2, fontweight="bold", color="black", ha="center", va="bottom", zorder=6)


# ---- Column 1: Input DFFs (9x dff) ----
draw_box(0.90, 5.65, 1.85, 1.25, DFF_COLOR)
ax.text(1.825, 6.58, "Input DFFs (4×)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(1.825, 6.27, "8T TG Master-Slave (dff)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(1.825, 5.95, r"32T / 100$\lambda$   ($A_0..A_3$)", fontsize=7.7, fontweight="bold", color="black", ha="center", zorder=4)

draw_box(0.90, 3.85, 1.85, 1.25, DFF_COLOR)
ax.text(1.825, 4.78, "Input DFFs (4×)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(1.825, 4.47, "8T TG Master-Slave (dff)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(1.825, 4.15, r"32T / 100$\lambda$   ($B_0..B_3$)", fontsize=7.7, fontweight="bold", color="black", ha="center", zorder=4)

draw_box(0.90, 2.25, 1.85, 1.05, DFF_COLOR)
ax.text(1.825, 2.99, "Input DFF (1×)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(1.825, 2.72, "8T TG Master-Slave (dff)", fontsize=7.7, color="black", ha="center", zorder=4)
ax.text(1.825, 2.47, r"8T / 25$\lambda$   ($C_0$)", fontsize=7.7, fontweight="bold", color="black", ha="center", zorder=4)

# ---- Column 2: Propagate (xor), Generate (and), C0 Inverter (X5_1) ----
draw_box(3.62, 5.65, 1.90, 1.25, XOR_COLOR)
ax.text(4.57, 6.58, "Propagate (4× xor)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(4.57, 6.28, r"$P_i = A_i \oplus B_i$  (Pass-Gate XOR)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(4.57, 5.95, r"32T / 116$\lambda$   ($0\lambda$ clk)", fontsize=7.7, fontweight="bold", color="black", ha="center", zorder=4)

draw_box(3.62, 3.85, 1.90, 1.25, AND_COLOR)
ax.text(4.57, 4.78, "Generate (4× and)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(4.57, 4.48, r"$G_i = A_i \cdot B_i$  (Static CMOS)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(4.57, 4.15, r"24T / 76$\lambda$   ($0\lambda$ clk)", fontsize=7.7, fontweight="bold", color="black", ha="center", zorder=4)

draw_box(3.62, 1.38, 1.90, 0.90, INV_COLOR)
ax.text(4.57, 2.02, r"$C_0$ Inverter (X5_1)", fontsize=9.1, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(4.57, 1.74, r"$x_0 = \overline{C_0}$   (Static CMOS)", fontsize=7.7, color="black", ha="center", zorder=4)
ax.text(4.57, 1.50, r"2T / 8$\lambda$   ($3\lambda/5\lambda$)", fontsize=7.5, fontweight="bold", color="black", ha="center", zorder=4)

# ---- Column 3: Domino Carry Block (1x carry) with Tree A & Tree B ----
draw_box(6.45, 3.00, 2.95, 3.55, CARRY_COLOR)
ax.text(7.925, 6.26, "Domino Carry Lookahead (1× carry)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(7.925, 5.99, r"34T / 271$\lambda$  •  Footed MODL/EMODL  •  Keepers", fontsize=7.3, color="black", ha="center", zorder=4)

draw_box(6.59, 4.58, 2.67, 1.18, "white", z=3.5)
ax.text(7.925, 5.50, r"Tree A (MODL): $C_1, C_2$ & $x_1, x_2$", fontsize=8.6, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(7.925, 5.19, r"In: $C_0, P_{0..1}, G_{0..1}$   |   Footers $z_1$ ($10\lambda$)", fontsize=7.5, color="black", ha="center", zorder=4)
ax.text(7.925, 4.86, r"$x_1=\overline{C_1},\ x_2=\overline{C_2}$  $\rightarrow$  HI-skewed INV ($3\lambda/12\lambda$)", fontsize=7.2, color="black", ha="center", zorder=4)

draw_box(6.59, 3.16, 2.67, 1.24, "white", z=3.5)
ax.text(7.925, 4.14, r"Tree B (Pairwise EMODL): $C_3, C_4$ & $x_3$", fontsize=8.6, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(7.925, 3.84, r"In: $C_0, P_{0..3}, G_{0..3}$   |   Footers $z_2$ ($14\lambda$)", fontsize=7.5, color="black", ha="center", zorder=4)
ax.text(7.925, 3.51, r"$x_3=\overline{C_3},\ x_4=\overline{C_4}$  $\rightarrow$  HI-skewed INV ($3\lambda/12\lambda$)", fontsize=7.2, color="black", ha="center", zorder=4)
ax.text(7.925, 3.27, r"(Internal $x_1..x_3$ tapped directly before output INVs)", fontsize=6.9, style="italic", color="black", ha="center", zorder=4)

# ---- Column 4: Sum Logic (4x sum_block) ----
draw_box(10.05, 4.30, 1.85, 1.65, SUM_COLOR)
ax.text(10.975, 5.62, "Sum Logic (4×)", fontsize=9.4, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(10.975, 5.34, "sum_block  (6T TG-Mux)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(10.975, 5.02, r"$S_i = P_i \oplus C_i$", fontsize=8.8, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(10.975, 4.72, r"Gate-driven by $C_i,\ x_i=\overline{C_i}$", fontsize=7.4, color="black", ha="center", zorder=4)
ax.text(10.975, 4.46, r"24T / 76$\lambda$   ($0\lambda$ clk)", fontsize=7.6, fontweight="bold", color="black", ha="center", zorder=4)

# ---- Column 5: Output DFFs (5x dff) ----
draw_box(12.48, 4.45, 1.40, 1.35, DFF_COLOR)
ax.text(13.18, 5.47, "Output DFFs", fontsize=9.2, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(13.18, 5.18, r"(4× dff: $S_{0..3}$)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(13.18, 4.86, r"32T / 100$\lambda$", fontsize=7.8, fontweight="bold", color="black", ha="center", zorder=4)

draw_box(12.48, 2.85, 1.40, 1.15, DFF_COLOR)
ax.text(13.18, 3.70, "Output DFF", fontsize=9.2, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(13.18, 3.42, r"(1× dff: $C_{out}$)", fontsize=7.8, color="black", ha="center", zorder=4)
ax.text(13.18, 3.14, r"8T / 25$\lambda$", fontsize=7.8, fontweight="bold", color="black", ha="center", zorder=4)

# ---- Column 6: Output Load Inverters (5x inv) ----
draw_box(14.46, 4.45, 1.08, 1.35, INV_COLOR)
ax.text(15.00, 5.46, "Load INVs", fontsize=8.7, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(15.00, 5.18, r"4× ($X_{l,0..3}$)", fontsize=7.5, color="black", ha="center", zorder=4)
ax.text(15.00, 4.92, r"$20\lambda / 10\lambda$", fontsize=7.4, color="black", ha="center", zorder=4)
ax.text(15.00, 4.66, r"8T / 120$\lambda$", fontsize=7.4, fontweight="bold", color="black", ha="center", zorder=4)

draw_box(14.46, 2.85, 1.08, 1.15, INV_COLOR)
ax.text(15.00, 3.68, "Load INV", fontsize=8.7, fontweight="bold", color="black", ha="center", zorder=4)
ax.text(15.00, 3.41, r"1× ($X_{l,4}$)", fontsize=7.5, color="black", ha="center", zorder=4)
ax.text(15.00, 3.16, r"$20\lambda / 10\lambda$", fontsize=7.4, color="black", ha="center", zorder=4)
ax.text(15.00, 2.96, r"2T / 30$\lambda$", fontsize=7.3, fontweight="bold", color="black", ha="center", zorder=4)

# ---- Primary Inputs -> Input DFFs ----
wire([(0.18, 6.28), (0.90, 6.28)], lw=2.0)
bus_tick(0.50, 6.28, "4")
ax.text(0.48, 6.60, r"$A[3:0]\_$", fontsize=8.4, fontweight="bold", color="black", ha="center")

wire([(0.18, 4.48), (0.90, 4.48)], lw=2.0)
bus_tick(0.50, 4.48, "4")
ax.text(0.48, 4.80, r"$B[3:0]\_$", fontsize=8.4, fontweight="bold", color="black", ha="center")

wire([(0.18, 2.78), (0.90, 2.78)], lw=1.8)
ax.text(0.48, 2.98, r"$C_0\_$", fontsize=8.4, fontweight="bold", color="black", ha="center")

# ---- Input DFFs -> XOR, AND, X5_1 ----
wire([(2.75, 6.48), (3.62, 6.48)], lw=2.0)
ax.plot(3.04, 6.48, "o", markersize=4.5, color=WIRE_COLOR, zorder=7)
bus_tick(2.89, 6.48, "4")
ax.text(3.34, 6.68, r"$A[3:0]$", fontsize=7.8, fontweight="bold", color="black", ha="center")

wire([(2.75, 4.25), (3.62, 4.25)], lw=2.0)
ax.plot(3.31, 4.25, "o", markersize=4.5, color=WIRE_COLOR, zorder=7)
bus_tick(2.89, 4.25, "4")
ax.text(3.15, 3.98, r"$B[3:0]$", fontsize=7.8, fontweight="bold", color="black", ha="center")

wire([(3.31, 4.25), (3.31, 6.02), (3.62, 6.02)])
wire([(3.04, 6.48), (3.04, 4.70), (3.62, 4.70)], halo=True)

# C0 routing to X5_1, CARRY, and Sum Logic
wire([(2.75, 2.66), (5.92, 2.66)], lw=1.7, arrow=False)
ax.text(3.15, 2.80, r"$C_0$", fontsize=8.1, fontweight="bold", color="black", ha="center")

ax.plot(3.16, 2.66, "o", markersize=4.5, color=WIRE_COLOR, zorder=7)
wire([(3.16, 2.66), (3.16, 1.83), (3.62, 1.83)], lw=1.7)

ax.plot(5.92, 2.66, "o", markersize=4.5, color=WIRE_COLOR, zorder=7)
wire([(5.92, 2.66), (5.92, 3.70), (6.45, 3.70)])
ax.text(6.19, 3.88, r"$C_0$", fontsize=7.8, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

wire([(5.92, 2.66), (10.78, 2.66), (10.78, 4.30)], lw=1.7)
wire([(5.52, 1.83), (11.22, 1.83), (11.22, 4.30)], lw=1.7)
ax.text(9.75, 2.82, r"$C_0$", fontsize=7.6, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)
ax.text(9.75, 1.99, r"$x_0=\overline{C_0}$", fontsize=7.6, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

# ---- P[3:0] & G[3:0] -> CARRY & Sum Logic ----
wire([(5.52, 6.28), (5.92, 6.28)], lw=2.0, arrow=False)
ax.plot(5.92, 6.28, "o", markersize=4.5, color=WIRE_COLOR, zorder=7)
bus_tick(5.71, 6.28, "4")

# Top bypass bus for P[3:0]
wire([(5.92, 6.28), (5.92, 7.05), (10.97, 7.05), (10.97, 5.95)], lw=2.0)
bus_tick(10.15, 7.05, "4")
ax.text(7.90, 7.28, r"$P[3:0]$  (Static Bypass to Sum Blocks)", fontsize=8.0, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

wire([(5.92, 6.28), (5.92, 5.28), (6.45, 5.28)], lw=2.0)
ax.text(6.19, 5.48, r"$P[3:0]$", fontsize=7.7, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

wire([(5.52, 4.48), (6.45, 4.48)], lw=2.0)
bus_tick(5.76, 4.48, "4")
ax.text(6.18, 4.69, r"$G[3:0]$", fontsize=7.7, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

# ---- CARRY -> Sum Logic & Output DFF (C4) ----
wire([(9.40, 5.38), (10.05, 5.38)], lw=2.0)
ax.text(9.74, 5.60, r"$C_1, C_2$", fontsize=7.5, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)
ax.text(9.74, 5.17, r"$x_1, x_2$", fontsize=7.5, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

wire([(9.40, 4.10), (9.74, 4.10), (9.74, 4.72), (10.05, 4.72)], lw=1.9)
ax.text(9.74, 4.42, r"$C_3, x_3$", fontsize=7.5, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

wire([(9.40, 3.42), (12.48, 3.42)], lw=2.1, halo=True, z=5)
ax.text(11.00, 3.63, r"$C_4$  (Critical Path Output Carry)", fontsize=7.8, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

# ---- Sum -> Output DFFs -> Load INVs -> Final Outputs ----
wire([(11.90, 5.12), (12.48, 5.12)], lw=2.1)
bus_tick(12.14, 5.12, "4", dy=0.07)
ax.text(12.22, 5.47, r"$S\_[3:0]$", fontsize=7.7, fontweight="bold", color="black", ha="center", bbox=white_bg, zorder=6)

wire([(13.88, 5.12), (14.46, 5.12)], lw=2.1)
ax.plot(14.17, 5.12, "o", markersize=4.2, color=WIRE_COLOR, zorder=7)
ax.text(14.17, 5.36, r"$S[3:0]$", fontsize=7.9, fontweight="bold", color="black", ha="center")

wire([(13.88, 3.42), (14.46, 3.42)], lw=2.0)
ax.plot(14.17, 3.42, "o", markersize=4.2, color=WIRE_COLOR, zorder=7)
ax.text(14.17, 3.64, r"$C_{out}$", fontsize=8.0, fontweight="bold", color="black", ha="center")

wire([(15.54, 5.12), (15.95, 5.12)], lw=1.8)
ax.text(15.76, 5.36, r"$l_{S[3:0]}$", fontsize=7.8, fontweight="bold", color="black", ha="center")

wire([(15.54, 3.42), (15.95, 3.42)], lw=1.8)
ax.text(15.76, 3.64, r"$l_{Cout}$", fontsize=7.8, fontweight="bold", color="black", ha="center")

# ---- Bottom Clock Rails ----
wire([(0.62, 0.96), (13.48, 0.96)], color=CLK_COLOR, lw=1.5, arrow=False, dashed=True, z=2)
wire([(0.62, 0.68), (13.68, 0.68)], color=CLKB_COLOR, lw=1.5, arrow=False, dashed=True, z=2)
ax.text(0.52, 0.96, r"$clk$", fontsize=8.5, fontweight="bold", color="black", ha="right", va="center")
ax.text(0.52, 0.68, r"$\overline{clk}$", fontsize=8.5, fontweight="bold", color="black", ha="right", va="center")

# Input DFF clock taps
ax.plot(1.65, 0.96, "o", markersize=4.2, color=CLK_COLOR, zorder=7)
wire([(1.65, 0.96), (1.65, 2.25)], color=CLK_COLOR, lw=1.4, dashed=True, z=2)
ax.plot(2.00, 0.68, "o", markersize=4.2, color=CLKB_COLOR, zorder=7)
wire([(2.00, 0.68), (2.00, 2.25)], color=CLKB_COLOR, lw=1.4, dashed=True, z=2)
ax.text(2.12, 1.15, r"$clk,\ \overline{clk}$ (all 9 DFFs)", fontsize=7.3, fontweight="bold", color="black", ha="left", bbox=white_bg, zorder=6)

# Carry block clock tap (clk_bar ONLY)
ax.plot(7.92, 0.68, "o", markersize=4.5, color=CLKB_COLOR, zorder=7)
wire([(7.92, 0.68), (7.92, 3.00)], color=CLKB_COLOR, lw=1.6, dashed=True, halo=True, z=5)
ax.text(8.04, 1.18, r"$\overline{clk}$ ONLY (Footers & Precharge)", fontsize=7.3, fontweight="bold", color="black", ha="left", bbox=white_bg, zorder=6)

# Output DFF clock taps
ax.plot(13.02, 0.96, "o", markersize=4.2, color=CLK_COLOR, zorder=7)
wire([(13.02, 0.96), (13.02, 2.85)], color=CLK_COLOR, lw=1.4, dashed=True, z=2)
ax.plot(13.38, 0.68, "o", markersize=4.2, color=CLKB_COLOR, zorder=7)
wire([(13.38, 0.68), (13.38, 2.85)], color=CLKB_COLOR, lw=1.4, dashed=True, z=2)
ax.text(12.90, 1.15, r"$clk,\ \overline{clk}$ (all 5 DFFs)", fontsize=7.3, fontweight="bold", color="black", ha="right", bbox=white_bg, zorder=6)

# Zero clock load notes under static stages
ax.text(4.65, 1.12, r"Static $P/G$ & $C_0$ INV: $0\lambda$ clk load", fontsize=7.3, style="italic", color="black", ha="center", va="center")
ax.text(10.88, 1.12, r"Sum Blocks: $0\lambda$ clk load", fontsize=7.3, style="italic", color="black", ha="center", va="center")

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cla_4bit_block_diagram.png")
fig.tight_layout(pad=0.25)
fig.savefig(out_path, dpi=300, facecolor="white", bbox_inches="tight")
plt.close(fig)
print("Saved:", out_path)
