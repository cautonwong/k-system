from manim import *


class EESec08CMOSTransmissionLineSIPI(Scene):
    def construct(self):
        title = Text(
            "CMOS 物理功耗、高速传输线反射、PDN 与 SerDes/DDR 实战",
            font_size=30,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Baker Ch.10-16 · Bogatin · 王剑宇 · 毛忠宇 · Nagy · 汤勇明 · 魏伟 (节点 201-214)",
            font_size=19,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(title), FadeIn(sub))

        eq1 = MathTex(
            r"\text{CMOS: } P_{\text{dyn}} = \alpha C_L V_{DD}^2 f, \quad "
            r"V_M = \frac{V_{DD} - |V_{tp}| + r V_{tn}}{1 + r}",
            font_size=28,
            color=BLUE_B,
        ).shift(UP * 1.25)

        eq2 = MathTex(
            r"\text{Transmission Line: } Z_0 = \sqrt{\frac{L}{C}}, \quad "
            r"\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0}, \quad "
            r"L > \frac{\lambda_{\text{knee}}}{6}",
            font_size=28,
            color=YELLOW_B,
        ).next_to(eq1, DOWN, buff=0.42)

        eq3 = MathTex(
            r"\text{PDN: } Z_{\text{target}} = \frac{V_{DD} \cdot \text{Ripple\%}}{\Delta I_{\max}}, \quad "
            r"f_0 = \frac{1}{2\pi\sqrt{L_{\text{ESL}} C}}",
            font_size=28,
            color=GREEN_B,
        ).next_to(eq2, DOWN, buff=0.42)

        eq4 = MathTex(
            r"\text{SerDes \& DDR: } \text{CTLE + DFE + FFE} \;\Rightarrow\; "
            r"\text{Eye Margin}, \quad \text{Fly-by + Write Leveling + ODT}",
            font_size=25,
            color=PURPLE_B,
        ).next_to(eq3, DOWN, buff=0.42)

        self.play(Write(eq1))
        self.wait(0.7)
        self.play(Write(eq2))
        self.wait(0.7)
        self.play(Write(eq3))
        self.wait(0.7)
        self.play(Write(eq4))
        self.wait(1.5)
