"""k-system EE Manim Scene 02: Nyquist Sampling & s-to-z Bilinear Mapping.

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec02_nyquist_fft_zplane.py EENyquistZPlane
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, RED_C, RIGHT, UP, WHITE, YELLOW_C,
    Axes, Circle, Create, Dot, FadeIn, FadeOut, MathTex, Scene, Text,
    ValueTracker, VGroup, Write, always_redraw,
)


class EENyquistZPlane(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 02 · 奈奎斯特采样与 s→z 双线性映射",
            font="Noto Sans CJK SC",
            font_size=34,
            color=WHITE,
        ).to_edge(UP, buff=0.4)
        eq = MathTex(
            r"f_s > 2 f_{\max} \qquad \text{and} \qquad z = e^{sT} \approx \frac{1 + \frac{T}{2}s}{1 - \frac{T}{2}s}",
            font_size=28,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(FadeIn(title, shift=DOWN * 0.2), Write(eq), run_time=1.3)

        omega = ValueTracker(0.5)

        t_axes = Axes(
            x_range=[0, 6.28, 1.57],
            y_range=[-1.4, 1.4, 1],
            x_length=6.2,
            y_length=3.4,
            axis_config={"color": "#94A3B8"},
        ).to_edge(LEFT, buff=0.6).shift(DOWN * 0.65)
        sig = t_axes.plot(lambda t: np.sin(2 * t), x_range=[0, 6.28], color=BLUE_C, stroke_width=3.5)
        samples = VGroup(*[
            Dot(t_axes.c2p(t, np.sin(2 * t)), color=ORANGE, radius=0.07)
            for t in np.linspace(0, 6.28, 13)
        ])

        z_axes = Axes(
            x_range=[-1.6, 1.6, 1],
            y_range=[-1.6, 1.6, 1],
            x_length=3.8,
            y_length=3.8,
            axis_config={"color": "#94A3B8"},
        ).to_edge(RIGHT, buff=0.9).shift(DOWN * 0.65)
        unit_circle = Circle(radius=z_axes.x_length / 3.2, color=GREEN_C, stroke_width=3).move_to(z_axes.c2p(0, 0))
        z_dot = always_redraw(
            lambda: Dot(
                z_axes.c2p(0.82 * np.cos(omega.get_value()), 0.82 * np.sin(omega.get_value())),
                color=RED_C,
                radius=0.09,
            )
        )
        caption = Text(
            "左半 s 平面保形映射进 z 平面单位圆内：|z| < 1 ⇔ 因果稳定",
            font="Noto Sans CJK SC",
            font_size=22,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.35)

        self.play(Create(t_axes), Create(sig), FadeIn(samples), Create(z_axes), Create(unit_circle), FadeIn(z_dot), FadeIn(caption))
        self.play(omega.animate.set_value(2.6), run_time=3.2)
        self.wait(1.0)
        self.play(FadeOut(VGroup(title, eq, t_axes, sig, samples, z_axes, unit_circle, z_dot, caption)))
