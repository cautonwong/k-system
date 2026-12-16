from manim import *
import numpy as np


class EESec23SCCMFBChopperTIADCLayout(Scene):
    """
    K-System EE Circuits & Analog Electronics — Section 23 (KP 126-132)
    Covers:
      - Act 1 (KP 126): Switched-Capacitor S/H, Clock Feedthrough, Charge Injection & kT/C Noise
      - Act 2 (KP 127): Fully Differential Op-Amp (FDA), SC-CMFB Loop & Slew-Rate Boosting
      - Act 3 (KP 128): Gilbert Cell IIP3 Intercept & Fractional-N PLL MASH Delta-Sigma Noise Shaping
      - Act 4 (KP 129-130): Chopper Stabilization 1/f Up-Conversion & Pipelined/TI-ADC Skew Calibration
      - Act 5 (KP 131-132): Common-Centroid / Guard-Ring Layout Matching & High-CMTI Digital Isolation
    """

    def construct(self):
        self.camera.background_color = "#0b1020"
        self.act_intro()
        self.act_sc_ktc_feedthrough()
        self.act_fda_cmfb_slew()
        self.act_gilbert_fracn_pll()
        self.act_chopper_tiadc()
        self.act_layout_isolation()

    def act_intro(self):
        title = Text(
            "EE Section 23: 开关电容、FDA/CMFB、Fractional-N、斩波与版图隔离",
            font_size=28,
            color="#38bdf8",
        )
        sub = Text(
            "KP 126–132  |  模拟与混合信号集成电路进阶实战",
            font_size=22,
            color="#93a4c8",
        )
        sub.next_to(title, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2))
        self.wait(1.1)
        self.play(FadeOut(title), FadeOut(sub))

    def act_sc_ktc_feedthrough(self):
        hdr = Text("1. 开关电容采样保持：时钟馈通、电荷注入与 kT/C 噪声 (KP 126)", font_size=26, color="#38bdf8").to_edge(UP)
        eq = MathTex(
            r"v_{n,\mathrm{rms}} = \sqrt{\frac{kT}{C_S}}, \quad \Delta V_{\mathrm{ft}} = -V_{\mathrm{DD}}\frac{C_{\mathrm{ov}}}{C_{\mathrm{ov}}+C_S}",
            font_size=26,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.28)

        ax_wave = Axes(
            x_range=[0, 10, 2],
            y_range=[0.4, 1.2, 0.2],
            x_length=5.3,
            y_length=3.0,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 3.1 + DOWN * 0.9)
        lbl_w = Text("S/H 关断瞬间台阶跌落 V_hold(t)", font_size=17, color="#93a4c8").next_to(ax_wave, UP, buff=0.14)

        def sh_raw(t):
            if t < 3.5:
                return 0.90
            dt = t - 3.5
            return float(0.74 + 0.16 * np.exp(-2.8 * dt) + 0.03 * np.exp(-1.1 * dt) * np.sin(5.0 * dt))

        def sh_bottom(t):
            if t < 3.5:
                return 0.90
            return 0.89

        g_raw = ax_wave.plot(sh_raw, x_range=[0, 10], color="#f87171", stroke_width=3)
        g_bot = ax_wave.plot(sh_bottom, x_range=[0, 10], color="#34d399", stroke_width=3)

        ax_ktc = Axes(
            x_range=[-1, 2, 1],
            y_range=[0.5, 2.6, 0.7],
            x_length=5.1,
            y_length=3.0,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(RIGHT * 3.1 + DOWN * 0.9)
        lbl_k = Text("log10(v_n [μV]) vs log10(C_S [pF])", font_size=17, color="#93a4c8").next_to(ax_ktc, UP, buff=0.14)

        def ktc_log(x):
            c_val = (10 ** x) * 1e-12
            vn_uV = np.sqrt(1.380649e-23 * 300.0 / c_val) * 1e6
            return float(np.log10(vn_uV))

        g_ktc = ax_ktc.plot(ktc_log, x_range=[-1, 2], color="#fbbf24", stroke_width=3)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax_wave), Write(lbl_w), Create(ax_ktc), Write(lbl_k))
        self.play(Create(g_raw), Create(g_bot), Create(g_ktc), run_time=1.3)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in [hdr, eq, ax_wave, lbl_w, g_raw, g_bot, ax_ktc, lbl_k, g_ktc]])

    def act_fda_cmfb_slew(self):
        hdr = Text("2. 全差分运放 (FDA)、SC-CMFB 与动态压摆率增强 (KP 127)", font_size=26, color="#34d399").to_edge(UP)
        eq = MathTex(
            r"V_{\mathrm{CM}} = \frac{V_{\mathrm{out}+}+V_{\mathrm{out}-}}{2} \to V_{\mathrm{CM,ref}}, \quad \mathrm{SR} = \frac{I_{\mathrm{tail}} + I_{\mathrm{boost}}}{C_c}",
            font_size=25,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.28)

        b_in = self._box("差分输入对\n+ AB类压摆增强", "#38bdf8")
        b_fda = self._box("全差分折叠共源\n+ Gain Boosting", "#34d399")
        b_cmfb = self._box("SC-CMFB 共模环路\nPM >= 60 deg", "#fbbf24")
        row = VGroup(b_in, b_fda, b_cmfb).arrange(RIGHT, buff=0.75).shift(UP * 0.15)
        arr1 = Arrow(b_in.get_right(), b_fda.get_left(), color=WHITE, buff=0.08)
        arr2 = Arrow(b_fda.get_right(), b_cmfb.get_left(), color="#fbbf24", buff=0.08)
        fb_arc = CurvedArrow(b_cmfb.get_bottom(), b_fda.get_bottom(), angle=-TAU / 4, color="#a78bfa")
        fb_lbl = Text("动态共模偏置反馈 V_bias,cm", font_size=18, color="#a78bfa").next_to(fb_arc, DOWN, buff=0.15)

        self.play(Write(hdr), Write(eq))
        self.play(FadeIn(row), Create(arr1), Create(arr2))
        self.play(Create(fb_arc), Write(fb_lbl))
        self.wait(1.1)
        self.play(*[FadeOut(m) for m in [hdr, eq, row, arr1, arr2, fb_arc, fb_lbl]])

    def act_gilbert_fracn_pll(self):
        hdr = Text("3. Gilbert Cell IIP3 与 Fractional-N MASH Δ-Σ 噪声整形 (KP 128)", font_size=25, color="#fbbf24").to_edge(UP)
        eq = MathTex(
            r"\mathrm{IIP3} = P_{\mathrm{in}} + \frac{\Delta\mathrm{IM3}}{2}, \quad \mathrm{NTF}(z) = (1 - z^{-1})^L",
            font_size=26,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.28)

        ax_ip3 = Axes(
            x_range=[-40, 20, 20],
            y_range=[-110, 30, 35],
            x_length=5.1,
            y_length=3.0,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 3.1 + DOWN * 0.9)
        lbl_ip3 = Text("基波 (1:1) vs IM3 (3:1) 截点图", font_size=17, color="#93a4c8").next_to(ax_ip3, UP, buff=0.14)
        g_fund = ax_ip3.plot(lambda x: x + 10.0, x_range=[-40, 18], color="#38bdf8", stroke_width=3)
        g_im3 = ax_ip3.plot(lambda x: 3.0 * x + 10.0 - 12.0, x_range=[-36, 12], color="#f87171", stroke_width=3)
        ip3_dot = Dot(ax_ip3.c2p(6, 16), color="#fbbf24", radius=0.08)

        ax_pn = Axes(
            x_range=[4, 7.2, 1],
            y_range=[-160, -80, 40],
            x_length=5.1,
            y_length=3.0,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(RIGHT * 3.1 + DOWN * 0.9)
        lbl_pn = Text("MASH 1-1-1 原始相噪 vs 闭环滤除", font_size=17, color="#93a4c8").next_to(ax_pn, UP, buff=0.14)

        def mash_raw(x):
            f = 10 ** x
            val = (4 * np.pi ** 2 / (12 * 40e6)) * (2 * np.sin(np.pi * min(f, 19e6) / 40e6)) ** 4
            return float(np.clip(10 * np.log10(max(val, 1e-17)), -160, -80))

        def mash_filt(x):
            f = 10 ** x
            val = (4 * np.pi ** 2 / (12 * 40e6)) * (2 * np.sin(np.pi * min(f, 19e6) / 40e6)) ** 4
            lpf = 1.0 / (1.0 + (f / 200e3) ** 2) ** 4
            return float(np.clip(10 * np.log10(max(val * lpf + 1e-16, 1e-17)), -160, -80))

        g_mraw = ax_pn.plot(mash_raw, x_range=[4, 7.2], color="#fbbf24", stroke_width=2.5)
        g_mflt = ax_pn.plot(mash_filt, x_range=[4, 7.2], color="#34d399", stroke_width=3)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax_ip3), Write(lbl_ip3), Create(ax_pn), Write(lbl_pn))
        self.play(Create(g_fund), Create(g_im3), FadeIn(ip3_dot), Create(g_mraw), Create(g_mflt), run_time=1.3)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in [hdr, eq, ax_ip3, lbl_ip3, g_fund, g_im3, ip3_dot, ax_pn, lbl_pn, g_mraw, g_mflt]])

    def act_chopper_tiadc(self):
        hdr = Text("4. 斩波稳定 1/f 上变频与流水线/TI-ADC 后台校准 (KP 129–130)", font_size=25, color="#a78bfa").to_edge(UP)
        eq = MathTex(
            r"V_{\mathrm{res}} = 2V_{\mathrm{in}} - D V_{\mathrm{REF}}, \quad \mathrm{SFDR}_{\mathrm{skew}} \approx -20\log_{10}(\pi f_{\mathrm{in}} \Delta t)",
            font_size=24,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.28)

        cards = VGroup(
            self._box("斩波调制 CH1/CH2\n1/f 推至 f_chop 滤除", "#38bdf8"),
            self._box("1.5-bit/级 MDAC\nRSD 冗余纠错容错", "#34d399"),
            self._box("TI-ADC M 路交织\nLMS/Farrow 偏斜校准", "#a78bfa"),
        ).arrange(RIGHT, buff=0.55).shift(UP * 0.05)

        foot = Text(
            "连续时间微弱检测靠斩波/锁相搬移频谱 · GSPS 高速数据转换靠流水线冗余与后台数字校准",
            font_size=19,
            color="#e6ecf8",
        ).to_edge(DOWN, buff=0.8)

        self.play(Write(hdr), Write(eq))
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.25))
        self.play(Write(foot))
        self.wait(1.1)
        self.play(*[FadeOut(m) for m in [hdr, eq, cards, foot]])

    def act_layout_isolation(self):
        hdr = Text("5. 共质心/保护环模拟版图与高 CMTI 数字隔离接口 (KP 131–132)", font_size=25, color="#38bdf8").to_edge(UP)
        eq = MathTex(
            r"\sigma(\Delta V_{\mathrm{TH}}) = \frac{A_{V\mathrm{TH}}}{\sqrt{WL}}, \quad I_{\mathrm{cm}} = C_{\mathrm{iso}}\frac{\mathrm{d}v}{\mathrm{d}t}",
            font_size=26,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.28)

        # Common-centroid 2x2 AB / BA visual matrix
        cells = VGroup(
            self._cell("A", "#38bdf8"), self._cell("B", "#a78bfa"),
            self._cell("B", "#a78bfa"), self._cell("A", "#38bdf8"),
        ).arrange_in_grid(rows=2, cols=2, buff=0.14).shift(LEFT * 3.0 + DOWN * 0.5)
        guard = SurroundingRectangle(cells, color="#34d399", buff=0.22, corner_radius=0.12)
        g_lbl = Text("共质心 AB/BA + 哑元/保护环", font_size=18, color="#34d399").next_to(guard, DOWN, buff=0.22)

        iso_boxes = VGroup(
            self._box("高压侧 Σ-Δ / 驱动\n600–1200 V 浮地", "#fbbf24"),
            self._box("SiO2 电容 / 微变压器\nCMTI > 100 kV/μs", "#38bdf8"),
            self._box("低压侧 MCU 域\n加强绝缘爬电保护", "#34d399"),
        ).arrange(DOWN, buff=0.25).shift(RIGHT * 2.8 + DOWN * 0.45)

        self.play(Write(hdr), Write(eq))
        self.play(FadeIn(cells), Create(guard), Write(g_lbl))
        self.play(LaggedStart(*[FadeIn(b, shift=LEFT * 0.2) for b in iso_boxes], lag_ratio=0.2))
        self.wait(1.3)
        self.play(*[FadeOut(m) for m in [hdr, eq, cells, guard, g_lbl, iso_boxes]])

    @staticmethod
    def _box(label, color):
        rect = RoundedRectangle(
            corner_radius=0.14,
            width=3.15,
            height=1.18,
            color=color,
            fill_color="#131b31",
            fill_opacity=0.92,
        )
        txt = Text(label, font_size=17, color=WHITE).move_to(rect.get_center())
        return VGroup(rect, txt)

    @staticmethod
    def _cell(label, color):
        sq = Square(side_length=0.85, color=color, fill_color="#192340", fill_opacity=0.95)
        txt = Text(label, font_size=24, color=color).move_to(sq.get_center())
        return VGroup(sq, txt)
