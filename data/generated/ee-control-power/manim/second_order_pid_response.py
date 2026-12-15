from manim import *
import numpy as np


class SecondOrderPIDResponseScene(Scene):
    """Hub KP visualization: Damping ratio zeta & step response overshoot."""

    def construct(self):
        self.camera.background_color = "#0F172A"
        title = Text("二阶系统阻尼比 ζ 与阶跃响应超调", font_size=34, color="#38BDF8").to_edge(UP, buff=0.45)
        eq = MathTex(
            r"G(s) = \frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}, \quad M_p = e^{-\pi\zeta/\sqrt{1-\zeta^2}}",
            font_size=28,
            color="#E2E8F0",
        ).next_to(title, DOWN, buff=0.25)
        self.play(Write(title), FadeIn(eq))

        axes = Axes(
            x_range=[0, 5.0, 1.0],
            y_range=[0, 1.7, 0.5],
            x_length=9.2,
            y_length=4.0,
            axis_config={"color": "#94A3B8"},
        ).shift(DOWN * 0.7)
        ref = DashedLine(axes.c2p(0, 1.0), axes.c2p(5.0, 1.0), color="#64748B")
        self.play(Create(axes), Create(ref))

        wn = 4.0

        def step_resp(t, z):
            if z < 1.0:
                wd = wn * np.sqrt(1 - z**2)
                phi = np.arccos(z)
                return 1.0 - (np.exp(-z * wn * t) / np.sqrt(1 - z**2)) * np.sin(wd * t + phi)
            return 1.0 - np.exp(-wn * t) * (1 + wn * t)

        curves = [
            (0.2, "#F43F5E", "ζ = 0.2 (大超调 52.7%)"),
            (0.5, "#F59E0B", "ζ = 0.5 (超调 16.3%)"),
            (0.707, "#22C55E", "ζ = 0.707 (工程黄金阻尼)"),
            (1.0, "#38BDF8", "ζ = 1.0 (临界阻尼无超调)"),
        ]
        legend = VGroup()
        for z, col, lbl in curves:
            c = axes.plot(lambda t, z=z: step_resp(t, z), x_range=[0, 5.0], color=col, stroke_width=3.0)
            legend.add(Text(lbl, font_size=19, color=col))
            self.play(Create(c), run_time=0.9)

        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.14).to_corner(UR, buff=0.55).shift(DOWN * 1.15)
        self.play(FadeIn(legend))
        self.wait(1.5)
