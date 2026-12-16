"""k-system EE Manim Scene 18: Nonlinear SMC, ADRC ESO, SiC/GaN LLC ZVS, Grid-Forming LCL & BMS EKF.

Covers Wave 5 Capstone nodes 415-419:
- 415: Lyapunov Stability, Sliding-Mode Control (SMC) & Feedback Linearization
- 416: Adaptive Control (MRAC / STR) & Active Disturbance Rejection Control (ADRC / ESO)
- 417: Wide-Bandgap (SiC / GaN) High-Frequency Soft-Switching (ZVS/ZCS) & LLC Resonant Converter
- 418: Grid-Tied Inverter SRF-PLL, LCL Active Damping & Grid-Forming (VSG) Control
- 419: Battery Management System (BMS) 2RC Modeling, EKF SOC Estimation & Active Balancing

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec18_smc_adrc_llc_grid_bms.py EESMCADRCLLCGridBMS
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, PURPLE_C, RED_C, RIGHT, TEAL_C, UP, WHITE, YELLOW_C,
    Axes, Create, DashedLine, Dot, FadeIn, FadeOut, Line, MathTex, Polygon,
    Scene, Text, ValueTracker, VGroup, Write, always_redraw,
)


class EESMCADRCLLCGridBMS(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 18 · 滑模控制、ADRC、LLC 谐振与并网/BMS 封顶",
            font="Noto Sans CJK SC",
            font_size=28,
            color=WHITE,
        ).to_edge(UP, buff=0.32)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)

        # ------------------------------------------------------------------
        # Act 1: Lyapunov Stability & Sliding-Mode Control (SMC) Phase Portrait
        # ------------------------------------------------------------------
        smc_eq = MathTex(
            r"s = \dot{e} + \lambda e = 0 \quad|\quad "
            r"V(s) = \tfrac{1}{2}s^2,\ \dot{V} = s\dot{s} \le -\eta|s| < 0",
            font_size=25,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(smc_eq), run_time=1.0)

        ax_s = Axes(
            x_range=[-3.0, 3.0, 1.0],
            y_range=[-3.5, 3.5, 1.0],
            x_length=8.8,
            y_length=3.6,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65)

        lam = 1.2
        slide_line = ax_s.plot(
            lambda e: -lam * e,
            x_range=[-2.6, 2.6, 0.05],
            color=ORANGE,
            stroke_width=3.5,
        )
        band_upper = ax_s.plot(
            lambda e: -lam * e + 0.45,
            x_range=[-2.3, 2.6, 0.05],
            color=PURPLE_C,
            stroke_width=1.6,
        )
        band_lower = ax_s.plot(
            lambda e: -lam * e - 0.45,
            x_range=[-2.6, 2.3, 0.05],
            color=PURPLE_C,
            stroke_width=1.6,
        )

        # Simulated reaching + sliding trajectory
        dt = 0.02
        e_val, ed_val = 2.4, 1.4
        pts = [ax_s.c2p(e_val, ed_val)]
        for _ in range(180):
            s_val = ed_val + lam * e_val
            sw = np.clip(s_val / 0.35, -1.0, 1.0)
            u_val = -lam * ed_val - 3.6 * sw
            e_val += ed_val * dt
            ed_val += u_val * dt
            pts.append(ax_s.c2p(np.clip(e_val, -2.9, 2.9), np.clip(ed_val, -3.4, 3.4)))

        traj = VGroup(*[
            Line(pts[i], pts[i + 1], color=TEAL_C, stroke_width=3.2)
            for i in range(len(pts) - 1)
        ])
        act1_lbl = Text(
            "趋近段有限时间撞击滑模面 s=0，边界层 sat(s/Φ) 消除高频抖振并保持鲁棒不变性",
            font="Noto Sans CJK SC",
            font_size=19,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.32)

        self.play(Create(ax_s), Create(slide_line), Create(band_upper), Create(band_lower), FadeIn(act1_lbl))
        self.play(Create(traj), run_time=2.2)
        self.wait(0.4)
        self.play(FadeOut(VGroup(ax_s, slide_line, band_upper, band_lower, traj, act1_lbl, smc_eq)))

        # ------------------------------------------------------------------
        # Act 2: ADRC Extended State Observer (ESO) Total Disturbance Tracking
        # ------------------------------------------------------------------
        eso_eq = MathTex(
            r"\dot{z}_3 = \beta_3(y - z_1) \to f(x,w,t) \quad|\quad "
            r"u = \frac{u_0 - z_3}{b_0},\ \beta_1=3\omega_o,\ \beta_2=3\omega_o^2,\ \beta_3=\omega_o^3",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(eso_eq), run_time=1.0)

        ax_e = Axes(
            x_range=[0, 6.0, 1.0],
            y_range=[-2.5, 2.5, 1.0],
            x_length=9.2,
            y_length=3.4,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65)

        dist_true = ax_e.plot(
            lambda t: 1.4 * np.sin(1.4 * t) + 0.65 * (1.0 if t > 2.2 else 0.0),
            x_range=[0.0, 5.9, 0.03],
            color=RED_C,
            stroke_width=3.2,
        )
        eso_est = ax_e.plot(
            lambda t: (1.0 - np.exp(-4.5 * t)) * (
                1.38 * np.sin(1.4 * t - 0.09) + 0.65 * (1.0 - np.exp(-5.0 * max(0.0, t - 2.2))) * (1.0 if t > 2.2 else 0.0)
            ),
            x_range=[0.0, 5.9, 0.03],
            color=GREEN_C,
            stroke_width=3.2,
        )
        act2_lbl = Text(
            "扩张状态观测器 (ESO) 将未建模动态与外扰归并为总扰动 f 并实时前馈抵消",
            font="Noto Sans CJK SC",
            font_size=19,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.32)

        self.play(Create(ax_e), FadeIn(act2_lbl))
        self.play(Create(dist_true), Create(eso_est), run_time=2.2)
        self.wait(0.4)
        self.play(FadeOut(VGroup(ax_e, dist_true, eso_est, act2_lbl, eso_eq)))

        # ------------------------------------------------------------------
        # Act 3: SiC/GaN LLC Resonant Converter FHA Gain M(f_n, Q, L_n) & ZVS
        # ------------------------------------------------------------------
        llc_eq = MathTex(
            r"M(f_n, Q, L_n) = \frac{1}{\sqrt{\left[1+\frac{1}{L_n}\left(1-\frac{1}{f_n^2}\right)\right]^2"
            r" + Q^2\left(f_n-\frac{1}{f_n}\right)^2}}",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.16)
        self.play(Write(llc_eq), run_time=1.0)

        ax_l = Axes(
            x_range=[0.4, 1.6, 0.2],
            y_range=[0.0, 2.2, 0.5],
            x_length=9.2,
            y_length=3.35,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.72)

        ln_val = 5.0

        def llc_m(fn: float, q_val: float) -> float:
            t1 = 1.0 + (1.0 / ln_val) * (1.0 - 1.0 / (fn * fn))
            t2 = q_val * (fn - 1.0 / fn)
            return float(min(2.15, 1.0 / np.sqrt(t1 * t1 + t2 * t2)))

        c_q1 = ax_l.plot(lambda f: llc_m(f, 0.20), x_range=[0.44, 1.58, 0.01], color=BLUE_C, stroke_width=2.8)
        c_q2 = ax_l.plot(lambda f: llc_m(f, 0.40), x_range=[0.44, 1.58, 0.01], color=TEAL_C, stroke_width=3.6)
        c_q3 = ax_l.plot(lambda f: llc_m(f, 0.80), x_range=[0.44, 1.58, 0.01], color=PURPLE_C, stroke_width=2.8)
        res_line = DashedLine(ax_l.c2p(1.0, 0.0), ax_l.c2p(1.0, 2.15), color=ORANGE)
        zvs_split = DashedLine(ax_l.c2p(0.76, 0.0), ax_l.c2p(0.76, 2.15), color=RED_C)
        zvs_shade = Polygon(
            ax_l.c2p(0.76, 0.0), ax_l.c2p(1.58, 0.0), ax_l.c2p(1.58, 2.15), ax_l.c2p(0.76, 2.15),
            fill_color=GREEN_C, fill_opacity=0.10, stroke_width=0,
        )

        fn_trk = ValueTracker(1.25)
        op_dot = always_redraw(
            lambda: Dot(ax_l.c2p(fn_trk.get_value(), llc_m(fn_trk.get_value(), 0.40)), color=YELLOW_C, radius=0.09)
        )
        act3_lbl = Text(
            "SiC/GaN 高频 LLC：谐振点 f_n=1 增益恒为 1，峰值右侧感性区实现全负载原边 ZVS",
            font="Noto Sans CJK SC",
            font_size=19,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.32)

        self.play(FadeIn(zvs_shade), Create(ax_l), Create(res_line), Create(zvs_split), FadeIn(act3_lbl))
        self.play(Create(c_q1), Create(c_q2), Create(c_q3), FadeIn(op_dot), run_time=1.8)
        self.play(fn_trk.animate.set_value(0.84), run_time=1.8)
        self.wait(0.4)
        self.play(FadeOut(VGroup(zvs_shade, ax_l, res_line, zvs_split, c_q1, c_q2, c_q3, op_dot, act3_lbl, llc_eq)))

        # ------------------------------------------------------------------
        # Act 4: Grid-Tied LCL Active Damping & BMS 2RC EKF SOC Convergence
        # ------------------------------------------------------------------
        bms_eq = MathTex(
            r"f_{\text{crit}} = \frac{f_s}{6}\ (\text{LCL 有源阻尼}) \quad|\quad "
            r"\hat{x}_{k|k} = \hat{x}_{k|k-1} + K_k\left(V_t - \text{OCV}(\hat{z}) + I R_0 + V_1 + V_2\right)",
            font_size=21,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(bms_eq), run_time=1.0)

        ax_b = Axes(
            x_range=[0, 10.0, 2.0],
            y_range=[40, 100, 20],
            x_length=9.2,
            y_length=3.4,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65)

        soc_true = ax_b.plot(lambda t: 82.0 - 2.6 * t, x_range=[0, 9.8, 0.1], color=GREEN_C, stroke_width=3.4)
        soc_ah = ax_b.plot(lambda t: 94.0 - 3.3 * t, x_range=[0, 9.8, 0.1], color=RED_C, stroke_width=2.6)
        soc_ekf = ax_b.plot(
            lambda t: (82.0 - 2.6 * t) + 12.0 * np.exp(-0.95 * t) + 0.6 * np.sin(3.0 * t) * np.exp(-0.4 * t),
            x_range=[0, 9.8, 0.08],
            color=TEAL_C,
            stroke_width=3.6,
        )
        act4_lbl = Text(
            "储能并网 (LCL 阻尼 / VSG) 与 BMS 2RC EKF：实时消除初值误差与安时积分漂移",
            font="Noto Sans CJK SC",
            font_size=19,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.32)

        self.play(Create(ax_b), FadeIn(act4_lbl))
        self.play(Create(soc_true), Create(soc_ah), Create(soc_ekf), run_time=2.2)
        self.wait(0.8)
