"""k-system sample Manim scene: Fundamental Theorem of Calculus (FTC).

Render locally or via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/demo_ftc_k_system.py KSystemFTCDemo
"""

from manim import (
    BLUE_C,
    DOWN,
    FadeIn,
    FadeOut,
    GREEN_C,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    YELLOW_C,
    Axes,
    Create,
    DecimalNumber,
    MathTex,
    Rectangle,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    Write,
    always_redraw,
)


class KSystemFTCDemo(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "k-system · 微积分基本定理",
            font="Noto Sans CJK SC",
            font_size=36,
            color=WHITE,
        ).to_edge(UP, buff=0.45)
        subtitle = MathTex(
            r"F(x) = \int_0^x f(t)\,dt \;\Longrightarrow\; F'(x) = f(x)",
            font_size=32,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.22)

        self.play(FadeIn(title, shift=DOWN * 0.2), Write(subtitle), run_time=1.4)

        axes = Axes(
            x_range=[0, 4.2, 1],
            y_range=[0, 3.6, 1],
            x_length=7.8,
            y_length=3.6,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65 + LEFT * 0.6)

        func = lambda x: 0.15 * x * x + 0.5
        curve = axes.plot(func, x_range=[0, 4.0], color=BLUE_C, stroke_width=4)
        curve_label = MathTex(
            r"f(t) = 0.15t^2 + 0.5", font_size=26, color=BLUE_C
        ).next_to(axes.c2p(3.6, func(3.6)), UP, buff=0.18)

        self.play(Create(axes), Create(curve), FadeIn(curve_label), run_time=1.4)

        x_tracker = ValueTracker(1.2)
        dx = 0.45

        area = always_redraw(
            lambda: axes.get_area(
                curve,
                x_range=[0, x_tracker.get_value()],
                color=BLUE_C,
                opacity=0.35,
            )
        )
        strip = always_redraw(
            lambda: axes.get_area(
                curve,
                x_range=[x_tracker.get_value(), min(4.0, x_tracker.get_value() + dx)],
                color=YELLOW_C,
                opacity=0.65,
            )
        )

        readout_box = Rectangle(
            width=3.2, height=1.55, color="#334155", fill_color="#1E293B", fill_opacity=0.9
        ).to_corner(UP + RIGHT, buff=0.35).shift(DOWN * 1.45)

        x_lbl = MathTex("x =", font_size=26, color=WHITE)
        x_val = DecimalNumber(1.2, num_decimal_places=2, font_size=26, color=GREEN_C)
        x_val.add_updater(lambda m: m.set_value(x_tracker.get_value()))

        fx_lbl = MathTex("f(x) =", font_size=26, color=WHITE)
        fx_val = DecimalNumber(func(1.2), num_decimal_places=2, font_size=26, color=YELLOW_C)
        fx_val.add_updater(lambda m: m.set_value(func(x_tracker.get_value())))

        row1 = VGroup(x_lbl, x_val).arrange(RIGHT, buff=0.15)
        row2 = VGroup(fx_lbl, fx_val).arrange(RIGHT, buff=0.15)
        rows = VGroup(row1, row2).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(readout_box)

        self.play(FadeIn(area), FadeIn(strip), FadeIn(readout_box), FadeIn(rows), run_time=0.9)
        self.play(x_tracker.animate.set_value(3.2), run_time=3.0)
        self.wait(0.6)
        self.play(x_tracker.animate.set_value(2.0), run_time=1.8)

        takeaway = MathTex(
            r"\frac{\Delta F}{\Delta x} \approx f(x)",
            font_size=34,
            color=GREEN_C,
        ).next_to(readout_box, DOWN, buff=0.35)
        self.play(Write(takeaway), run_time=1.0)
        self.wait(1.2)
        self.play(FadeOut(*self.mobjects), run_time=0.6)
