"""Manim 1080p explainer script for Wave 9 Signals/DSP (KP 338-344): SAR, Fading, QFT, BCI, HRTF, SBL, Bearing."""
from manim import *


class EESec33SarFadingBearingScene(Scene):
    def construct(self):
        title = Text("EE Sec33 · SAR 成像、多径衰落与轴承包络解调", font_size=34, color=BLUE_B)
        subtitle = Text("KP 338–344: RDA/RCMC · Rayleigh/Rician · QFT · BCI CSP · HRTF · SBL · Hilbert Envelope", font_size=18, color=GREY_B)
        subtitle.next_to(title, DOWN, buff=0.25)
        self.play(Write(title), FadeIn(subtitle))
        self.wait(1.0)
        self.play(FadeOut(title), FadeOut(subtitle))

        # 1. SAR RCMC straightening
        sar_head = Text("1. SAR 距离徙动校正 (RCMC) 与方位压缩", font_size=26, color=TEAL_A).to_edge(UP)
        axes = Axes(x_range=[-3, 3, 1], y_range=[0, 3, 1], x_length=8, y_length=3.5).shift(DOWN * 0.4)
        curved = axes.plot(lambda x: 0.4 + 0.25 * x * x, color=YELLOW)
        straight = axes.plot(lambda x: 0.4, color=GREEN)
        eq1 = Text("ρ_a ≈ L_a / 2   |   R(η) ≈ R₀ + v²η² / (2R₀)", font_size=22, color=WHITE).to_edge(DOWN)
        self.play(Write(sar_head), Create(axes), Create(curved), FadeIn(eq1))
        self.wait(0.8)
        self.play(Transform(curved, straight))
        self.wait(0.8)
        self.play(FadeOut(sar_head), FadeOut(axes), FadeOut(curved), FadeOut(eq1))

        # 2. Bearing Hilbert Envelope Spectrum
        brg_head = Text("2. 轴承故障高频冲击与 Hilbert 包络谱", font_size=26, color=ORANGE).to_edge(UP)
        eq2 = Text("BPFO = (Z/2) f_r (1 − (d/D) cos α)   |   z(t) = x(t) + j H{x(t)}", font_size=22, color=WHITE).next_to(brg_head, DOWN, buff=0.4)
        bars = VGroup(*[
            Rectangle(width=0.35, height=h, fill_color=BLUE_C, fill_opacity=0.85, stroke_width=0)
            for h in [2.6, 1.8, 1.1, 0.5]
        ]).arrange(RIGHT, buff=0.9, aligned_edge=DOWN).shift(DOWN * 0.8)
        labels = VGroup(*[Text(lbl, font_size=18).next_to(bars[i], DOWN, buff=0.2) for i, lbl in enumerate(["1×BPFO", "2×BPFO", "3×BPFO", "4×BPFO"])])
        self.play(Write(brg_head), FadeIn(eq2), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeIn(labels))
        self.wait(1.5)
