"""k-system EE Manim Scene 10: Power Electronics DC-DC Volt-Second Balance, SSA & Slope Compensation.

Covers nodes 401-414 (Discrete Z-domain, Power Switches, Buck/Boost CCM-DCM,
Isolated Topologies, State-Space Averaging, Type II/III Compensation,
Peak Current-Mode Subharmonic Oscillation & Slope Compensation m_a > 0.5 m_2,
SVPWM/FOC, Magnetics, and Digital Power Control).

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec10_power_dcdc_ssa_slope.py EEPowerDCDCSSASlope
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, RED_C, RIGHT, TEAL_C, UP, WHITE, YELLOW_C,
    Axes, Create, DashedLine, FadeIn, FadeOut, MathTex, Scene, Text,
    ValueTracker, VGroup, Write, always_redraw,
)


class EEPowerDCDCSSASlope(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        # ------------------------------------------------------------------
        # Act 1: Volt-Second Balance & State-Space Averaging (SSA)
        # ------------------------------------------------------------------
        title = Text(
            "电子工程主线 10 · 开关电源伏秒平衡、SSA 小信号与斜坡补偿",
            font="Noto Sans CJK SC",
            font_size=32,
            color=WHITE,
        ).to_edge(UP, buff=0.35)

        ssa_eq = MathTex(
            r"\langle v_L \rangle_{T_s}=0 \;\;\Rightarrow\;\; M(D)=\frac{V_o}{V_{in}} \quad|\quad"
            r"\dot{\hat{x}}=A\hat{x}+B\hat{u}+\big[(A_1-A_2)X+(B_1-B_2)U\big]\hat{d}",
            font_size=24,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)

        self.play(FadeIn(title, shift=DOWN * 0.2), Write(ssa_eq), run_time=1.2)

        duty = ValueTracker(0.35)
        ax_i = Axes(
            x_range=[0, 3.0, 1.0],
            y_range=[0, 2.2, 0.5],
            x_length=9.6,
            y_length=3.6,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.7)

        def buck_inductor_wave(t: float, d: float) -> float:
            frac = t - np.floor(t)
            ripple = 0.85 * d * (1.0 - d) / 0.25
            i_avg = 1.05
            if frac <= d:
                return i_avg - 0.5 * ripple + ripple * (frac / max(d, 1e-3))
            return i_avg + 0.5 * ripple - ripple * ((frac - d) / max(1.0 - d, 1e-3))

        i_curve = always_redraw(
            lambda: ax_i.plot(
                lambda t: buck_inductor_wave(t, duty.get_value()),
                x_range=[0, 3.0, 0.01],
                color=TEAL_C,
                stroke_width=3.5,
            )
        )
        avg_line = DashedLine(ax_i.c2p(0, 1.05), ax_i.c2p(3.0, 1.05), color=GREEN_C)
        act1_lbl = always_redraw(
            lambda: Text(
                f"Buck CCM 电感电流 i_L(t) · 占空比 D = {duty.get_value():.2f}（伏秒平衡：上升面积 = 下降面积）",
                font="Noto Sans CJK SC",
                font_size=20,
                color=ORANGE,
            ).to_edge(DOWN, buff=0.35)
        )

        self.play(Create(ax_i), Create(avg_line), Create(i_curve), FadeIn(act1_lbl))
        self.play(duty.animate.set_value(0.68), run_time=2.2)
        self.wait(0.6)
        self.play(FadeOut(VGroup(ax_i, avg_line, i_curve, act1_lbl, ssa_eq)))

        # ------------------------------------------------------------------
        # Act 2: Peak Current-Mode Subharmonic Oscillation & Slope Compensation
        # ------------------------------------------------------------------
        slope_eq = MathTex(
            r"\Delta i_L[n+1] = -\frac{m_2 - m_a}{m_1 + m_a}\,\Delta i_L[n] \quad"
            r"\Longrightarrow\quad m_a > \frac{1}{2} m_2 \;\; (\text{全占空比稳定})",
            font_size=26,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(slope_eq), run_time=1.0)

        # Ratio k = m_a / m_2 swept from 0.0 (unstable at D=0.65) to 0.75 (stable)
        ma_ratio = ValueTracker(0.0)
        ax_s = Axes(
            x_range=[0, 6.0, 1.0],
            y_range=[-0.8, 0.8, 0.4],
            x_length=9.6,
            y_length=3.6,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.7)
        zero_line = DashedLine(ax_s.c2p(0, 0.0), ax_s.c2p(6.0, 0.0), color="#64748B")

        def perturb_wave(t: float, k_ma: float) -> float:
            # At D = 0.65: m2 / m1 = D / (1 - D) = 0.65 / 0.35 = 1.857
            d = 0.65
            m1 = 1.0
            m2 = d / (1.0 - d)
            ma = k_ma * m2
            alpha = -(m2 - ma) / (m1 + ma)
            n = int(np.floor(t))
            frac = t - n
            v0 = 0.18 * (alpha ** n)
            v1 = 0.18 * (alpha ** (n + 1))
            val = v0 + (v1 - v0) * frac
            return float(np.clip(val, -0.78, 0.78))

        pert_curve = always_redraw(
            lambda: ax_s.plot(
                lambda t: perturb_wave(t, ma_ratio.get_value()),
                x_range=[0, 6.0, 0.02],
                color=RED_C if ma_ratio.get_value() < 0.35 else BLUE_C,
                stroke_width=3.8,
            )
        )

        def status_text() -> Text:
            k = ma_ratio.get_value()
            d = 0.65
            m2 = d / (1.0 - d)
            ma = k * m2
            alpha = -(m2 - ma) / (1.0 + ma)
            state = "次谐波发散振荡 (|α|>1)" if abs(alpha) >= 1.0 else "扰动收敛稳定 (|α|<1)"
            col = RED_C if abs(alpha) >= 1.0 else GREEN_C
            return Text(
                f"D = 0.65 · 补偿斜率 m_a / m_2 = {k:.2f} · 递推根 α = {alpha:+.2f} · {state}",
                font="Noto Sans CJK SC",
                font_size=20,
                color=col,
            ).to_edge(DOWN, buff=0.35)

        act2_lbl = always_redraw(status_text)

        self.play(Create(ax_s), Create(zero_line), Create(pert_curve), FadeIn(act2_lbl))
        self.wait(0.8)
        self.play(ma_ratio.animate.set_value(0.65), run_time=3.0)
        self.wait(1.0)
        self.play(FadeOut(VGroup(title, slope_eq, ax_s, zero_line, pert_curve, act2_lbl)))
