"""Exact closed-form Grashof 4-bar crank-rocker and morphing wing kinematics."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class FourBarSolution:
    """Instantaneous kinematic state of one wing's 4-bar crank-rocker linkage."""

    crank_angle_rad: float
    rocker_angle_rad: float
    rocker_vel_rad_s: float
    rocker_acc_rad_s2: float
    coupler_angle_rad: float
    transmission_angle_rad: float
    crank_pin_uv_m: tuple[float, float]
    rocker_pin_uv_m: tuple[float, float]


class FourBarLinkage:
    """
    Class-I Grashof crank-rocker solver using vector-loop trigonometry.

    Origin O4 (rocker wing-hinge pivot) is at (0, 0) in the transverse plane.
    Crank center O2 is at (o2_x, o2_y) = (39.916, -65.000) mm.
    Link lengths from MECHANISM_ANALYSIS.md & Audit Check 8:
      L1 = 76.2775 mm (ground), L2 = 20.779 mm (crank),
      L3 = 65.000 mm (coupler), L4 = 45.000 mm (rocker).
    """

    def __init__(
        self,
        l1_m: float = 0.0762775,
        l2_m: float = 0.020779,
        l3_m: float = 0.065000,
        l4_m: float = 0.045000,
        o2_x_m: float = 0.039916,
        o2_y_m: float = -0.065000,
    ) -> None:
        self.l1 = l1_m
        self.l2 = l2_m
        self.l3 = l3_m
        self.l4 = l4_m
        self.o2_x = o2_x_m
        self.o2_y = o2_y_m
        self._verify_grashof()

    def _verify_grashof(self) -> None:
        links = sorted([self.l1, self.l2, self.l3, self.l4])
        if links[0] + links[3] >= links[1] + links[2]:
            raise ValueError("Link lengths violate strict Grashof condition (s + l < p + q).")

    def solve_angle_only(self, theta2: float) -> tuple[float, float, float, tuple[float, float], tuple[float, float]]:
        """Solve rocker angle, coupler angle, transmission angle, and pin positions for crank angle theta2."""
        ax = self.o2_x + self.l2 * math.cos(theta2)
        ay = self.o2_y + self.l2 * math.sin(theta2)
        s_sq = ax * ax + ay * ay
        s = math.sqrt(max(s_sq, 1e-12))

        cos_alpha = (s_sq + self.l4 * self.l4 - self.l3 * self.l3) / (2.0 * s * self.l4)
        cos_alpha = max(-1.0, min(1.0, cos_alpha))
        alpha = math.acos(cos_alpha)

        psi_a = math.atan2(ay, ax)
        theta4 = psi_a + alpha

        bx = self.l4 * math.cos(theta4)
        by = self.l4 * math.sin(theta4)
        theta3 = math.atan2(by - ay, bx - ax)

        cos_mu = (self.l3 * self.l3 + self.l4 * self.l4 - s_sq) / (2.0 * self.l3 * self.l4)
        cos_mu = max(-1.0, min(1.0, cos_mu))
        mu = math.acos(cos_mu)
        return theta4, theta3, mu, (ax, ay), (bx, by)

    def solve(self, theta2: float, omega2: float = 0.0, alpha2: float = 0.0) -> FourBarSolution:
        """Solve exact rocker position, velocity, and acceleration via closed-form loop derivatives."""
        theta4, theta3, mu, pin_a, pin_b = self.solve_angle_only(theta2)

        sin_34 = math.sin(theta3 - theta4)
        if abs(sin_34) < 1e-9:
            sin_34 = 1e-9 if sin_34 >= 0.0 else -1e-9

        # Velocity loop:
        # -L2*w2*sin(t2) - L3*w3*sin(t3) + L4*w4*sin(t4) = 0 (Wait: O2 + L2 + L3 = L4)
        # d/dt[O2 + L2*e^(it2) + L3*e^(it3) - L4*e^(it4)] = 0
        # => L4*w4*e^(it4) - L3*w3*e^(it3) = L2*w2*e^(it2)
        # Project onto e^(it3) normal (multiply by e^(-it3) -> imag part):
        # L4*w4*sin(t4 - t3) = L2*w2*sin(t2 - t3)
        sin_43 = math.sin(theta4 - theta3)
        if abs(sin_43) < 1e-9:
            sin_43 = 1e-9 if sin_43 >= 0.0 else -1e-9

        omega4 = (self.l2 * omega2 * math.sin(theta2 - theta3)) / (self.l4 * sin_43)
        omega3 = (self.l2 * omega2 * math.sin(theta2 - theta4)) / (self.l3 * sin_34)

        # Acceleration loop (d^2/dt^2 [O2 + L2*e^(it2) + L3*e^(it3) - L4*e^(it4)] = 0):
        c2, s2 = math.cos(theta2), math.sin(theta2)
        c3, s3 = math.cos(theta3), math.sin(theta3)
        c4, s4 = math.cos(theta4), math.sin(theta4)

        rhs_x = -self.l2 * (alpha2 * s2 + omega2 * omega2 * c2) - self.l3 * (omega3 * omega3 * c3) + self.l4 * (omega4 * omega4 * c4)
        rhs_y = self.l2 * (alpha2 * c2 - omega2 * omega2 * s2) - self.l3 * (omega3 * omega3 * s3) + self.l4 * (omega4 * omega4 * s4)
        # Solve: L4*a4*(-s4, c4) - L3*a3*(-s3, c3) = -(rhs_x, rhs_y) -> wait careful with signs:
        # d/dt (w * (-sin t, cos t)) = a * (-sin t, cos t) - w^2 * (cos t, sin t)
        # L2*[a2*(-s2,c2) - w2^2*(c2,s2)] + L3*[a3*(-s3,c3) - w3^2*(c3,s3)] - L4*[a4*(-s4,c4) - w4^2*(c4,s4)] = 0
        # => L4*a4*(-s4, c4) - L3*a3*(-s3, c3) = L2*a2*(-s2,c2) - L2*w2^2*(c2,s2) - L3*w3^2*(c3,s3) + L4*w4^2*(c4,s4)
        bx_acc = (
            self.l2 * (-alpha2 * s2 - omega2 * omega2 * c2)
            - self.l3 * omega3 * omega3 * c3
            + self.l4 * omega4 * omega4 * c4
        )
        by_acc = (
            self.l2 * (alpha2 * c2 - omega2 * omega2 * s2)
            - self.l3 * omega3 * omega3 * s3
            + self.l4 * omega4 * omega4 * s4
        )
        # Project onto (c3, s3) to eliminate a3*(-s3, c3):
        # L4*a4 * (-s4*c3 + c4*s3) = bx_acc*c3 + by_acc*s3
        # Note (-s4*c3 + c4*s3) = -sin(theta4 - theta3)
        alpha4 = (bx_acc * c3 + by_acc * s3) / (-self.l4 * sin_43)

        return FourBarSolution(
            crank_angle_rad=theta2,
            rocker_angle_rad=theta4,
            rocker_vel_rad_s=omega4,
            rocker_acc_rad_s2=alpha4,
            coupler_angle_rad=theta3,
            transmission_angle_rad=mu,
            crank_pin_uv_m=pin_a,
            rocker_pin_uv_m=pin_b,
        )

    def crank_angle_for_glide_dihedral(self, target_dihedral_rad: float) -> float:
        """Find the crank angle closest to downstroke-upstroke transition that matches target dihedral."""
        best_theta2 = math.pi
        best_err = 1e9
        for i in range(3600):
            t2 = (2.0 * math.pi * i) / 3600.0
            t4, _, _, _, _ = self.solve_angle_only(t2)
            err = abs(t4 - target_dihedral_rad)
            if err < best_err:
                best_err = err
                best_theta2 = t2
        return best_theta2
