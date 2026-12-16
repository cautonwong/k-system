from manim import *
import numpy as np


class EESec11PLLVCOBandgapNoise(Scene):
    """
    K-System EE Circuits & Analog Electronics — Section 11 (KP 107-114)
    Covers:
      - Act 1 (KP 107-108): Miller Effect, Dominant-Pole Compensation & Phase Margin
      - Act 2 (KP 109-110): Class-AB Push-Pull Output, Analog Noise & LDO PSRR
      - Act 3 (KP 111-112): Type-II Charge-Pump PLL & LC-VCO Barkhausen Criterion
      - Act 4 (KP 113-114): Bandgap Zero-TC Reference & Switched-Capacitor R_eq
    """

    def construct(self):
        self.camera.background_color = "#0b1020"
        self.act_intro()
        self.act_miller_feedback()
        self.act_power_noise_ldo()
        self.act_pll_vco()
        self.act_bandgap_sc()

    def act_intro(self):
        title = Text("EE Section 11: 高频补偿、噪声、PLL、VCO 与带隙基准", font_size=34, color="#38bdf8")
        sub = Text("KP 107–114  |  从米勒极点到零温漂基准与开关电容", font_size=22, color="#93a4c8")
        sub.next_to(title, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2))
        self.wait(1.2)
        self.play(FadeOut(title), FadeOut(sub))

    def act_miller_feedback(self):
        hdr = Text("1. 米勒效应与密勒补偿 (KP 107–108)", font_size=28, color="#38bdf8").to_edge(UP)
        eq1 = MathTex(r"C_{\mathrm{in}} = C_{\mu}(1 - A_v), \quad \omega_{p1} \approx \frac{1}{R_{\mathrm{sig}} C_{\mathrm{in}}}", font_size=30, color=WHITE)
        eq2 = MathTex(r"\mathrm{PM} = 180^\circ + \angle L(j\omega_c) \ge 60^\circ", font_size=30, color="#34d399")
        eq1.next_to(hdr, DOWN, buff=0.45)
        eq2.next_to(eq1, DOWN, buff=0.3)

        axes = Axes(
            x_range=[1, 7, 1],
            y_range=[-40, 80, 20],
            x_length=7.5,
            y_length=3.0,
            axis_config={"color": "#64748b"},
        ).to_edge(DOWN, buff=0.55)
        x_lbl = Text("log10(f / Hz)", font_size=18, color="#93a4c8").next_to(axes, DOWN, buff=0.15)
        y_lbl = Text("|L(jw)| dB", font_size=18, color="#93a4c8").next_to(axes, LEFT, buff=0.15)

        uncomp = axes.plot(lambda x: 70 - 20 * max(0, x - 3.5) - 20 * max(0, x - 4.5), color="#f87171")
        comp = axes.plot(lambda x: 70 - 20 * max(0, x - 2.0) - 20 * max(0, x - 5.8), color="#34d399")
        zero_db = DashedLine(axes.c2p(1, 0), axes.c2p(7, 0), color="#fbbf24")

        self.play(Write(hdr), Write(eq1), Write(eq2))
        self.play(Create(axes), FadeIn(x_lbl), FadeIn(y_lbl), Create(zero_db))
        self.play(Create(uncomp), run_time=1.0)
        self.play(Create(comp), run_time=1.2)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in [hdr, eq1, eq2, axes, x_lbl, y_lbl, uncomp, comp, zero_db]])

    def act_power_noise_ldo(self):
        hdr = Text("2. AB类推挽功放、模拟噪声与 LDO (KP 109–110)", font_size=28, color="#a78bfa").to_edge(UP)
        bullets = VGroup(
            MathTex(r"\overline{v_n^2} = 4 k_B T R \Delta f \quad (\text{Thermal}), \quad \overline{i_n^2} = 2 q I_D \Delta f \quad (\text{Shot})", font_size=26),
            MathTex(r"S_{1/f}(f) = \frac{K_f}{C_{ox} W L \cdot f}, \quad \mathrm{SNR} = 10\log_{10}\frac{P_{\mathrm{sig}}}{P_{\mathrm{noise}}}", font_size=26),
            MathTex(r"\text{Class-AB: } V_{BB} \approx 2 V_{BE(\mathrm{on})} \Rightarrow \text{Eliminate Crossover Distortion}", font_size=25, color="#34d399"),
            MathTex(r"\mathrm{PSRR}(s) = \frac{\Delta V_{\mathrm{in}}}{\Delta V_{\mathrm{out}}} \approx \frac{1 + L_{\mathrm{LDO}}(s)}{A_{\mathrm{path}}(s)}", font_size=26, color="#38bdf8"),
        ).arrange(DOWN, buff=0.45).next_to(hdr, DOWN, buff=0.6)

        self.play(Write(hdr))
        for item in bullets:
            self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(1.2)
        self.play(FadeOut(hdr), FadeOut(bullets))

    def act_pll_vco(self):
        hdr = Text("3. 电荷泵锁相环 (CP-PLL) 与 LC-VCO (KP 111–112)", font_size=28, color="#38bdf8").to_edge(UP)
        blocks = VGroup(
            self._box("PFD + CP", "#38bdf8"),
            self._box("Loop Filter\nR1, C1, C2", "#a78bfa"),
            self._box("LC-VCO\nf0=1/(2pi*sqrt(LC))", "#34d399"),
            self._box("Divider /N", "#fbbf24"),
        ).arrange(RIGHT, buff=0.55).shift(UP * 0.8)

        arrows = VGroup(
            Arrow(blocks[0].get_right(), blocks[1].get_left(), buff=0.06, color=WHITE),
            Arrow(blocks[1].get_right(), blocks[2].get_left(), buff=0.06, color=WHITE),
            Arrow(blocks[2].get_right(), blocks[3].get_left(), buff=0.06, color=WHITE),
        )
        fb_path = VGroup(
            Line(blocks[3].get_bottom(), blocks[3].get_bottom() + DOWN * 0.7, color="#fbbf24"),
            Line(blocks[3].get_bottom() + DOWN * 0.7, blocks[0].get_bottom() + DOWN * 0.7, color="#fbbf24"),
            Arrow(blocks[0].get_bottom() + DOWN * 0.7, blocks[0].get_bottom(), buff=0.06, color="#fbbf24"),
        )

        eq = MathTex(
            r"f_0 = \frac{1}{2\pi\sqrt{LC}}, \quad g_m R_p \ge 1, \quad \omega_n = \sqrt{\frac{I_{CP} K_{VCO}}{N C_1}}",
            font_size=28,
            color="#e6ecf8",
        ).to_edge(DOWN, buff=0.9)

        self.play(Write(hdr))
        self.play(FadeIn(blocks), Create(arrows), Create(fb_path))
        self.play(Write(eq))
        self.wait(1.3)
        self.play(FadeOut(hdr), FadeOut(blocks), FadeOut(arrows), FadeOut(fb_path), FadeOut(eq))

    def act_bandgap_sc(self):
        hdr = Text("4. 零温漂带隙基准与开关电容等效电阻 (KP 113–114)", font_size=28, color="#34d399").to_edge(UP)
        eq_bg = MathTex(r"V_{\mathrm{REF}}(T) = V_{BE}(T) + \frac{R_2}{R_1} V_T \ln N \approx 1.25\,\mathrm{V}", font_size=28, color=WHITE)
        eq_sc = MathTex(r"R_{\mathrm{eq}} = \frac{1}{f_s C_S}, \quad \tau_{\mathrm{SC}} = \frac{C_I}{f_s C_S}", font_size=28, color="#38bdf8")
        eq_bg.next_to(hdr, DOWN, buff=0.35)
        eq_sc.next_to(eq_bg, DOWN, buff=0.25)

        axes = Axes(
            x_range=[-40, 125, 40],
            y_range=[0.0, 1.5, 0.3],
            x_length=7.2,
            y_length=2.8,
            axis_config={"color": "#64748b"},
        ).to_edge(DOWN, buff=0.45)

        ctat = axes.plot(lambda t: 0.68 - 0.002 * (t - 27), color="#f87171")
        ptat = axes.plot(lambda t: 0.56 + 0.002 * (t - 27), color="#34d399")
        vref = axes.plot(lambda t: 1.24 - 1.5e-6 * (t - 27) ** 2, color="#38bdf8")

        self.play(Write(hdr), Write(eq_bg), Write(eq_sc))
        self.play(Create(axes))
        self.play(Create(ctat), Create(ptat), Create(vref), run_time=1.4)
        self.wait(1.3)
        self.play(FadeOut(hdr), FadeOut(eq_bg), FadeOut(eq_sc), FadeOut(axes), FadeOut(ctat), FadeOut(ptat), FadeOut(vref))

    @staticmethod
    def _box(label, color):
        rect = RoundedRectangle(corner_radius=0.12, width=2.45, height=1.1, color=color, fill_opacity=0.14)
        txt = Text(label, font_size=18, color=WHITE).move_to(rect.get_center())
        return VGroup(rect, txt)
