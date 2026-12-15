from manim import *
import numpy as np


class TransmissionLineReflectionScene(Scene):
    """Hub KP visualization: High-speed PCB impedance mismatch & signal reflection."""

    def construct(self):
        self.camera.background_color = "#0F172A"
        title = Text("高速传输线 · 阻抗失配与反射系数 Γ", font_size=34, color="#38BDF8").to_edge(UP, buff=0.45)
        eq = MathTex(
            r"\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0}, \quad L_{\mathrm{crit}} \approx \frac{t_r \cdot v_p}{6}",
            font_size=30,
            color="#E2E8F0",
        ).next_to(title, DOWN, buff=0.25)
        self.play(Write(title), FadeIn(eq))

        axes = Axes(
            x_range=[0, 8, 1],
            y_range=[0, 2.2, 0.5],
            x_length=9.2,
            y_length=4.0,
            axis_config={"color": "#94A3B8"},
        ).shift(DOWN * 0.7)
        self.play(Create(axes))

        # Matched (Gamma=0) vs Mismatched ringing (Gamma=+0.5)
        t_vals = np.linspace(0, 8, 400)
        matched = axes.plot(lambda t: 1.0 - np.exp(-3.0 * t), x_range=[0, 8], color="#22C55E", stroke_width=3.2)
        ringing = axes.plot(
            lambda t: 1.0 - np.exp(-0.55 * t) * (np.cos(3.6 * t) + 0.15 * np.sin(3.6 * t)),
            x_range=[0, 8],
            color="#F43F5E",
            stroke_width=3.2,
        )
        lbl_m = Text("匹配终端 (Z_L = Z_0, Γ = 0)", font_size=20, color="#22C55E").to_corner(UR, buff=0.6).shift(DOWN * 1.2)
        lbl_r = Text("失配振铃 (Z_L > Z_0, Γ = +0.5)", font_size=20, color="#F43F5E").next_to(lbl_m, DOWN, aligned_edge=LEFT)
        self.play(Create(matched), FadeIn(lbl_m), run_time=1.2)
        self.play(Create(ringing), FadeIn(lbl_r), run_time=1.4)
        self.wait(1.5)
