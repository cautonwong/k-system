from manim import *


class EESec07AnalogBJTMOSFeedback(Scene):
    """K-System EE Sec 07 (KP 81, 101-114):
    PN Junction, BJT/MOSFET Transconductance, Miller Compensation,
    Negative Feedback Phase Margin, Bandgap Reference, VCO & Charge-Pump PLL.
    """

    def construct(self):
        title = Text(
            "模拟 IC 核心：晶体管跨导、米勒补偿、带隙基准与锁相环 (PLL)",
            font_size=30,
            color=BLUE_B,
        ).to_edge(UP)
        sub = Text(
            "Sedra Ch.3-14 + AoE/x-Chapters + Razavi PLL + Agarwal MIT 6.002 + 李国林/Malvino",
            font_size=18,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(title), FadeIn(sub))

        # Act 1: BJT & MOSFET Small-Signal Transconductance
        act1_lbl = Text("1. BJT 与 MOSFET 小信号跨导与本征增益", font_size=22, color=TEAL_B).shift(UP * 1.55)
        eq1 = MathTex(
            r"g_{m,\mathrm{BJT}} = \frac{I_C}{V_T}, \quad "
            r"g_{m,\mathrm{MOS}} = \mu_n C_{ox}\frac{W}{L}(V_{GS}-V_{th}) = \frac{2 I_D}{V_{OV}}",
            font_size=28,
            color=YELLOW_B,
        ).next_to(act1_lbl, DOWN, buff=0.25)
        eq2 = MathTex(
            r"A_{v0} = -g_m (R_D \parallel r_o), \quad C_{\mathrm{in}} = C_{gs} + C_{gd}(1 + g_m R_D)",
            font_size=28,
            color=GREEN_B,
        ).next_to(eq1, DOWN, buff=0.32)
        self.play(FadeIn(act1_lbl), Write(eq1))
        self.wait(0.8)
        self.play(Write(eq2))
        self.wait(1.0)
        self.play(FadeOut(act1_lbl), FadeOut(eq1), FadeOut(eq2))

        # Act 2: Negative Feedback, Phase Margin & Barkhausen Oscillation
        act2_lbl = Text("2. 负反馈相位裕度、米勒极点分裂与巴克豪森起振准则", font_size=22, color=TEAL_B).shift(UP * 1.55)
        eq3 = MathTex(
            r"A_f(s) = \frac{A(s)}{1 + \beta A(s)}, \quad \mathrm{PM} = 180^\circ + \angle T(j\omega_u) \ge 60^\circ",
            font_size=28,
            color=YELLOW_B,
        ).next_to(act2_lbl, DOWN, buff=0.25)
        eq4 = MathTex(
            r"|L(j\omega_0)| \ge 1, \quad \angle L(j\omega_0) = 180^\circ \;\Longrightarrow\; \omega_0 = \frac{1}{\sqrt{LC}}",
            font_size=28,
            color=ORANGE,
        ).next_to(eq3, DOWN, buff=0.32)
        self.play(FadeIn(act2_lbl), Write(eq3))
        self.wait(0.8)
        self.play(Write(eq4))
        self.wait(1.0)
        self.play(FadeOut(act2_lbl), FadeOut(eq3), FadeOut(eq4))

        # Act 3: Bandgap Reference, Switched-Capacitor & Charge-Pump PLL
        act3_lbl = Text("3. 零温漂带隙基准、开关电容与 Type-II 电荷泵锁相环", font_size=22, color=TEAL_B).shift(UP * 1.55)
        eq5 = MathTex(
            r"V_{\mathrm{REF}} = V_{BE} + K \cdot V_T \ln N \approx 1.22\,\mathrm{V}, \quad "
            r"R_{\mathrm{eq}} = \frac{1}{f_s C_S}",
            font_size=28,
            color=GREEN_B,
        ).next_to(act3_lbl, DOWN, buff=0.25)
        eq6 = MathTex(
            r"G_{\mathrm{OL}}(s) = \frac{I_{CP}}{2\pi}\frac{K_{\mathrm{VCO}}}{N s}\left(R_1 + \frac{1}{s C_1}\right), \quad "
            r"\omega_n = \sqrt{\frac{I_{CP} K_{\mathrm{VCO}}}{2\pi N C_1}}",
            font_size=26,
            color=BLUE_A,
        ).next_to(eq5, DOWN, buff=0.35)
        self.play(FadeIn(act3_lbl), Write(eq5))
        self.wait(0.8)
        self.play(Write(eq6))
        self.wait(1.5)
