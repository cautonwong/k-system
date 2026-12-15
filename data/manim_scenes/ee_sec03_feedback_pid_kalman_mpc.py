"""k-system EE Manim Scene 03: Feedback Control, Kalman Covariance & MPC Horizon.

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec03_feedback_pid_kalman_mpc.py EEFeedbackKalmanMPC
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, RED_C, RIGHT, UP, WHITE, YELLOW_C,
    Axes, Create, DashedLine, FadeIn, FadeOut, MathTex, Scene, Text,
    ValueTracker, VGroup, Write, always_redraw,
)


class EEFeedbackKalmanMPC(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 03 · 反馈整定、卡尔曼估计与 MPC 约束优化",
            font="Noto Sans CJK SC",
            font_size=34,
            color=WHITE,
        ).to_edge(UP, buff=0.4)
        eq = MathTex(
            r"u(t)=K_p e + K_i\!\int e\,dt + K_d\dot{e} \;\;\longrightarrow\;\; \min_{u}\sum_{j=0}^{N-1}(x_j^\top Q x_j + u_j^\top R u_j)",
            font_size=26,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(FadeIn(title, shift=DOWN * 0.2), Write(eq), run_time=1.3)

        kp = ValueTracker(0.6)
        axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 1.5, 0.5],
            x_length=9.6,
            y_length=4.0,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65)
        ref_line = DashedLine(axes.c2p(0, 1.0), axes.c2p(10, 1.0), color=GREEN_C)
        constraint_line = DashedLine(axes.c2p(0, 1.2), axes.c2p(10, 1.2), color=RED_C)
        c_lbl = Text("MPC 硬约束上限 y_max = 1.2", font="Noto Sans CJK SC", font_size=18, color=RED_C).next_to(constraint_line, UP, buff=0.1)

        resp = always_redraw(
            lambda: axes.plot(
                lambda t: 1.0 - np.exp(-0.55 * t) * (
                    np.cos(kp.get_value() * 1.4 * t) + (0.55 / max(0.2, kp.get_value() * 1.4)) * np.sin(kp.get_value() * 1.4 * t)
                ),
                x_range=[0, 10],
                color=BLUE_C,
                stroke_width=4,
            )
        )
        lbl = always_redraw(
            lambda: Text(
                f"闭环带宽增益系数 K = {kp.get_value():.2f}（响应速度 ↔ 超调/约束裕度权衡）",
                font="Noto Sans CJK SC",
                font_size=21,
                color=ORANGE,
            ).to_edge(DOWN, buff=0.35)
        )

        self.play(Create(axes), Create(ref_line), Create(constraint_line), FadeIn(c_lbl))
        self.play(Create(resp), FadeIn(lbl))
        self.play(kp.animate.set_value(1.8), run_time=2.8)
        self.wait(0.8)
        self.play(kp.animate.set_value(0.95), run_time=2.2)
        self.wait(1.0)
        self.play(FadeOut(VGroup(title, eq, axes, ref_line, constraint_line, c_lbl, resp, lbl)))
