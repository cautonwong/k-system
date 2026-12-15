from manim import *
import numpy as np


class RLCResonanceBodeScene(Scene):
    """Hub KP visualization: Series RLC Resonance, Quality Factor Q & Bandwidth."""

    def construct(self):
        self.camera.background_color = "#0F172A"
        title = Text("RLC 串联谐振 · 品质因数 Q 与带宽", font_size=34, color="#38BDF8").to_edge(UP, buff=0.45)
        formula = MathTex(
            r"\omega_0 = \frac{1}{\sqrt{LC}}, \quad Q = \frac{\omega_0 L}{R}, \quad B = \frac{f_0}{Q}",
            font_size=30,
            color="#E2E8F0",
        ).next_to(title, DOWN, buff=0.25)
        self.play(Write(title), FadeIn(formula, shift=UP * 0.2))

        axes = Axes(
            x_range=[0.2, 2.2, 0.2],
            y_range=[0, 12, 2],
            x_length=9.2,
            y_length=4.2,
            axis_config={"color": "#94A3B8"},
        ).shift(DOWN * 0.7)
        x_lbl = axes.get_x_axis_label(MathTex(r"f / f_0", font_size=26, color="#CBD5E1"))
        y_lbl = axes.get_y_axis_label(MathTex(r"|V_C / V_s|", font_size=26, color="#CBD5E1"))
        self.play(Create(axes), FadeIn(x_lbl), FadeIn(y_lbl))

        def mag(u, q):
            return 1.0 / np.sqrt((1.0 - u**2) ** 2 + (u / q) ** 2)

        configs = [(2.0, "#22C55E", "Q = 2 (宽带/强阻尼)"), (5.0, "#F59E0B", "Q = 5"), (10.0, "#F43F5E", "Q = 10 (尖峰过压)")]
        legend = VGroup()
        for q, col, label in configs:
            curve = axes.plot(lambda u, q=q: min(mag(u, q), 11.8), x_range=[0.2, 2.2], color=col, stroke_width=3.2)
            tag = Text(label, font_size=20, color=col)
            legend.add(tag)
            self.play(Create(curve), run_time=1.1)

        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.16).to_corner(UR, buff=0.65).shift(DOWN * 1.1)
        self.play(FadeIn(legend))
        self.wait(1.5)
