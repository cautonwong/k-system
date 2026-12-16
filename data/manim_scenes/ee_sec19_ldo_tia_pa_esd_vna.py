from manim import *
import numpy as np


class EESec19LDOTIAPAESDVNA(Scene):
    """
    K-System EE Circuits & Analog Electronics — Section 19 (KP 120-125)
    Covers:
      - Act 1 (KP 120): LDO PSRR 3-Region Roll-off & Load-Step Transient Droop
      - Act 2 (KP 121-122): Photodiode TIA Feedback Capacitance Compensation & Phase Margin
      - Act 3 (KP 123): RF PA Efficiency Classes (A/B/E) & Doherty 6 dB Back-Off Peak
      - Act 4 (KP 124): IEC 61000-4-2 ESD Clamp Path (TVS + Series R + Low-Inductance Ground)
      - Act 5 (KP 125): VNA 12-Term Error Model & SOLT Calibration Reference Plane Shift
    """

    def construct(self):
        self.camera.background_color = "#0b1020"
        self.act_intro()
        self.act_ldo_psrr_transient()
        self.act_tia_compensation()
        self.act_rf_pa_efficiency()
        self.act_esd_clamp_path()
        self.act_vna_solt_calibration()

    def act_intro(self):
        title = Text("EE Section 19: LDO、光电 TIA、射频 PA、ESD 与 VNA 校准", font_size=30, color="#38bdf8")
        sub = Text("KP 120–125  |  工业级模拟前端、射频功率与精密测试实战", font_size=22, color="#93a4c8")
        sub.next_to(title, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2))
        self.wait(1.1)
        self.play(FadeOut(title), FadeOut(sub))

    def act_ldo_psrr_transient(self):
        hdr = Text("1. LDO PSRR 频响与负载阶跃瞬态跌落 (KP 120)", font_size=28, color="#38bdf8").to_edge(UP)
        eq = MathTex(
            r"\Delta V_{\mathrm{droop}} \approx \frac{\Delta I_{\mathrm{LOAD}}}{2\pi f_{\mathrm{UGF}} C_{\mathrm{OUT}}} + \Delta I_{\mathrm{LOAD}} R_{\mathrm{ESR}}",
            font_size=28,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.3)

        ax_psrr = Axes(
            x_range=[1, 7, 1],
            y_range=[0, 90, 30],
            x_length=5.2,
            y_length=3.1,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 3.1 + DOWN * 0.9)
        lbl_p = Text("PSRR (dB) vs log10(f)", font_size=18, color="#93a4c8").next_to(ax_psrr, UP, buff=0.15)

        def psrr_curve(x):
            f = 10 ** x
            loop = 80 - 20 * np.log10(np.hypot(1.0, f / 1.5e3))
            hf = 22 + 12 * np.exp(-((x - 6.0) ** 2) / 0.9)
            return float(np.clip(10 * np.log10(10 ** (loop / 10) + 10 ** (hf / 10)), 10, 86))

        g_psrr = ax_psrr.plot(psrr_curve, x_range=[1, 7], color="#38bdf8", stroke_width=3)

        ax_step = Axes(
            x_range=[0, 10, 2],
            y_range=[-50, 20, 25],
            x_length=5.2,
            y_length=3.1,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(RIGHT * 3.1 + DOWN * 0.9)
        lbl_s = Text("负载阶跃瞬态 ΔV_OUT(t) [mV]", font_size=18, color="#93a4c8").next_to(ax_step, UP, buff=0.15)

        def step_curve(t):
            if t < 1.5:
                return 0.0
            dt = t - 1.5
            return float(-42.0 * np.exp(-0.65 * dt) * np.sin(1.4 * dt) - 8.0 * np.exp(-1.8 * dt))

        g_step = ax_step.plot(step_curve, x_range=[0, 10], color="#34d399", stroke_width=3)
        zero_line = DashedLine(
            ax_step.c2p(0, 0), ax_step.c2p(10, 0), color="#fbbf24", stroke_width=1.5
        )

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax_psrr), Write(lbl_p), Create(ax_step), Write(lbl_s), Create(zero_line))
        self.play(Create(g_psrr), Create(g_step), run_time=1.3)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in [hdr, eq, ax_psrr, lbl_p, g_psrr, ax_step, lbl_s, g_step, zero_line]])

    def act_tia_compensation(self):
        hdr = Text("2. 光电二极管 TIA 反馈电容 C_F 相位裕度补偿 (KP 121–122)", font_size=26, color="#34d399").to_edge(UP)
        eq = MathTex(
            r"C_F \approx \sqrt{\frac{C_S}{2\pi R_F f_{\mathrm{GBW}}}}, \quad f_{-3\mathrm{dB}} \approx \sqrt{\frac{f_{\mathrm{GBW}}}{2\pi R_F C_S}}",
            font_size=28,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.3)

        ax = Axes(
            x_range=[3, 8, 1],
            y_range=[0, 100, 20],
            x_length=7.2,
            y_length=3.4,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 1.4 + DOWN * 0.9)

        g_aol = ax.plot(lambda x: float(np.clip(100 - 20 * (x - 3), 0, 100)), x_range=[3, 8], color="#38bdf8", stroke_width=3)
        g_ng_uncomp = ax.plot(
            lambda x: float(np.clip(20 * np.log10(np.hypot(1.0, (10 ** x) / 6.3e4)), 0, 95)),
            x_range=[3, 7.6],
            color="#f87171",
            stroke_width=2.5,
        )
        g_ng_comp = ax.plot(
            lambda x: float(np.clip(20 * np.log10(np.hypot(1.0, (10 ** x) / 6.3e4) / np.hypot(1.0, (10 ** x) / 2.5e6)), 0, 95)),
            x_range=[3, 8],
            color="#34d399",
            stroke_width=3,
        )

        notes = VGroup(
            Text("A_OL 开环增益 (-20 dB/dec)", font_size=18, color="#38bdf8"),
            Text("未补偿 1/β: 40 dB/dec 闭合振荡", font_size=18, color="#f87171"),
            Text("加 C_F 后: 拉平噪声增益, PM≈65°", font_size=18, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28).shift(RIGHT * 4.2 + DOWN * 0.6)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), FadeIn(notes))
        self.play(Create(g_aol), Create(g_ng_uncomp), run_time=1.0)
        self.play(Create(g_ng_comp), run_time=1.0)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in [hdr, eq, ax, g_aol, g_ng_uncomp, g_ng_comp, notes]])

    def act_rf_pa_efficiency(self):
        hdr = Text("3. 射频 PA 效率分级与 Doherty 6 dB 回退峰值 (KP 123)", font_size=26, color="#fbbf24").to_edge(UP)
        eq = MathTex(
            r"\mathrm{PAE} = \frac{P_{\mathrm{out}} - P_{\mathrm{in}}}{P_{\mathrm{DC}}} = \eta_D\left(1 - \frac{1}{G}\right)",
            font_size=28,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.3)

        ax = Axes(
            x_range=[-12, 0, 3],
            y_range=[0, 100, 25],
            x_length=7.4,
            y_length=3.4,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 1.2 + DOWN * 0.9)

        g_a = ax.plot(lambda x: 50.0 * (10 ** (x / 10)), x_range=[-12, 0], color="#f87171", stroke_width=2.5)
        g_b = ax.plot(lambda x: 78.5 * (10 ** (x / 20)), x_range=[-12, 0], color="#38bdf8", stroke_width=2.8)

        def doherty(x):
            v = 10 ** (x / 20)
            if v <= 0.5:
                return float(78.5 * (v / 0.5))
            return float(78.5 * (v * v) / (1.5 * v - 0.5))

        g_doh = ax.plot(doherty, x_range=[-12, 0], color="#34d399", stroke_width=3.2)
        obo6 = DashedLine(ax.c2p(-6, 0), ax.c2p(-6, 90), color="#fbbf24", stroke_width=1.6)
        lbl6 = Text("6 dB 回退双峰", font_size=18, color="#fbbf24").next_to(ax.c2p(-6, 82), UP, buff=0.1)

        legend = VGroup(
            Text("Doherty (λ/4 有源负载牵引)", font_size=18, color="#34d399"),
            Text("Class B (峰值 78.5%)", font_size=18, color="#38bdf8"),
            Text("Class A (峰值 50%)", font_size=18, color="#f87171"),
            Text("配合 DPD 校正 AM-AM/AM-PM", font_size=18, color="#a78bfa"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).shift(RIGHT * 4.3 + DOWN * 0.6)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), Create(obo6), Write(lbl6), FadeIn(legend))
        self.play(Create(g_a), Create(g_b), Create(g_doh), run_time=1.3)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in [hdr, eq, ax, g_a, g_b, g_doh, obo6, lbl6, legend]])

    def act_esd_clamp_path(self):
        hdr = Text("4. IEC 61000-4-2 纳秒级 ESD 钳位与泄放路径 (KP 124)", font_size=26, color="#f87171").to_edge(UP)
        eq = MathTex(
            r"\Delta V_L = L_{\mathrm{trace}} \frac{di}{dt} \quad (30\,\mathrm{A}/1\,\mathrm{ns} \times 5\,\mathrm{nH} = 150\,\mathrm{V}!)",
            font_size=26,
            color="#fbbf24",
        ).next_to(hdr, DOWN, buff=0.3)

        b_port = self._box("I/O 接口\n±8 kV ESD", "#f87171")
        b_tvs = self._box("TVS 阵列\n直通低感接地", "#34d399")
        b_rser = self._box("串联限流 R_ser\n(220–330 Ω)", "#fbbf24")
        b_ic = self._box("核心 IC 引脚\n片内二级钳位", "#38bdf8")

        row = VGroup(b_port, b_tvs, b_rser, b_ic).arrange(RIGHT, buff=0.55).shift(UP * 0.15)
        arrs = VGroup(
            Arrow(b_port.get_right(), b_tvs.get_left(), buff=0.06, color=WHITE),
            Arrow(b_tvs.get_right(), b_rser.get_left(), buff=0.06, color=WHITE),
            Arrow(b_rser.get_right(), b_ic.get_left(), buff=0.06, color=WHITE),
        )
        gnd_box = self._box("主参考地 / 机壳地 (多过孔直连)", "#34d399").next_to(b_tvs, DOWN, buff=1.1)
        shunt_arr = Arrow(b_tvs.get_bottom(), gnd_box.get_top(), buff=0.08, color="#34d399", stroke_width=5)
        shunt_lbl = Text("95% 瞬态大电流就近泄放", font_size=18, color="#34d399").next_to(shunt_arr, RIGHT, buff=0.2)

        self.play(Write(hdr), Write(eq))
        self.play(FadeIn(row), Create(arrs))
        self.play(FadeIn(gnd_box), Create(shunt_arr), Write(shunt_lbl))
        self.wait(1.1)
        self.play(*[FadeOut(m) for m in [hdr, eq, row, arrs, gnd_box, shunt_arr, shunt_lbl]])

    def act_vna_solt_calibration(self):
        hdr = Text("5. VNA 十二项误差与 SOLT 校准参考面推移 (KP 125)", font_size=26, color="#a78bfa").to_edge(UP)
        eq = MathTex(
            r"\mathrm{DANL} = -174\,\mathrm{dBm/Hz} + \mathrm{NF}_{\mathrm{SA}} + 10\log_{10}(\mathrm{RBW})",
            font_size=26,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.3)

        steps = VGroup(
            self._box("S: Short\n短路 (Γ=-1)", "#38bdf8"),
            self._box("O: Open\n开路 (Γ=+1)", "#34d399"),
            self._box("L: Load\n50 Ω 匹配 (Γ=0)", "#fbbf24"),
            self._box("T: Thru\n双口直通 (S21=1)", "#a78bfa"),
        ).arrange(RIGHT, buff=0.45).shift(UP * 0.05)

        foot = Text(
            "SOLT 求解误差矩阵 → 将参考面精确推至 DUT 端口 → 消除电缆损耗与失配误差",
            font_size=20,
            color="#e6ecf8",
        ).to_edge(DOWN, buff=0.8)

        self.play(Write(hdr), Write(eq))
        self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in steps], lag_ratio=0.22))
        self.play(Write(foot))
        self.wait(1.3)
        self.play(*[FadeOut(m) for m in [hdr, eq, steps, foot]])

    @staticmethod
    def _box(label, color):
        rect = RoundedRectangle(corner_radius=0.14, width=2.45, height=1.2, color=color, fill_color="#131b31", fill_opacity=0.92)
        txt = Text(label, font_size=17, color=WHITE).move_to(rect.get_center())
        return VGroup(rect, txt)
