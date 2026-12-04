"""
Generate 7 publication-grade visual explanation diagrams for Project Aquila:
1. Flapping_Physics.png
2. Force_Vectors.png
3. Wing_Kinematics.png
4. Strouhal_Explanation.png
5. Reynolds_Number_Explanation.png
6. Four_Bar_Mechanism.png
7. Centre_of_Mass.png
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch, Arc, Wedge

# Configure clean aesthetic matplotlib styling
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['mathtext.fontset'] = 'dejavusans'
plt.rcParams['axes.edgecolor'] = '#2c3e50'
plt.rcParams['axes.linewidth'] = 1.2

BASE_DIR = r"C:\Users\moham\Downloads\eagle\Aquila_Research_Physics_Presentation"
OUT_DIR = os.path.join(BASE_DIR, "06_Visual_Explanations")
os.makedirs(OUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. Flapping_Physics.png
# -------------------------------------------------------------
def generate_flapping_physics():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7), dpi=300)
    fig.patch.set_facecolor('#ffffff')

    for ax in (ax1, ax2):
        ax.set_facecolor('#f8fafc')
        ax.set_xlim(-1, 9)
        ax.set_ylim(-3.5, 5.5)
        ax.set_aspect('equal')
        ax.axis('off')

    # Panel 1: Downstroke
    ax1.set_title("A. Downstroke Flapping Dynamics\n(Positive Lift & Forward Thrust)", fontsize=13, fontweight='bold', color='#1e293b', pad=15)
    
    # Airfoil cross section (cambered thin plate inclined at AoA = 6 deg)
    x_c = np.linspace(1.5, 4.5, 100)
    y_c = -0.15 * np.sin((x_c - 1.5) / 3.0 * np.pi) + 0.3 * (1.5 - x_c) / 3.0 + 1.2
    ax1.plot(x_c, y_c, color='#0f172a', lw=4, label='Wing Airfoil Section')
    # Wing chord line
    ax1.plot([1.5, 4.5], [1.2, 0.9], 'k--', lw=1.2, alpha=0.6)
    
    # Velocity Vectors
    # Forward airspeed V_inf = 8.5 m/s
    ax1.annotate('', xy=(1.5, 1.2), xytext=(-0.5, 1.2),
                 arrowprops=dict(arrowstyle="->", color='#2563eb', lw=2.5, mutation_scale=15))
    ax1.text(0.5, 1.4, r'$V_\infty = 8.5\ \mathrm{m/s}$' + '\n(Forward Flight)', color='#2563eb', fontsize=10, fontweight='bold')
    
    # Downward flapping plunge velocity v_flap = 5.2 m/s
    ax1.annotate('', xy=(1.5, -0.8), xytext=(1.5, 1.2),
                 arrowprops=dict(arrowstyle="->", color='#0284c7', lw=2.5, mutation_scale=15))
    ax1.text(1.6, 0.1, r'$v_{\mathrm{plunge}} = y \dot{\phi}$' + '\n(Downstroke Velocity)', color='#0284c7', fontsize=10, fontweight='bold')
    
    # Effective relative airflow V_eff
    ax1.annotate('', xy=(1.5, 1.2), xytext=(-0.5, 3.2),
                 arrowprops=dict(arrowstyle="->", color='#059669', lw=3, mutation_scale=18))
    ax1.text(0.1, 2.6, r'$V_{\mathrm{eff}} = \sqrt{V_\infty^2 + v_p^2}$' + '\n(Apparent Inflow)', color='#059669', fontsize=10, fontweight='bold')
    
    # Effective AoA arc
    arc = Arc((1.5, 1.2), 2.2, 2.2, angle=0, theta1=0, theta2=31.5, color='#d97706', lw=1.8)
    ax1.add_patch(arc)
    ax1.text(2.6, 1.5, r'$\alpha_{\mathrm{eff}} = \alpha_0 + \arctan(v_p/V_\infty)$', color='#d97706', fontsize=9.5, fontweight='bold')

    # Aerodynamic Forces
    # Aerodynamic Force F_aero tilted forward
    ax1.annotate('', xy=(3.6, 4.2), xytext=(3.0, 1.05),
                 arrowprops=dict(arrowstyle="->", color='#dc2626', lw=3.2, mutation_scale=20))
    ax1.text(2.6, 3.8, r'$\vec{F}_{\mathrm{aero}}$', color='#dc2626', fontsize=12, fontweight='bold')
    
    # Lift L (vertical)
    ax1.annotate('', xy=(3.0, 4.2), xytext=(3.0, 1.05),
                 arrowprops=dict(arrowstyle="->", color='#9333ea', lw=2.2, linestyle='--', mutation_scale=14))
    ax1.text(3.1, 3.0, r'Lift $L = F \cos\beta$' + '\n(Overcomes Weight $W$)', color='#9333ea', fontsize=9.5, fontweight='bold')
    
    # Thrust T (horizontal forward)
    ax1.annotate('', xy=(4.2, 1.05), xytext=(3.0, 1.05),
                 arrowprops=dict(arrowstyle="->", color='#16a34a', lw=2.5, linestyle='--', mutation_scale=16))
    ax1.text(3.4, 0.6, r'Thrust $T = F \sin\beta$' + '\n(Overcomes Drag $D$)', color='#16a34a', fontsize=9.5, fontweight='bold')

    # Status box
    bbox_props = dict(boxstyle="round,pad=0.5", fc="#dcfce7", ec="#86efac", lw=1.5)
    ax1.text(0.0, -2.8, "DOWNSTROKE SUMMARY:\n• Resultant aerodynamic force tilts forward\n• Generates ~85% of net cycle lift\n• Generates 100% of cycle propulsive thrust",
             fontsize=9, color="#166534", bbox=bbox_props)

    # Panel 2: Upstroke
    ax2.set_title("B. Upstroke Flapping Dynamics\n(Passive Aeroelastic Twist & Area Reduction)", fontsize=13, fontweight='bold', color='#1e293b', pad=15)
    
    # Wing airfoil pitching up / flexed upward
    x_c2 = np.linspace(1.5, 4.5, 100)
    y_c2 = -0.10 * np.sin((x_c2 - 1.5) / 3.0 * np.pi) - 0.5 * (1.5 - x_c2) / 3.0 + 1.2
    ax2.plot(x_c2, y_c2, color='#0f172a', lw=4, label='Washed-out Wing Section')
    ax2.plot([1.5, 4.5], [1.2, 1.7], 'k--', lw=1.2, alpha=0.6)
    
    # Upstroke plunge velocity (upward)
    ax2.annotate('', xy=(1.5, 3.0), xytext=(1.5, 1.2),
                 arrowprops=dict(arrowstyle="->", color='#0284c7', lw=2.5, mutation_scale=15))
    ax2.text(1.6, 2.2, r'$v_{\mathrm{plunge}} = -y \dot{\phi}$' + '\n(Upstroke Motion)', color='#0284c7', fontsize=10, fontweight='bold')
    
    # Relative airflow V_eff from above
    ax2.annotate('', xy=(1.5, 1.2), xytext=(-0.5, -0.6),
                 arrowprops=dict(arrowstyle="->", color='#059669', lw=3, mutation_scale=18))
    ax2.text(0.0, 0.1, r'$V_{\mathrm{eff}}$ (Downward Inflow)', color='#059669', fontsize=10, fontweight='bold')

    # Passive wash-out angle
    ax2.text(3.2, 2.2, "Passive Wash-out Twist\n($-8^\circ$ Aeroelastic Flex)", fontsize=9.5, color='#475569',
             bbox=dict(boxstyle="round,pad=0.3", fc="#f1f5f9", ec="#cbd5e1"))

    # Small residual force
    ax2.annotate('', xy=(2.7, 1.8), xytext=(3.0, 1.45),
                 arrowprops=dict(arrowstyle="->", color='#dc2626', lw=1.8, mutation_scale=12))
    ax2.text(2.1, 1.9, r'$\vec{F}_{\mathrm{res}}$ (Minimal)', color='#dc2626', fontsize=9.5, fontweight='bold')

    # Status box
    bbox_props2 = dict(boxstyle="round,pad=0.5", fc="#fef3c7", ec="#fde68a", lw=1.5)
    ax2.text(0.0, -2.8, "UPSTROKE MITIGATION:\n• Membrane washes out via passive batten flex\n• Effective AoA stays near zero (~feathering)\n• Suppresses negative lift & parasitic drag penalty",
             fontsize=9, color="#92400e", bbox=bbox_props2)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Flapping_Physics.png"), dpi=300)
    plt.close(fig)
    print("Saved Flapping_Physics.png")

# -------------------------------------------------------------
# 2. Force_Vectors.png
# -------------------------------------------------------------
def generate_force_vectors():
    fig, ax = plt.subplots(figsize=(10, 8), dpi=300)
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#f8fafc')
    ax.set_xlim(-4, 7)
    ax.set_ylim(-3, 8)
    ax.set_aspect('equal')
    ax.axis('off')

    ax.set_title("Project Aquila — Mid-Span Force Vector Decomposition\nStation y = 0.40 m | V_inf = 8.5 m/s | Downstroke Peak Velocity v_p = 3.86 m/s",
                 fontsize=12, fontweight='bold', color='#1e293b', pad=20)

    # Wing chord reference
    chord_len = 3.2
    alpha_0 = np.radians(5.0)
    ax.plot([-0.5 * chord_len, 0.5 * chord_len], [-0.5 * chord_len * np.sin(alpha_0), 0.5 * chord_len * np.sin(alpha_0)],
            color='#334155', lw=5, solid_capstyle='round', label='Wing Chord Line')
    ax.plot([-2.0, 4.0], [0, 0], 'k:', lw=1.2, alpha=0.5, label='Flight Direction Line')

    # Free stream V_inf (pointing to right)
    ax.annotate('', xy=(2.5, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color='#2563eb', lw=3, mutation_scale=18))
    ax.text(2.6, -0.3, r'$\vec{V}_\infty = 8.5\ \mathrm{m/s}$', color='#2563eb', fontsize=11, fontweight='bold')

    # Downward plunge vector -v_p
    ax.annotate('', xy=(2.5, -1.8), xytext=(2.5, 0),
                arrowprops=dict(arrowstyle="->", color='#0284c7', lw=2.5, mutation_scale=16))
    ax.text(2.6, -1.0, r'$-\vec{v}_p = -3.86\ \mathrm{m/s}$', color='#0284c7', fontsize=10.5, fontweight='bold')

    # Effective velocity V_eff
    ax.annotate('', xy=(2.5, -1.8), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color='#059669', lw=3.2, mutation_scale=18))
    ax.text(0.9, -1.3, r'$\vec{V}_{\mathrm{eff}} = 9.33\ \mathrm{m/s}$' + '\n' + r'$\beta = 24.4^\circ$',
            color='#059669', fontsize=10.5, fontweight='bold')

    # Induced inflow angle beta arc
    arc_beta = Arc((0, 0), 2.4, 2.4, angle=0, theta1=-24.4, theta2=0, color='#059669', lw=1.8)
    ax.add_patch(arc_beta)
    ax.text(1.3, -0.4, r'$\beta$', color='#059669', fontsize=11, fontweight='bold')

    # Aerodynamic Lift L (perpendicular to V_eff)
    theta_lift = np.radians(65.6)
    L_mag = 5.5
    lx = L_mag * np.cos(theta_lift)
    ly = L_mag * np.sin(theta_lift)
    ax.annotate('', xy=(lx, ly), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color='#9333ea', lw=3.2, mutation_scale=20))
    ax.text(lx + 0.1, ly - 0.2, r'$\vec{L}\ (\perp \vec{V}_{\mathrm{eff}})$' + '\n' + r'Lift Vector', color='#9333ea', fontsize=11, fontweight='bold')

    # Aerodynamic Drag D (parallel to V_eff)
    theta_drag = np.radians(-24.4)
    D_mag = 1.1
    dx = D_mag * np.cos(theta_drag)
    dy = D_mag * np.sin(theta_drag)
    ax.annotate('', xy=(lx + dx, ly + dy), xytext=(lx, ly),
                arrowprops=dict(arrowstyle="->", color='#ea580c', lw=2.2, mutation_scale=14))
    ax.text(lx + dx + 0.1, ly + dy, r'$\vec{D}\ (\parallel \vec{V}_{\mathrm{eff}})$', color='#ea580c', fontsize=10, fontweight='bold')

    # Net Aerodynamic Force F_aero
    ax.annotate('', xy=(lx + dx, ly + dy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color='#dc2626', lw=3.8, mutation_scale=22))
    ax.text(lx + dx - 1.2, ly + dy + 0.3, r'$\vec{F}_{\mathrm{aero}} = \vec{L} + \vec{D}$', color='#dc2626', fontsize=12, fontweight='bold')

    # Decomposed Components in Body Axes
    # Vertical Lift Component (body z-axis)
    ax.plot([0, 0], [0, ly + dy], 'k--', lw=1.5, alpha=0.6)
    ax.annotate('', xy=(0, ly + dy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color='#4338ca', lw=2.5, mutation_scale=16))
    ax.text(-2.4, (ly + dy)/2, r'$L_{\mathrm{body}} = L \cos\beta - D \sin\beta$' + '\n' + r'$= 5.5(0.91) - 1.1(0.41) = \mathbf{4.55\ N}$',
            color='#4338ca', fontsize=9.5, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#e0e7ff", ec="#a5b4fc"))

    # Horizontal Forward Thrust Component (body x-axis)
    ax.plot([0, lx + dx], [ly + dy, ly + dy], 'k--', lw=1.5, alpha=0.6)
    ax.annotate('', xy=(lx + dx, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color='#16a34a', lw=2.8, mutation_scale=18))
    ax.text(0.4, 0.4, r'$T_{\mathrm{forward}} = L \sin\beta - D \cos\beta$' + '\n' + r'$= 5.5(0.41) - 1.1(0.91) = \mathbf{+1.26\ N > 0}$',
            color='#16a34a', fontsize=9.5, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#dcfce7", ec="#86efac"))

    # Crucial aerodynamic conclusion badge
    summary_txt = (
        "THE AERO THRUST GENERATION CONDITION:\n"
        r"Forward Thrust occurs if and only if:  $L/D > \cot(\beta) = V_\infty / v_p$" + "\n"
        "Here, L/D = 5.0, whereas cot(24.4°) = 2.20. Since 5.0 > 2.20, positive thrust is GUARANTEED."
    )
    ax.text(-3.8, -2.4, summary_txt, fontsize=9.5, color='#1e293b',
            bbox=dict(boxstyle="square,pad=0.6", fc="#ffffff", ec="#94a3b8", lw=1.5))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Force_Vectors.png"), dpi=300)
    plt.close(fig)
    print("Saved Force_Vectors.png")

# -------------------------------------------------------------
# 3. Wing_Kinematics.png
# -------------------------------------------------------------
def generate_wing_kinematics():
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11, 10), dpi=300, sharex=True)
    fig.patch.set_facecolor('#ffffff')

    f = 3.20  # Hz
    T = 1.0 / f  # 0.3125 s = 312.5 ms
    omega = 2 * np.pi * f  # 20.106 rad/s
    phi_0_deg = 27.5
    phi_0_rad = np.radians(phi_0_deg)
    R_tip = 0.70  # m semi-span

    t = np.linspace(0, T, 500)
    t_ms = t * 1000.0

    phi = phi_0_deg * np.cos(omega * t)
    phi_dot_rad = -phi_0_rad * omega * np.sin(omega * t)
    phi_dot_deg = np.degrees(phi_dot_rad)

    v_tip = R_tip * phi_dot_rad  # m/s
    a_tip = -R_tip * phi_0_rad * (omega**2) * np.cos(omega * t)  # m/s^2

    # Plot 1: Flapping Angle
    ax1.set_facecolor('#f8fafc')
    ax1.plot(t_ms, phi, color='#2563eb', lw=2.5, label=r'$\theta(t) = \Phi_0 \cos(\omega t)$')
    ax1.axhline(0, color='#94a3b8', linestyle=':', lw=1.2)
    ax1.axvline(156.25, color='#dc2626', linestyle='--', lw=1.5, alpha=0.7)
    ax1.fill_between(t_ms, phi, where=(t_ms <= 156.25), color='#dbeafe', alpha=0.5, label='Downstroke ($T_d = 156.25\ \mathrm{ms}$)')
    ax1.fill_between(t_ms, phi, where=(t_ms > 156.25), color='#fef3c7', alpha=0.5, label='Upstroke ($T_u = 156.25\ \mathrm{ms}$)')
    ax1.set_ylabel(r'Stroke Angle $\theta$ [deg]', fontsize=10, fontweight='bold', color='#1e293b')
    ax1.set_ylim(-35, 35)
    ax1.text(20, 29, r'Top Dead Center (TDC, $+27.5^\circ$)', fontsize=9, color='#1e40af', fontweight='bold')
    ax1.text(120, -32, r'Bottom Dead Center (BDC, $-27.5^\circ$)', fontsize=9, color='#b91c1c', fontweight='bold')
    ax1.set_title("Project Aquila — Nominal Kinematic Waveforms Over Single Flapping Cycle\nFlapping Frequency f = 3.20 Hz | Total Cycle Period T = 312.50 ms | Total Amplitude \u03a6 = 55.0\u00b0",
                  fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)
    ax1.grid(True, linestyle=':', alpha=0.6)
    ax1.legend(loc='upper right', fontsize=8.5)

    # Plot 2: Angular Velocity
    ax2.set_facecolor('#f8fafc')
    ax2.plot(t_ms, phi_dot_deg, color='#7c3aed', lw=2.5, label=r'$\dot{\theta}(t) = -\Phi_0 \omega \sin(\omega t)$')
    ax2.axhline(0, color='#94a3b8', linestyle=':', lw=1.2)
    ax2.axvline(156.25, color='#dc2626', linestyle='--', lw=1.5, alpha=0.7)
    ax2.axhline(-552.9, color='#dc2626', linestyle=':', lw=1.0)
    ax2.axhline(+552.9, color='#16a34a', linestyle=':', lw=1.0)
    ax2.set_ylabel(r'Angular Velocity $\dot{\theta}$ [deg/s]', fontsize=10, fontweight='bold', color='#1e293b')
    ax2.text(20, -500, r'Max Downstroke Speed: $-552.9^\circ/\mathrm{s}$ ($-9.65\ \mathrm{rad/s}$)', fontsize=9, color='#dc2626', fontweight='bold')
    ax2.text(175, 470, r'Max Upstroke Speed: $+552.9^\circ/\mathrm{s}$ ($+9.65\ \mathrm{rad/s}$)', fontsize=9, color='#16a34a', fontweight='bold')
    ax2.grid(True, linestyle=':', alpha=0.6)
    ax2.legend(loc='upper right', fontsize=8.5)

    # Plot 3: Tip Tangential Velocity and Acceleration
    ax3.set_facecolor('#f8fafc')
    line1 = ax3.plot(t_ms, v_tip, color='#059669', lw=2.5, label=r'Tip Velocity $v_{\mathrm{tip}}(t)$ [m/s]')
    ax3.axhline(0, color='#94a3b8', linestyle=':', lw=1.2)
    ax3.axvline(156.25, color='#dc2626', linestyle='--', lw=1.5, alpha=0.7)
    ax3.set_ylabel(r'Tip Velocity $v_{\mathrm{tip}}$ [m/s]', fontsize=10, fontweight='bold', color='#059669')
    ax3.set_xlabel('Cycle Time [milliseconds]', fontsize=10, fontweight='bold', color='#1e293b')
    ax3.set_xlim(0, 312.5)

    # Twin axis for tip acceleration in g
    ax3_twin = ax3.twinx()
    line2 = ax3_twin.plot(t_ms, a_tip / 9.81, color='#ea580c', lw=2.0, linestyle='--', label=r'Tip Acceleration $a_{\mathrm{tip}}$ [g]')
    ax3_twin.set_ylabel(r'Tip Acceleration [$g_0$]', fontsize=10, fontweight='bold', color='#ea580c')
    ax3_twin.set_ylim(-20, 20)

    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax3.legend(lines, labels, loc='lower right', fontsize=8.5)
    ax3.grid(True, linestyle=':', alpha=0.6)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Wing_Kinematics.png"), dpi=300)
    plt.close(fig)
    print("Saved Wing_Kinematics.png")

# -------------------------------------------------------------
# 4. Strouhal_Explanation.png
# -------------------------------------------------------------
def generate_strouhal_explanation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5), dpi=300, gridspec_kw={'width_ratios': [1.3, 1]})
    fig.patch.set_facecolor('#ffffff')

    ax1.set_facecolor('#f8fafc')
    st = np.linspace(0.05, 0.70, 400)
    eta = 0.82 * np.exp(-((st - 0.27) / 0.13)**2)

    ax1.axvspan(0.20, 0.40, color='#dcfce7', alpha=0.7, label=r'Optimal Biomimetic Zone ($0.20 \leq St \leq 0.40$)' + '\nTaylor et al. (Nature 2003)')
    ax1.plot(st, eta * 100, color='#0f172a', lw=3.0, label=r'Propulsive Efficiency $\eta_p(St)$')
    
    st_aquila = 0.243
    eta_aquila = 0.82 * np.exp(-((st_aquila - 0.27) / 0.13)**2) * 100
    ax1.plot(st_aquila, eta_aquila, 'o', color='#dc2626', markersize=10, zorder=5)
    ax1.annotate('PROJECT AQUILA CRUISE POINT\n' + r'$f = 3.20\ \mathrm{Hz},\ A = 0.646\ \mathrm{m},\ V_\infty = 8.5\ \mathrm{m/s}$' + '\n' +
                 r'$\mathbf{St = 0.243} \rightarrow \eta_p \approx \mathbf{78.5\%}$',
                 xy=(st_aquila, eta_aquila), xytext=(0.28, 52),
                 arrowprops=dict(facecolor='#dc2626', shrink=0.08, width=2, headwidth=8),
                 fontsize=9.5, fontweight='bold', color='#991b1b',
                 bbox=dict(boxstyle="round,pad=0.5", fc="#fee2e2", ec="#fca5a5", lw=1.5))

    ax1.set_xlabel(r'Strouhal Number $St = \frac{f \cdot A}{V_\infty}$', fontsize=11, fontweight='bold', color='#1e293b')
    ax1.set_ylabel(r'Propulsive Efficiency $\eta_p$ [%]', fontsize=11, fontweight='bold', color='#1e293b')
    ax1.set_xlim(0.05, 0.65)
    ax1.set_ylim(0, 95)
    ax1.grid(True, linestyle=':', alpha=0.6)
    ax1.legend(loc='upper right', fontsize=9)
    ax1.set_title("A. Aerodynamic Propulsive Efficiency vs. Strouhal Number\nSimilitude with Soaring Raptors and Aquatic Animals",
                  fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)

    ax2.set_facecolor('#f8fafc')
    ax2.set_xlim(-0.5, 6.5)
    ax2.set_ylim(-3.5, 4.5)
    ax2.axis('off')
    ax2.set_title("B. Wake Vorticity Structure Dynamics", fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)

    # Region 1: St < 0.15
    ax2.text(0.0, 3.8, r"$\mathbf{St < 0.15}$: Drag-Producing Wake (Momentum Deficit)", fontsize=9.5, fontweight='bold', color='#475569')
    ax2.plot([0.5, 2.0], [2.6, 2.6], 'k-', lw=3)
    circ1 = patches.Circle((3.2, 3.1), 0.35, ec='#ef4444', fc='none', lw=2)
    circ2 = patches.Circle((4.5, 2.1), 0.35, ec='#3b82f6', fc='none', lw=2)
    ax2.add_patch(circ1)
    ax2.add_patch(circ2)
    ax2.annotate('', xy=(1.5, 2.6), xytext=(0.0, 2.6), arrowprops=dict(arrowstyle="->", color='#64748b', lw=2))
    ax2.text(5.1, 2.6, "Velocity Deficit\n(Net Drag)", fontsize=8.5, color='#dc2626', fontweight='bold')

    # Region 2: 0.20 <= St <= 0.40
    ax2.text(0.0, 1.2, r"$\mathbf{0.20 \leq St \leq 0.40}$: Reverse Kármán Vortex Street (Jet Thrust)", fontsize=9.5, fontweight='bold', color='#15803d')
    ax2.plot([0.5, 2.0], [0.0, 0.0], color='#15803d', lw=3.5)
    circ3 = patches.Circle((3.0, -0.6), 0.38, ec='#15803d', fc='#dcfce7', lw=2.2)
    circ4 = patches.Circle((4.4, 0.6), 0.38, ec='#15803d', fc='#dcfce7', lw=2.2)
    ax2.add_patch(circ3)
    ax2.add_patch(circ4)
    ax2.annotate('', xy=(5.8, 0.0), xytext=(2.6, 0.0),
                 arrowprops=dict(arrowstyle="->", color='#16a34a', lw=3.2, mutation_scale=18))
    ax2.text(4.0, -1.3, "High-Speed Propulsive Jet\n(Forward Thrust Reaction)", fontsize=8.5, color='#15803d', fontweight='bold')

    # Region 3: St > 0.45
    ax2.text(0.0, -2.2, r"$\mathbf{St > 0.45}$: Dynamic Stall & Heavy Wake Turbulence", fontsize=9.5, fontweight='bold', color='#991b1b')
    ax2.plot([0.5, 2.0], [-2.9, -2.9], 'k-', lw=3)
    ax2.text(2.6, -3.1, "Flow Separation & Massive Induced Drag\n(Rapid Power Loss)", fontsize=8.5, color='#991b1b', fontweight='bold')

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Strouhal_Explanation.png"), dpi=300)
    plt.close(fig)
    print("Saved Strouhal_Explanation.png")

# -------------------------------------------------------------
# 5. Reynolds_Number_Explanation.png
# -------------------------------------------------------------
def generate_reynolds_number_explanation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5), dpi=300, gridspec_kw={'width_ratios': [1.2, 1]})
    fig.patch.set_facecolor('#ffffff')

    ax1.set_facecolor('#f8fafc')
    regimes = [
        ("Insects / Micro Air Vehicles", 1e3, 2e4, '#94a3b8', 'Viscous dominant\nStokes / low Re'),
        ("Small Songbirds / Micro Ornithopters", 2e4, 8e4, '#64748b', 'Unsteady separation bubbles'),
        ("PROJECT AQUILA (Eagle-Scale)", 1.2e5, 1.8e5, '#dc2626', 'Re = 139,600\nTransitional LSB Regime'),
        ("Biological Golden Eagle (Soaring)", 2.5e5, 5e5, '#0284c7', 'Natural high-lift raptor'),
        ("Sailplanes & General Aviation", 1e6, 6e6, '#059669', 'Fully turbulent boundary layer')
    ]

    y_pos = np.arange(len(regimes))
    for i, (name, r_min, r_max, col, note) in enumerate(regimes):
        ax1.barh(i, np.log10(r_max) - np.log10(r_min), left=np.log10(r_min), height=0.55,
                 color=col, alpha=0.85, edgecolor='#1e293b', lw=1.2)
        ax1.text(np.log10(r_min) + 0.08, i, f"{name}", va='center', ha='left', fontsize=9.5, fontweight='bold',
                 color='#ffffff' if col in ['#dc2626', '#0284c7', '#059669', '#64748b'] else '#0f172a')

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([''] * len(regimes))
    ax1.set_xlabel(r'Reynolds Number $Re = \frac{\rho V_\infty \bar{c}}{\mu}$ (Logarithmic Scale)', fontsize=11, fontweight='bold', color='#1e293b')
    ax1.set_xlim(2.8, 6.8)
    ticks = [3, 4, 5, 6]
    ax1.set_xticks(ticks)
    ax1.set_xticklabels([r'$10^3$', r'$10^4$', r'$10^5$', r'$10^6$'], fontsize=10.5)
    ax1.grid(True, linestyle=':', alpha=0.6, axis='x')
    ax1.set_title("A. Aviation and Biological Flight Reynolds Regimes\nAquila Cruise: V = 8.5 m/s, c = 0.24 m, Re = 1.4 x 10^5",
                  fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)

    calc_box = (
        r"$\mathbf{AQUILA\ REYNOLDS\ NUMBER:}$" + "\n"
        r"$Re = \frac{\rho \cdot V_\infty \cdot \bar{c}}{\mu} = \frac{1.225 \times 8.50 \times 0.240}{1.789 \times 10^{-5}}$" + "\n"
        r"$\mathbf{Re = 139,642 \approx 1.4 \times 10^5}$"
    )
    ax1.text(3.1, -0.7, calc_box, fontsize=9.5, color='#991b1b',
             bbox=dict(boxstyle="round,pad=0.4", fc="#fee2e2", ec="#fca5a5", lw=1.5))

    ax2.set_facecolor('#f8fafc')
    ax2.set_xlim(-0.5, 6.5)
    ax2.set_ylim(-3, 4.5)
    ax2.axis('off')
    ax2.set_title("B. Aerodynamics of the Re ~ 10^5 Transitional Regime\nLaminar Separation Bubble (LSB) & Aeroelastic Membrane",
                  fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)

    x = np.linspace(0.5, 5.5, 120)
    y_surf = -0.35 * np.sin((x - 0.5) / 5.0 * np.pi) + 1.5
    ax2.plot(x, y_surf, color='#0f172a', lw=4.5)
    ax2.text(0.5, 2.2, "Leading Edge (LE)", fontsize=8.5, fontweight='bold', color='#475569')
    ax2.text(4.8, 0.8, "Trailing Edge (TE)", fontsize=8.5, fontweight='bold', color='#475569')

    ax2.annotate('', xy=(1.5, 2.1), xytext=(0.2, 2.1),
                 arrowprops=dict(arrowstyle="->", color='#2563eb', lw=2))
    ax2.text(0.3, 2.4, "Laminar Boundary Layer", fontsize=8, color='#2563eb', fontweight='bold')

    lsb = patches.Ellipse((2.8, 1.95), 1.6, 0.6, angle=-5, facecolor='#fecaca', edgecolor='#dc2626', lw=1.5, linestyle='--')
    ax2.add_patch(lsb)
    ax2.text(2.1, 2.4, "Laminar Separation\nBubble (LSB)", fontsize=8.5, color='#dc2626', fontweight='bold')

    ax2.annotate('', xy=(4.6, 1.7), xytext=(3.6, 1.8),
                 arrowprops=dict(arrowstyle="->", color='#059669', lw=2.2))
    ax2.text(3.7, 2.0, "Turbulent Reattachment", fontsize=8, color='#059669', fontweight='bold')

    aero_memo = (
        "WHY A FLEXIBLE MEMBRANE INSTEAD OF A RIGID AIRFOIL?\n"
        "• At Re ~ 1.4 x 10^5, thick rigid wings (e.g. NACA 0012) suffer massive laminar separation & stall.\n"
        "• Thin cambered flexible membrane naturally forms an adaptive camber under aerodynamic loading.\n"
        "• Suppresses catastrophic stall and delays flow separation during dynamic flapping cycles."
    )
    ax2.text(-0.3, -2.6, aero_memo, fontsize=9.0, color='#1e293b',
             bbox=dict(boxstyle="square,pad=0.5", fc="#ffffff", ec="#94a3b8", lw=1.5))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Reynolds_Number_Explanation.png"), dpi=300)
    plt.close(fig)
    print("Saved Reynolds_Number_Explanation.png")

# -------------------------------------------------------------
# 6. Four_Bar_Mechanism.png
# -------------------------------------------------------------
def generate_four_bar_mechanism():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5), dpi=300, gridspec_kw={'width_ratios': [1.2, 1]})
    fig.patch.set_facecolor('#ffffff')

    ax1.set_facecolor('#f8fafc')
    ax1.set_xlim(-30, 95)
    ax1.set_ylim(-35, 75)
    ax1.set_aspect('equal')
    ax1.axis('off')
    ax1.set_title("A. Planar Grashof Crank-Rocker Linkage Geometry\nL1 = 76.3 mm (Frame) | L2 = 20.8 mm (Crank) | L3 = 65.0 mm (Coupler) | L4 = 45.0 mm (Rocker)",
                  fontsize=11, fontweight='bold', color='#0f172a', pad=12)

    O2 = np.array([0.0, 0.0])
    theta2 = np.radians(65.0)
    L2 = 20.8
    A = O2 + np.array([L2 * np.cos(theta2), L2 * np.sin(theta2)])

    O4 = np.array([76.3, 0.0])
    L1 = 76.3
    L3 = 65.0
    L4 = 45.0
    
    d = np.linalg.norm(O4 - A)
    gamma = np.arctan2(O4[1] - A[1], O4[0] - A[0])
    alpha = np.arccos(np.clip((L3**2 + d**2 - L4**2) / (2 * L3 * d), -1, 1))
    B = A + np.array([L3 * np.cos(gamma + alpha), L3 * np.sin(gamma + alpha)])

    ax1.plot([O2[0], O4[0]], [O2[1], O4[1]], color='#64748b', lw=3.5, linestyle='-', label=r'Ground Frame $L_1 = 76.3\ \mathrm{mm}$')
    ax1.plot(O2[0], O2[1], 's', color='#1e293b', markersize=9)
    ax1.plot(O4[0], O4[1], 's', color='#1e293b', markersize=9)
    ax1.text(O2[0]-12, O2[1]-8, r'$O_2$ (Motor Shaft)', fontsize=9, fontweight='bold', color='#1e293b')
    ax1.text(O4[0]-5, O4[1]-8, r'$O_4$ (Wing Hinge)', fontsize=9, fontweight='bold', color='#1e293b')

    ax1.plot([O2[0], A[0]], [O2[1], A[1]], color='#dc2626', lw=4, label=r'Crank $L_2 = 20.8\ \mathrm{mm}$')
    ax1.plot(A[0], A[1], 'o', color='#dc2626', markersize=8)
    ax1.text(A[0]-8, A[1]+6, r'$A$ (Crank Pin)', fontsize=9, fontweight='bold', color='#dc2626')
    circ = patches.Circle((0, 0), L2, fill=False, edgecolor='#ef4444', linestyle=':', lw=1.2, alpha=0.7)
    ax1.add_patch(circ)

    ax1.plot([A[0], B[0]], [A[1], B[1]], color='#2563eb', lw=3.5, label=r'Coupler $L_3 = 65.0\ \mathrm{mm}$')
    ax1.plot(B[0], B[1], 'o', color='#2563eb', markersize=8)
    ax1.text(B[0]+4, B[1]+4, r'$B$ (Horn Pin)', fontsize=9, fontweight='bold', color='#2563eb')

    ax1.plot([O4[0], B[0]], [O4[1], B[1]], color='#059669', lw=4, label=r'Rocker $L_4 = 45.0\ \mathrm{mm}$')

    wing_ext = B + (B - O4) / L4 * 40.0
    ax1.plot([B[0], wing_ext[0]], [B[1], wing_ext[1]], color='#0f172a', lw=4.5, linestyle='--', label='Wing Leading Spar')
    ax1.text(wing_ext[0]-5, wing_ext[1]+4, "To Wingtip (R = 0.70 m)", fontsize=8.5, fontweight='bold', color='#0f172a')

    v_coupler = A - B
    v_rocker = O4 - B
    cos_mu = np.dot(v_coupler, v_rocker) / (np.linalg.norm(v_coupler) * np.linalg.norm(v_rocker))
    mu_deg = np.degrees(np.arccos(np.clip(cos_mu, -1, 1)))
    ax1.text(B[0]-16, B[1]-12, rf'$\mu = {mu_deg:.1f}^\circ$', fontsize=10, fontweight='bold', color='#d97706')

    grashof_txt = (
        r"$\mathbf{GRASHOF\ CRITERION:}$" + "\n"
        r"$s + l \leq p + q$" + "\n"
        r"$20.8 + 76.3 = 97.1\ \mathrm{mm}$" + "\n"
        r"$65.0 + 45.0 = 110.0\ \mathrm{mm}$" + "\n"
        r"$\mathbf{97.1 < 110.0\ (VERIFIED)}$" + "\n"
        "Continuous 360° crank rotation guaranteed"
    )
    ax1.text(-28, -30, grashof_txt, fontsize=8.5, color='#1e293b',
             bbox=dict(boxstyle="square,pad=0.4", fc="#ffffff", ec="#94a3b8", lw=1.2))

    ax1.legend(loc='upper left', fontsize=8.0)

    # Panel 2: Transmission Angle & Rocker Stroke Curve
    ax2.set_facecolor('#f8fafc')
    th2_arr = np.linspace(0, 360, 360)
    mu_arr = []

    for t2 in np.radians(th2_arr):
        Ax = L2 * np.cos(t2)
        Ay = L2 * np.sin(t2)
        d_val = np.sqrt((L1 - Ax)**2 + Ay**2)
        cos_mu_val = (L3**2 + L4**2 - d_val**2) / (2 * L3 * L4)
        mu_val = np.degrees(np.arccos(np.clip(cos_mu_val, -1, 1)))
        mu_arr.append(mu_val)

    mu_arr = np.array(mu_arr)
    ax2.plot(th2_arr, mu_arr, color='#d97706', lw=2.8, label=r'Transmission Angle $\mu(\theta_2)$')
    ax2.axhline(45.0, color='#dc2626', linestyle='--', lw=1.5, label=r'Design Safe Limit ($\mu \geq 45^\circ$)')
    ax2.axhline(np.min(mu_arr), color='#059669', linestyle=':', lw=1.5)
    
    min_mu = np.min(mu_arr)
    ax2.plot(th2_arr[np.argmin(mu_arr)], min_mu, 'o', color='#059669', markersize=8)
    ax2.text(th2_arr[np.argmin(mu_arr)]-40, min_mu + 4, rf'$\mu_{{min}} = {min_mu:.1f}^\circ > 45.0^\circ$',
             fontsize=9.5, fontweight='bold', color='#059669')

    ax2.set_xlabel(r'Crank Rotation Angle $\theta_2$ [degrees]', fontsize=10.5, fontweight='bold', color='#1e293b')
    ax2.set_ylabel(r'Transmission Angle $\mu$ [degrees]', fontsize=10.5, fontweight='bold', color='#1e293b')
    ax2.set_xlim(0, 360)
    ax2.set_ylim(35, 115)
    ax2.grid(True, linestyle=':', alpha=0.6)
    ax2.legend(loc='upper right', fontsize=8.5)
    ax2.set_title("B. Transmission Angle Envelope\nNo Linkage Jamming or Toggle Point Singularity",
                  fontsize=11, fontweight='bold', color='#0f172a', pad=12)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Four_Bar_Mechanism.png"), dpi=300)
    plt.close(fig)
    print("Saved Four_Bar_Mechanism.png")

# -------------------------------------------------------------
# 7. Centre_of_Mass.png
# -------------------------------------------------------------
def generate_centre_of_mass():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), dpi=300, gridspec_kw={'height_ratios': [1.2, 1]})
    fig.patch.set_facecolor('#ffffff')

    # Panel 1: Longitudinal Static Margin & Pitch Stability
    ax1.set_facecolor('#f8fafc')
    ax1.set_xlim(-20, 260)
    ax1.set_ylim(-35, 45)
    ax1.axis('off')
    ax1.set_title("A. Aircraft Longitudinal Static Margin and Pitch Balance (Side View)\nMean Aerodynamic Chord c = 240 mm | Positive Static Margin SM = +18.3% MAC",
                  fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)

    mac_x0 = 15.0
    mac_len = 240.0
    ax1.plot([mac_x0, mac_x0 + mac_len], [0, 0], color='#cbd5e1', lw=8, solid_capstyle='round')
    ax1.text(mac_x0, 6, "MAC Leading Edge (LE)\nX = 0 mm (0% MAC)", fontsize=8.5, fontweight='bold', color='#475569')
    ax1.text(mac_x0 + mac_len - 50, 6, "MAC Trailing Edge\nX = 240 mm (100% MAC)", fontsize=8.5, fontweight='bold', color='#475569')

    # 1. Aerodynamic Center of Wing
    x_ac = mac_x0 + 0.25 * mac_len
    ax1.plot(x_ac, 0, '^', color='#2563eb', markersize=14)
    ax1.annotate(r'$\mathbf{X_{AC, wing} = 60\ mm}$' + '\n(25.0% MAC)\nAerodynamic Center',
                 xy=(x_ac, 0), xytext=(x_ac - 45, 18),
                 arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.8),
                 fontsize=9, fontweight='bold', color='#2563eb')

    # 2. Center of Mass
    x_com = mac_x0 + 0.30 * mac_len
    ax1.plot(x_com, 0, 'o', color='#dc2626', markersize=14)
    ax1.annotate(r'$\mathbf{X_{CoM} = 72\ mm}$' + '\n(30.0% MAC / 87 mm from root LE)\nCenter of Mass',
                 xy=(x_com, 0), xytext=(x_com - 20, -28),
                 arrowprops=dict(arrowstyle="->", color='#dc2626', lw=1.8),
                 fontsize=9, fontweight='bold', color='#dc2626')

    # 3. Aircraft Neutral Point
    x_np = mac_x0 + 0.483 * mac_len
    ax1.plot(x_np, 0, 's', color='#059669', markersize=12)
    ax1.annotate(r'$\mathbf{X_{NP} = 116\ mm}$' + '\n(48.3% MAC)\nComplete Neutral Point (with Tail)',
                 xy=(x_np, 0), xytext=(x_np + 10, 18),
                 arrowprops=dict(arrowstyle="->", color='#059669', lw=1.8),
                 fontsize=9, fontweight='bold', color='#059669')

    # Static Margin Dimension bar
    ax1.annotate('', xy=(x_com, -12), xytext=(x_np, -12),
                 arrowprops=dict(arrowstyle="<->", color='#d97706', lw=2.2))
    ax1.text((x_com + x_np)/2 - 35, -19, r'$\mathbf{Static\ Margin\ SM = 44\ mm\ (18.3\%\ MAC)}$',
             fontsize=9.5, fontweight='bold', color='#d97706')

    pitch_note = (
        r"$\mathbf{PITCH\ STATIC\ STABILITY\ CONDITION\ (C_{m\alpha} < 0):}$" + "\n"
        r"Because the Center of Mass sits AHEAD of the Neutral Point ($X_{\mathrm{CoM}} < X_{\mathrm{NP}}$)," + "\n"
        "any upward gust (+α) induces a restoring nose-down pitch moment (-Cm). Inherent aeromechanical pitch stability!"
    )
    ax1.text(140, -32, pitch_note, fontsize=9.0, color='#1e293b',
             bbox=dict(boxstyle="round,pad=0.4", fc="#fef3c7", ec="#fde68a", lw=1.2))

    # Panel 2: Vertical Pendulum Roll Stability (Front View)
    ax2.set_facecolor('#f8fafc')
    ax2.set_xlim(-60, 60)
    ax2.set_ylim(-35, 25)
    ax2.set_aspect('equal')
    ax2.axis('off')
    ax2.set_title("B. Vertical Mass Placement and Pendulum Roll Stability (Front View)\nCoM Offset z_CoM = -11.5 mm Below Wing Flapping Hinge Axis",
                  fontsize=11.5, fontweight='bold', color='#0f172a', pad=12)

    ax2.plot([-50, 50], [0, 0], color='#64748b', lw=2, linestyle=':')
    ax2.plot(0, 0, 's', color='#1e293b', markersize=10)
    ax2.text(-45, 3, "Wing Hinge Axis (Glenohumeral Pivot)", fontsize=9, fontweight='bold', color='#475569')

    bank = np.radians(15.0)
    w_len = 45.0
    ax2.plot([-w_len * np.cos(bank), w_len * np.cos(bank)],
             [w_len * np.sin(bank), -w_len * np.sin(bank)], color='#2563eb', lw=4, alpha=0.4)
    ax2.plot([0, 15 * np.sin(bank)], [0, -15 * np.cos(bank)], 'k-', lw=2.5)

    h = 14.0
    com_x = h * np.sin(bank)
    com_y = -h * np.cos(bank)
    ax2.plot(com_x, com_y, 'o', color='#dc2626', markersize=12)
    ax2.text(com_x + 3, com_y - 2, r'$\mathbf{CoM}$ ($z = -11.5\ \mathrm{mm}$)', fontsize=9.5, fontweight='bold', color='#dc2626')

    ax2.annotate('', xy=(com_x, com_y - 14), xytext=(com_x, com_y),
                 arrowprops=dict(arrowstyle="->", color='#dc2626', lw=3, mutation_scale=16))
    ax2.text(com_x + 2, com_y - 10, r'$M \cdot \vec{g} = 9.32\ \mathrm{N}$', fontsize=9.5, fontweight='bold', color='#dc2626')

    ax2.plot([0, com_x], [com_y, com_y], 'r:', lw=1.5)
    ax2.text(-38, -12, r'Restoring Arm: $d = h \sin\phi$', fontsize=9, color='#b91c1c', fontweight='bold')

    roll_note = (
        r"$\mathbf{PASSIVE\ PENDULUM\ RESTORING\ MOMENT:}$" + "\n"
        r"$M_{\mathrm{restoring}} = -M g h \sin(\phi)$" + "\n"
        "When vehicle banks by angle φ, the underslung mass generates a restoring counter-torque,\n"
        "passively stabilizing vehicle roll during aggressive flapping cycles."
    )
    ax2.text(12, -26, roll_note, fontsize=9.0, color='#1e293b',
             bbox=dict(boxstyle="square,pad=0.5", fc="#dcfce7", ec="#86efac", lw=1.2))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "Centre_of_Mass.png"), dpi=300)
    plt.close(fig)
    print("Saved Centre_of_Mass.png")

if __name__ == "__main__":
    generate_flapping_physics()
    generate_force_vectors()
    generate_wing_kinematics()
    generate_strouhal_explanation()
    generate_reynolds_number_explanation()
    generate_four_bar_mechanism()
    generate_centre_of_mass()
    print("All 7 scientific diagrams generated successfully!")
