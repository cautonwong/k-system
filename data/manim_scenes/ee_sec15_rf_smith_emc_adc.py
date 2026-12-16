from manim import *
import numpy as np


class EESec15RFSmithEMCADC(Scene):
    """
    K-System EE Circuits & Analog Electronics — Section 15 (KP 115-119)
    Covers:
      - Act 1 (KP 115): RF Transmission Lines, Smith Chart Conformal Mapping & S-Parameters
      - Act 2 (KP 116): LNA, Mixer & Friis Noise Figure Cascade
      - Act 3 (KP 117 & 119): EMC Common-Mode Return Loop & PCB Thermal Resistance Chain
      - Act 4 (KP 118): High-Speed Precision ADC (SAR / Sigma-Delta) ENOB & Noise Shaping
    """

    def construct(self):
        self.camera.background_color = "#0b1020"
        self.act_intro()
        self.act_smith_chart()
        self.act_friis_cascade()
        self.act_emc_and_pcb_thermal()
        self.act_adc_enob_noise_shaping()

    def act_intro(self):
        title = Text("EE Section 15: 射频 Smith 圆图、Friis 噪声、EMC 与高速 ADC", font_size=32, color="#38bdf8")
        sub = Text("KP 115–119  |  从微波阻抗匹配到混合信号系统落地", font_size=22, color="#93a4c8")
        sub.next_to(title, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2))
        self.wait(1.2)
        self.play(FadeOut(title), FadeOut(sub))

    def act_smith_chart(self):
        hdr = Text("1. Smith 圆图阻抗匹配与 S 参数 (KP 115)", font_size=28, color="#38bdf8").to_edge(UP)
        eq1 = MathTex(
            r"\Gamma = \frac{z_L - 1}{z_L + 1} = S_{11}, \quad \mathrm{VSWR} = \frac{1 + |\Gamma|}{1 - |\Gamma|}",
            font_size=28,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.35)

        center = LEFT * 2.2 + DOWN * 0.65
        radius = 2.0
        outer = Circle(radius=radius, color="#64748b", stroke_width=2.5).move_to(center)
        r1_circle = Circle(radius=radius / 2.0, color="#38bdf8", stroke_width=2.0).move_to(
            center + RIGHT * (radius / 2.0)
        )
        g1_circle = Circle(radius=radius / 2.0, color="#a78bfa", stroke_width=1.8, stroke_opacity=0.8).move_to(
            center + LEFT * (radius / 2.0)
        )
        real_axis = Line(center + LEFT * radius, center + RIGHT * radius, color="#64748b", stroke_width=1.5)

        # Load z_L = 0.5 + j0.5 -> Gamma = (-0.5+0.5j)/(1.5+0.5j) = -0.2 + 0.4j
        z_load = complex(0.5, 0.5)
        gamma_l = (z_load - 1) / (z_load + 1)
        p_load = center + RIGHT * (gamma_l.real * radius) + UP * (gamma_l.imag * radius)
        # Intermediate point on r=1 or g=1 circle -> match to center
        p_mid = center + LEFT * (0.25 * radius) + UP * (0.43 * radius)

        dot_load = Dot(p_load, color="#f87171", radius=0.09)
        dot_mid = Dot(p_mid, color="#fbbf24", radius=0.08)
        dot_match = Dot(center, color="#34d399", radius=0.09)

        arc1 = CurvedArrow(p_load, p_mid, angle=0.45, color="#fbbf24", stroke_width=3)
        arc2 = CurvedArrow(p_mid, center, angle=-0.55, color="#34d399", stroke_width=3)

        lbl_load = Text("zL (失配负载)", font_size=18, color="#f87171").next_to(dot_load, UP + LEFT, buff=0.12)
        lbl_match = Text("z0 = 1 (匹配中心)", font_size=18, color="#34d399").next_to(dot_match, DOWN, buff=0.18)

        notes = VGroup(
            Text("L 型匹配两步走:", font_size=22, color="#38bdf8"),
            Text("1) 并联电抗沿等电导圆 g=const 移动", font_size=19, color="#fbbf24"),
            Text("2) 串联电抗沿等电阻圆 r=const 归心", font_size=19, color="#34d399"),
            MathTex(r"\mathrm{RL} = -20\log_{10}|S_{11}|\,\mathrm{dB}", font_size=26, color="#e6ecf8"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28).shift(RIGHT * 3.1 + DOWN * 0.4)

        self.play(Write(hdr), Write(eq1))
        self.play(Create(outer), Create(real_axis), Create(r1_circle), Create(g1_circle))
        self.play(FadeIn(dot_load), Write(lbl_load), FadeIn(notes))
        self.play(Create(arc1), FadeIn(dot_mid), run_time=0.9)
        self.play(Create(arc2), FadeIn(dot_match), Write(lbl_match), run_time=0.9)
        self.wait(1.1)
        self.play(
            *[
                FadeOut(m)
                for m in [
                    hdr, eq1, outer, r1_circle, g1_circle, real_axis,
                    dot_load, dot_mid, dot_match, arc1, arc2, lbl_load, lbl_match, notes,
                ]
            ]
        )

    def act_friis_cascade(self):
        hdr = Text("2. LNA、混频器与 Friis 噪声系数级联 (KP 116)", font_size=28, color="#a78bfa").to_edge(UP)
        eq = MathTex(
            r"F_{\mathrm{tot}} = F_1 + \frac{F_2 - 1}{G_1} + \frac{F_3 - 1}{G_1 G_2}, \quad \mathrm{NF} = 10\log_{10}(F)",
            font_size=28,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.35)

        blocks = VGroup(
            self._box("Stage 1: LNA\nNF1 = 1.5 dB\nG1 = 20 dB", "#34d399"),
            self._box("Stage 2: Mixer\nNF2 = 10 dB\nG2 = -6 dB", "#fbbf24"),
            self._box("Stage 3: IF Amp\nNF3 = 6 dB\nG3 = 25 dB", "#38bdf8"),
        ).arrange(RIGHT, buff=0.85).shift(UP * 0.1)

        arrows = VGroup(
            Arrow(blocks[0].get_right(), blocks[1].get_left(), buff=0.08, color=WHITE),
            Arrow(blocks[1].get_right(), blocks[2].get_left(), buff=0.08, color=WHITE),
        )

        # Bar comparison: F1=1.41, (F2-1)/G1 = 9/100 = 0.09, (F3-1)/(G1*G2) = 2.98/25.1 = 0.12
        summary = VGroup(
            MathTex(r"F_1 = 1.41 \quad (87\%\text{ 总噪声})", font_size=24, color="#34d399"),
            MathTex(r"\frac{F_2 - 1}{G_1} = 0.09 \quad (\text{被 } G_1=100 \text{ 压制})", font_size=24, color="#fbbf24"),
            MathTex(r"F_{\mathrm{tot}} \approx 1.62 \Rightarrow \mathrm{NF}_{\mathrm{tot}} \approx 2.1\,\mathrm{dB}", font_size=26, color="#38bdf8"),
        ).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.55)

        self.play(Write(hdr), Write(eq))
        self.play(FadeIn(blocks), Create(arrows))
        for item in summary:
            self.play(FadeIn(item, shift=UP * 0.15), run_time=0.65)
        self.wait(1.2)
        self.play(FadeOut(hdr), FadeOut(eq), FadeOut(blocks), FadeOut(arrows), FadeOut(summary))

    def act_emc_and_pcb_thermal(self):
        hdr = Text("3. EMC 共模回流环路与 PCB 热阻模型 (KP 117 & 119)", font_size=28, color="#fbbf24").to_edge(UP)

        # Left panel: EMC return loop
        left_box = RoundedRectangle(width=5.4, height=3.8, corner_radius=0.15, color="#38bdf8", fill_opacity=0.06).shift(
            LEFT * 3.1 + DOWN * 0.35
        )
        left_title = Text("回流路径与共模辐射 (EMC)", font_size=20, color="#38bdf8").next_to(left_box.get_top(), DOWN, buff=0.2)

        sig_line = Line(LEFT * 5.0 + UP * 0.2, LEFT * 1.2 + UP * 0.2, color="#34d399", stroke_width=4)
        gnd_left = Line(LEFT * 5.0 + DOWN * 0.7, LEFT * 3.4 + DOWN * 0.7, color="#94a3b8", stroke_width=4)
        gnd_right = Line(LEFT * 2.8 + DOWN * 0.7, LEFT * 1.2 + DOWN * 0.7, color="#94a3b8", stroke_width=4)
        slot_lbl = Text("地平面跨缝!", font_size=16, color="#f87171").move_to(LEFT * 3.1 + DOWN * 0.7)
        detour = VMobject(color="#f87171", stroke_width=3).set_points_as_corners([
            LEFT * 2.8 + DOWN * 0.7,
            LEFT * 2.8 + DOWN * 1.5,
            LEFT * 3.4 + DOWN * 1.5,
            LEFT * 3.4 + DOWN * 0.7,
        ])
        emc_eq = MathTex(r"E_{\mathrm{CM}} \propto \frac{f \cdot I_{\mathrm{CM}} \cdot L}{r}", font_size=24, color="#fbbf24").next_to(
            left_box.get_bottom(), UP, buff=0.25
        )

        # Right panel: PCB thermal chain
        right_box = RoundedRectangle(width=5.4, height=3.8, corner_radius=0.15, color="#f87171", fill_opacity=0.06).shift(
            RIGHT * 3.1 + DOWN * 0.35
        )
        right_title = Text("热阻网络与混合信号接地 (PCB)", font_size=20, color="#f87171").next_to(right_box.get_top(), DOWN, buff=0.2)
        therm_eq = MathTex(
            r"T_J = T_A + P_D (\theta_{JC} + \theta_{CS} + \theta_{SA})",
            font_size=22,
            color=WHITE,
        ).move_to(RIGHT * 3.1 + UP * 0.25)
        pcb_notes = VGroup(
            Text("• 统一完整地平面 + 功能分区布局", font_size=18, color="#34d399"),
            Text("• 去耦电容最小环路电感 L_loop", font_size=18, color="#38bdf8"),
            Text("• 散热过孔阵列降低 θ_JA", font_size=18, color="#fbbf24"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).move_to(RIGHT * 3.1 + DOWN * 1.05)

        self.play(Write(hdr))
        self.play(Create(left_box), Write(left_title), Create(right_box), Write(right_title))
        self.play(Create(sig_line), Create(gnd_left), Create(gnd_right), Write(slot_lbl), Create(detour), Write(emc_eq))
        self.play(Write(therm_eq), FadeIn(pcb_notes))
        self.wait(1.3)
        self.play(
            *[
                FadeOut(m)
                for m in [
                    hdr, left_box, left_title, sig_line, gnd_left, gnd_right, slot_lbl, detour, emc_eq,
                    right_box, right_title, therm_eq, pcb_notes,
                ]
            ]
        )

    def act_adc_enob_noise_shaping(self):
        hdr = Text("4. 高速精密 ADC: ENOB 与 Σ-Δ 噪声整形 (KP 118)", font_size=28, color="#34d399").to_edge(UP)
        eq1 = MathTex(
            r"\mathrm{SNR}_{\mathrm{ideal}} = 6.02 N + 1.76\,\mathrm{dB}, \quad \mathrm{ENOB} = \frac{\mathrm{SNDR} - 1.76}{6.02}",
            font_size=26,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.32)
        eq2 = MathTex(
            r"\mathrm{NTF}(z) = (1 - z^{-1})^L \Rightarrow \text{推高量化噪声至带外}",
            font_size=24,
            color="#38bdf8",
        ).next_to(eq1, DOWN, buff=0.22)

        axes = Axes(
            x_range=[0, 1.0, 0.25],
            y_range=[-110, 0, 20],
            x_length=7.6,
            y_length=2.8,
            axis_config={"color": "#64748b"},
        ).to_edge(DOWN, buff=0.45)
        x_lbl = Text("f / (fs/2)  (归一化频率)", font_size=17, color="#93a4c8").next_to(axes, DOWN, buff=0.14)
        y_lbl = Text("PSD (dBFS)", font_size=17, color="#93a4c8").next_to(axes, LEFT, buff=0.12)

        # Flat Nyquist quantization floor vs 2nd-order Sigma-Delta noise shaping
        flat_noise = axes.plot(lambda x: -62, x_range=[0.02, 1.0], color="#94a3b8")
        shaped_noise = axes.plot(
            lambda x: max(-108, -28 + 40 * np.log10(max(0.015, np.sin(np.pi * x / 2)))),
            x_range=[0.02, 1.0],
            color="#34d399",
        )
        bw_line = DashedLine(axes.c2p(0.15, -110), axes.c2p(0.15, 0), color="#fbbf24")
        bw_lbl = Text("信号通带 f_B", font_size=16, color="#fbbf24").next_to(axes.c2p(0.15, -10), RIGHT, buff=0.1)

        self.play(Write(hdr), Write(eq1), Write(eq2))
        self.play(Create(axes), FadeIn(x_lbl), FadeIn(y_lbl))
        self.play(Create(flat_noise), Create(bw_line), Write(bw_lbl), run_time=0.9)
        self.play(Create(shaped_noise), run_time=1.3)
        self.wait(1.3)
        self.play(
            *[
                FadeOut(m)
                for m in [hdr, eq1, eq2, axes, x_lbl, y_lbl, flat_noise, shaped_noise, bw_line, bw_lbl]
            ]
        )

    @staticmethod
    def _box(label, color):
        rect = RoundedRectangle(corner_radius=0.12, width=2.7, height=1.35, color=color, fill_opacity=0.14)
        txt = Text(label, font_size=17, color=WHITE).move_to(rect.get_center())
        return VGroup(rect, txt)
