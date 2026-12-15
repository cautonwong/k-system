"""k-system EE Manim Scene 01: RLC Transient -> Phasor -> Laplace s-Plane.

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec01_rlc_phasor_laplace.py EERLCPhasorLaplace
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, RED_C, RIGHT, UP, WHITE, YELLOW_C,
    Axes, Create, Dot, FadeIn, FadeOut, Line, MathTex, Scene, Text,
    ValueTracker, VGroup, Write, always_redraw,
)


class EERLCPhasorLaplace(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 01 · RLC 阻尼响应与 s 域极点地形",
            font="Noto Sans CJK SC",
            font_size=34,
            color=WHITE,
        ).to_edge(UP, buff=0.4)
        eq = MathTex(
            r"L\frac{d^2i}{dt^2}+R\frac{di}{dt}+\frac{1}{C}i=0 \;\Longleftrightarrow\; s = -\zeta\omega_n \pm j\omega_n\sqrt{1-\zeta^2}",
            font_size=28,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(FadeIn(title, shift=DOWN * 0.2), Write(eq), run_time=1.3)

        zeta = ValueTracker(0.15)

        t_axes = Axes(
            x_range=[0, 10, 2],
            y_range=[-1.2, 1.4, 0.5],
            x_length=6.4,
            y_length=3.6,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).to_edge(LEFT, buff=0.65).shift(DOWN * 0.65)
        t_lbl = Text("时域单位脉冲/阶跃振荡", font="Noto Sans CJK SC", font_size=20, color=BLUE_C).next_to(t_axes, UP, buff=0.15)

        s_axes = Axes(
            x_range=[-2.2, 0.6, 1],
            y_range=[-1.8, 1.8, 1],
            x_length=4.4,
            y_length=3.6,
            axis_config={"color": "#94A3B8"},
        ).to_edge(RIGHT, buff=0.65).shift(DOWN * 0.65)
        s_lbl = Text("复平面 s 域共轭极点", font="Noto Sans CJK SC", font_size=20, color=GREEN_C).next_to(s_axes, UP, buff=0.15)

        curve = always_redraw(
            lambda: t_axes.plot(
                lambda t: np.exp(-zeta.get_value() * t) * np.cos(np.sqrt(max(0.01, 1 - zeta.get_value() ** 2)) * t),
                x_range=[0, 10],
                color=BLUE_C,
                stroke_width=3.5,
            )
        )

        poles = always_redraw(
            lambda: VGroup(
                Dot(s_axes.c2p(-zeta.get_value(), np.sqrt(max(0.0, 1 - zeta.get_value() ** 2))), color=RED_C, radius=0.09),
                Dot(s_axes.c2p(-zeta.get_value(), -np.sqrt(max(0.0, 1 - zeta.get_value() ** 2))), color=RED_C, radius=0.09),
            )
        )
        zeta_text = always_redraw(
            lambda: Text(
                f"阻尼比 ζ = {zeta.get_value():.2f}",
                font="Noto Sans CJK SC",
                font_size=22,
                color=ORANGE,
            ).to_edge(DOWN, buff=0.35)
        )

        self.play(Create(t_axes), Create(s_axes), FadeIn(t_lbl), FadeIn(s_lbl))
        self.play(Create(curve), FadeIn(poles), FadeIn(zeta_text))
        self.play(zeta.animate.set_value(0.707), run_time=3.0)
        self.wait(0.8)
        self.play(zeta.animate.set_value(0.98), run_time=2.0)
        self.wait(1.0)
        self.play(FadeOut(VGroup(title, eq, t_axes, s_axes, t_lbl, s_lbl, curve, poles, zeta_text)))
