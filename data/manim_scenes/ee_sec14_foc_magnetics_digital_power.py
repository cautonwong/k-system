"""k-system EE Manim Scene 14: PMSM FOC, Power Magnetics (Steinmetz) & Boost PFC / Digital Power Control.

Covers nodes 405-414 (Isolated Topologies, SSA Small-Signal Modeling, PWM Loop Compensation,
Slope Compensation, SVPWM/Inverters, Soft-Switching LLC & Boost PFC, H-inf Robust Control,
PMSM FOC Clarke/Park Decoupling, Power Magnetics Air-Gap & Steinmetz Loss, Digital Power Control).

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec14_foc_magnetics_digital_power.py EEFOCMagneticsDigitalPower
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, PURPLE_C, RED_C, RIGHT, TEAL_C, UP, WHITE, YELLOW_C,
    Arrow, Axes, Circle, Create, DashedLine, FadeIn, FadeOut, MathTex, RegularPolygon,
    Scene, Text, ValueTracker, VGroup, Write, always_redraw,
)


class EEFOCMagneticsDigitalPower(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        # ------------------------------------------------------------------
        # Act 1: PMSM FOC Clarke/Park (abc -> alpha-beta -> dq) & SVPWM Hexagon
        # ------------------------------------------------------------------
        title = Text(
            "电子工程主线 14 · PMSM FOC 矢量调制、磁性元件损耗与数字 PFC",
            font="Noto Sans CJK SC",
            font_size=30,
            color=WHITE,
        ).to_edge(UP, buff=0.35)

        foc_eq = MathTex(
            r"\begin{bmatrix} i_d \\ i_q \end{bmatrix}"
            r"=\begin{bmatrix} \cos\theta_e & \sin\theta_e \\ -\sin\theta_e & \cos\theta_e \end{bmatrix}"
            r"\begin{bmatrix} i_\alpha \\ i_\beta \end{bmatrix}"
            r"\quad|\quad |V_{\text{ref}}|_{\max}=\frac{V_{dc}}{\sqrt{3}}",
            font_size=24,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)

        self.play(FadeIn(title, shift=DOWN * 0.2), Write(foc_eq), run_time=1.2)

        center = DOWN * 0.75
        hex_r = 2.05
        hexagon = RegularPolygon(n=6, radius=hex_r, color="#64748B", stroke_width=2.5).move_to(center)
        lin_circle = Circle(radius=hex_r * np.sqrt(3) / 2.0, color=PURPLE_C, stroke_width=2.0).move_to(center)

        theta = ValueTracker(0.35)

        def make_foc_vectors() -> VGroup:
            ang = theta.get_value()
            d_end = center + 1.55 * np.array([np.cos(ang), np.sin(ang), 0.0])
            q_end = center + 1.55 * np.array([-np.sin(ang), np.cos(ang), 0.0])
            v_ang = ang + 0.95
            v_end = center + 1.62 * np.array([np.cos(v_ang), np.sin(v_ang), 0.0])
            d_arr = Arrow(center, d_end, buff=0, color=RED_C, stroke_width=3.5)
            q_arr = Arrow(center, q_end, buff=0, color=GREEN_C, stroke_width=3.5)
            v_arr = Arrow(center, v_end, buff=0, color=ORANGE, stroke_width=4.5)
            return VGroup(d_arr, q_arr, v_arr)

        foc_vecs = always_redraw(make_foc_vectors)
        act1_lbl = always_redraw(
            lambda: Text(
                f"电角度 θ_e = {np.degrees(theta.get_value()) % 360:5.1f}° · SVPWM 扇区 "
                f"{int(((np.degrees(theta.get_value() + 0.95) % 360) // 60) + 1)} · d-q 旋转解耦",
                font="Noto Sans CJK SC",
                font_size=20,
                color=TEAL_C,
            ).to_edge(DOWN, buff=0.35)
        )

        self.play(Create(hexagon), Create(lin_circle), FadeIn(foc_vecs), FadeIn(act1_lbl))
        self.play(theta.animate.set_value(0.35 + 2.0 * np.pi), run_time=3.0)
        self.wait(0.4)
        self.play(FadeOut(VGroup(hexagon, lin_circle, foc_vecs, act1_lbl, foc_eq)))

        # ------------------------------------------------------------------
        # Act 2: Power Magnetics Air-Gap Inductance & Steinmetz Core Loss
        # ------------------------------------------------------------------
        mag_eq = MathTex(
            r"L=\frac{N^2}{\mathcal{R}_c+\mathcal{R}_g}\approx\frac{\mu_0 N^2 A_e}{l_g}"
            r"\quad|\quad P_v = k\,f^\alpha\,B_{\text{ac}}^\beta",
            font_size=26,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(mag_eq), run_time=1.0)

        ax_m = Axes(
            x_range=[0.02, 0.22, 0.04],
            y_range=[0, 5.0, 1.0],
            x_length=9.2,
            y_length=3.5,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.75)

        p_core_curve = ax_m.plot(
            lambda b: min(4.9, 145.0 * (b ** 2.70)),
            x_range=[0.02, 0.21, 0.004],
            color=ORANGE,
            stroke_width=3.2,
        )
        p_cu_curve = ax_m.plot(
            lambda b: min(4.9, 0.0085 / (b ** 2)),
            x_range=[0.045, 0.21, 0.004],
            color=GREEN_C,
            stroke_width=3.2,
        )
        p_tot_curve = ax_m.plot(
            lambda b: min(4.9, 145.0 * (b ** 2.70) + 0.0085 / (b ** 2)),
            x_range=[0.045, 0.21, 0.004],
            color=PURPLE_C,
            stroke_width=4.0,
        )
        opt_line = DashedLine(ax_m.c2p(0.115, 0.0), ax_m.c2p(0.115, 4.8), color=TEAL_C)
        act2_lbl = Text(
            "铁损 P_core ∝ B_ac^β 与铜损 P_cu ∝ 1/B_ac² 折中：最佳磁密 B_opt ≈ 115 mT",
            font="Noto Sans CJK SC",
            font_size=20,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.35)

        self.play(Create(ax_m), Create(p_core_curve), Create(p_cu_curve), Create(p_tot_curve), Create(opt_line), FadeIn(act2_lbl))
        self.wait(1.6)
        self.play(FadeOut(VGroup(ax_m, p_core_curve, p_cu_curve, p_tot_curve, opt_line, act2_lbl, mag_eq)))

        # ------------------------------------------------------------------
        # Act 3: Boost PFC Input Current Shaping & Digital Delay Phase Erosion
        # ------------------------------------------------------------------
        pfc_eq = MathTex(
            r"D(t)=1-\frac{|v_{\text{in}}(t)|}{V_{dc}},\quad"
            r"\text{PF}=\frac{\cos\varphi_1}{\sqrt{1+\text{THD}_i^2}}\quad|\quad"
            r"\Delta\phi_{\text{dig}}=-\omega_c\left(T_{\text{comp}}+\frac{T_s}{2}\right)",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(pfc_eq), run_time=1.0)

        h3_amp = ValueTracker(0.28)
        ax_p = Axes(
            x_range=[0, 2.0 * np.pi, np.pi / 2.0],
            y_range=[-1.4, 1.4, 0.7],
            x_length=9.2,
            y_length=3.5,
            axis_config={"color": "#94A3B8", "include_numbers": False},
        ).shift(DOWN * 0.75)

        v_curve = ax_p.plot(
            lambda x: 1.0 * np.sin(x),
            x_range=[0, 2.0 * np.pi, 0.04],
            color=ORANGE,
            stroke_width=2.5,
        )
        i_pfc_curve = always_redraw(
            lambda: ax_p.plot(
                lambda x: 0.95 * np.sin(x) - h3_amp.get_value() * np.sin(3.0 * x),
                x_range=[0, 2.0 * np.pi, 0.04],
                color=TEAL_C if h3_amp.get_value() < 0.08 else RED_C,
                stroke_width=3.6,
            )
        )
        act3_lbl = always_redraw(
            lambda: Text(
                f"Boost PFC 输入电流整形 · 3次谐波 = {h3_amp.get_value() * 100:4.1f}% · "
                f"PF ≈ {1.0 / np.sqrt(1.0 + h3_amp.get_value() ** 2):.4f}",
                font="Noto Sans CJK SC",
                font_size=20,
                color=GREEN_C if h3_amp.get_value() < 0.08 else RED_C,
            ).to_edge(DOWN, buff=0.35)
        )

        self.play(Create(ax_p), Create(v_curve), Create(i_pfc_curve), FadeIn(act3_lbl))
        self.wait(0.6)
        self.play(h3_amp.animate.set_value(0.025), run_time=2.5)
        self.wait(1.0)
        self.play(FadeOut(VGroup(title, pfc_eq, ax_p, v_curve, i_pfc_curve, act3_lbl)))
