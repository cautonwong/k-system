from manim import *


class EESec12SerDesDDREmbeddedBus(Scene):
    """
    K-System Video Section 12 (Nodes 206-214):
    High-Speed SerDes Channel Loss & CTLE/DFE Equalization,
    DDR Fly-by Flight-Time Skew / Write Leveling / ODT,
    and Embedded Buses (I2C Pull-Up RC & RS-485 120-Ohm Termination).
    """

    def construct(self):
        # ==================== INTRO ====================
        title = Text(
            "高速 SerDes 眼图均衡、DDR Fly-by 时序与嵌入式总线实战",
            font_size=28,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Bogatin · Johnson · Rabaey · Wakerly · Harris · 王剑宇 · 毛忠宇 · Nagy · 魏伟 · 马洪连 · 李景宏 (节点 206-214)",
            font_size=16,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.16)
        self.play(Write(title), FadeIn(sub))
        self.wait(0.6)

        # ==================== ACT 1: SERDES EYE & CTLE/DFE ====================
        sec1 = Text(
            "1. SerDes 高速信道损耗与 CTLE / DFE 均衡开眼",
            font_size=22,
            color=BLUE_B,
        ).next_to(sub, DOWN, buff=0.35).to_edge(LEFT, buff=0.6)

        eq_serdes = MathTex(
            r"H_{\text{eq}}(f) = H_{\text{ch}}(f)\cdot H_{\text{CTLE}}(f), \qquad "
            r"y_k = x_k - \sum_{i=1}^{N} h_i \hat{a}_{k-i}",
            font_size=26,
            color=BLUE_A,
        ).next_to(sec1, DOWN, buff=0.22).align_to(sec1, LEFT)

        eye_closed = Ellipse(width=1.7, height=0.35, color=RED_B).shift(RIGHT * 3.1 + UP * 0.85)
        eye_open = Ellipse(width=2.1, height=1.05, color=GREEN_B).move_to(eye_closed)
        eye_lbl = Text("CTLE + DFE 开眼", font_size=16, color=GREEN_B).next_to(eye_open, DOWN, buff=0.12)

        self.play(FadeIn(sec1), Write(eq_serdes), Create(eye_closed))
        self.play(Transform(eye_closed, eye_open), FadeIn(eye_lbl))
        self.wait(0.6)

        # ==================== ACT 2: DDR FLY-BY & ODT ====================
        sec2 = Text(
            "2. DDR4/5 Fly-by 飞行偏斜、Write Leveling 与 ODT",
            font_size=22,
            color=YELLOW_B,
        ).next_to(eq_serdes, DOWN, buff=0.40).align_to(sec1, LEFT)

        eq_ddr = MathTex(
            r"t_{\text{pd}} = \frac{L\sqrt{\varepsilon_{\text{eff}}}}{c}, \qquad "
            r"t_{\text{setup,margin}} = \frac{\text{UI}}{2} - t_{\text{DS}} - t_{\text{skew}} - t_{\text{ring}}(\Gamma_{\text{ODT}})",
            font_size=24,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, buff=0.20).align_to(sec1, LEFT)

        self.play(FadeIn(sec2), Write(eq_ddr))
        self.wait(0.6)

        # ==================== ACT 3: I2C RC & RS-485 120-OHM ====================
        sec3 = Text(
            "3. 嵌入式总线：I2C 上拉 RC 上升时间与 RS-485 120Ω 终端匹配",
            font_size=22,
            color=PURPLE_B,
        ).next_to(eq_ddr, DOWN, buff=0.40).align_to(sec1, LEFT)

        eq_bus = MathTex(
            r"\text{I}^2\text{C: } t_r \approx 0.8473\,R_p C_b \le t_{r,\max}, \qquad "
            r"\text{RS-485: } \Gamma_L = \frac{R_T - Z_0}{R_T + Z_0} = 0 \;(R_T = 120\,\Omega)",
            font_size=24,
            color=PURPLE_A,
        ).next_to(sec3, DOWN, buff=0.20).align_to(sec1, LEFT)

        footer = Text(
            "交互实验：docs/livebooks/ee-lab-serdes-ddr-bus.html · FPGA MMCM/PLL 与 XDC 时序收敛",
            font_size=17,
            color=TEAL_A,
        ).to_edge(DOWN, buff=0.32)

        self.play(FadeIn(sec3), Write(eq_bus))
        self.play(FadeIn(footer))
        self.wait(1.5)
