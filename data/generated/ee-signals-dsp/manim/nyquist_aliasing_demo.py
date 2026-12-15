from manim import *
import numpy as np


class NyquistAliasingScene(Scene):
    """Hub KP visualization: Nyquist-Shannon sampling theorem & spectral aliasing."""

    def construct(self):
        self.camera.background_color = "#0F172A"
        title = Text("奈奎斯特采样定理 · 频谱混叠演示", font_size=34, color="#38BDF8").to_edge(UP, buff=0.45)
        eq = MathTex(
            r"f_s > 2 f_{\max}, \quad f_{\mathrm{alias}} = |f_{\mathrm{sig}} - k f_s|",
            font_size=30,
            color="#E2E8F0",
        ).next_to(title, DOWN, buff=0.25)
        self.play(Write(title), FadeIn(eq))

        axes = Axes(
            x_range=[0, 1.0, 0.1],
            y_range=[-1.4, 1.4, 0.5],
            x_length=9.6,
            y_length=4.0,
            axis_config={"color": "#94A3B8"},
        ).shift(DOWN * 0.7)
        self.play(Create(axes))

        # True 7 Hz signal sampled at 10 Hz -> aliases to -3 Hz (3 Hz inverted)
        true_wave = axes.plot(lambda t: np.sin(2 * np.pi * 7 * t), x_range=[0, 1.0], color="#38BDF8", stroke_width=2.5)
        alias_wave = axes.plot(lambda t: -np.sin(2 * np.pi * 3 * t), x_range=[0, 1.0], color="#F43F5E", stroke_width=3.2)
        dots = VGroup(*[
            Dot(axes.c2p(n / 10.0, np.sin(2 * np.pi * 7 * n / 10.0)), color="#FACC15", radius=0.07)
            for n in range(11)
        ])

        self.play(Create(true_wave), run_time=1.2)
        self.play(LaggedStartMap(FadeIn, dots, lag_ratio=0.08))
        self.play(Create(alias_wave), run_time=1.3)
        note = Text("蓝: 真实 7kHz  |  黄点: fs=10kHz 采样  |  红: 混叠假频 3kHz", font_size=20, color="#FDE047").to_edge(DOWN, buff=0.35)
        self.play(FadeIn(note))
        self.wait(1.5)
