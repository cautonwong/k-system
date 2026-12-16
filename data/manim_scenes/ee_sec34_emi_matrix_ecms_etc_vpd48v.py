"""Manim 1080p explainer script for Wave 9 Control/Power (KP 441-447): EMI, Matrix, ECMS, ETC, SEA, AGD, 48V VPD."""
from manim import *


class EESec34EmiEcmsVpd48vScene(Scene):
    def construct(self):
        title = Text("EE Sec34 · 电力电子 EMI、混动 ECMS 与 AI 48V 垂直供电", font_size=32, color=TEAL_B)
        subtitle = Text("KP 441–447: CM/DM EMI · Matrix Converter · PMP/ECMS · Event-Triggered · SEA · AGD · 48V VPD", font_size=17, color=GREY_B)
        subtitle.next_to(title, DOWN, buff=0.25)
        self.play(Write(title), FadeIn(subtitle))
        self.wait(1.0)
        self.play(FadeOut(title), FadeOut(subtitle))

        # 1. AI 48V VPD loss comparison
        vpd_head = Text("1. AI 算力芯片 48V 垂直供电 (VPD) 铜损对比 (1,000 A)", font_size=26, color=BLUE_B).to_edge(UP)
        b1 = Rectangle(width=1.8, height=3.2, fill_color=RED_C, fill_opacity=0.85).shift(LEFT * 2.2 + DOWN * 0.3)
        b2 = Rectangle(width=1.8, height=0.6, fill_color=GREEN_C, fill_opacity=0.85).align_to(b1, DOWN).shift(RIGHT * 2.2)
        l1 = Text("侧向供电\n450 W", font_size=20).next_to(b1, UP, buff=0.2)
        l2 = Text("垂直供电 VPD\n80 W (-82%)", font_size=20, color=GREEN_B).next_to(b2, UP, buff=0.2)
        eq = Text("P_loss = I² R_path   |   48V 较 12V 母线铜损降至 1/16", font_size=22).to_edge(DOWN)
        self.play(Write(vpd_head), GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN), FadeIn(l1), FadeIn(l2), FadeIn(eq))
        self.wait(1.5)
        self.play(FadeOut(vpd_head), FadeOut(b1), FadeOut(b2), FadeOut(l1), FadeOut(l2), FadeOut(eq))

        # 2. ECMS Hamiltonian
        ecms_head = Text("2. 庞特里亚金极小值原理 (PMP) 与 ECMS 最优能量分配", font_size=26, color=YELLOW_B).to_edge(UP)
        axes = Axes(x_range=[-3, 3, 1], y_range=[0, 4, 1], x_length=8, y_length=3.5).shift(DOWN * 0.3)
        curve = axes.plot(lambda x: 0.7 + 0.35 * (x - 0.5) ** 2, color=GREEN)
        dot = Dot(axes.c2p(0.5, 0.7), color=YELLOW, radius=0.1)
        eq2 = Text("H(x, u, λ) = ṁ_fuel(u) + s · P_bat / Q_lhv", font_size=22).to_edge(DOWN)
        self.play(Write(ecms_head), Create(axes), Create(curve), FadeIn(dot), FadeIn(eq2))
        self.wait(1.5)
