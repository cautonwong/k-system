from manim import *
import numpy as np


class EESec31XtalBioafeBodefanoTdcCim(Scene):
    """
    K-System EE Circuits & Analog Electronics — Section 31 (KP 140-146)
    Covers:
      - Act 1 (KP 140): Pierce Crystal Oscillator BVD Model, Negative Resistance Margin & Leeson Phase Noise
      - Act 2 (KP 141): Bio-AFE EEG/ECG Right-Leg Drive (RLD), CCIA CMRR & Electrode Impedance Detection
      - Act 3 (KP 142-143): Microstrip Patch, Bode-Fano Limit / Non-Foster Matching & Cryo/Rad-Hard ELT CMOS
      - Act 4 (KP 144-145): StrongARM Comparator Metastability / Vernier TDC & SC C-V / Synchronous Demodulation
      - Act 5 (KP 146): Analog Compute-in-Memory (CiM) Crossbar Kirchhoff MAC & IR-Drop Calibration
    """

    def construct(self):
        self.camera.background_color = "#0b1020"
        self.act_intro()
        self.act_pierce_xtal()
        self.act_bioafe_rld()
        self.act_bodefano_and_radhard()
        self.act_strongarm_tdc_cv()
        self.act_analog_cim()

    def act_intro(self):
        title = Text(
            "EE Section 31: 晶振、Bio-AFE、Bode-Fano、ELT、TDC 与模拟 CiM",
            font_size=26,
            color="#38bdf8",
        )
        sub = Text(
            "KP 140–146  |  前沿模拟、混合信号与极端环境集成电路架构",
            font_size=20,
            color="#93a4c8",
        )
        sub.next_to(title, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2))
        self.wait(1.1)
        self.play(FadeOut(title), FadeOut(sub))

    def act_pierce_xtal(self):
        hdr = Text(
            "1. 晶体振荡器与 MEMS 时钟：Pierce 负阻起振与 Leeson 相噪 (KP 140)",
            font_size=23,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"|R_{\mathrm{neg}}| \approx \frac{g_m}{\omega^2 C_1 C_2}, \quad M = \frac{|R_{\mathrm{neg}}|}{R_m} \ge 5, \quad \frac{\Delta f}{f_s} \approx \frac{C_m}{2(C_0 + C_L)}",
            font_size=24,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        ax = Axes(
            x_range=[0, 25, 5],
            y_range=[0, 600, 150],
            x_length=6.4,
            y_length=3.2,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 2.2 + DOWN * 0.9)
        lbl = Text("|R_neg| 随跨导 g_m 先升后降曲线 (Ω)", font_size=16, color="#93a4c8").next_to(
            ax, UP, buff=0.15
        )

        # Realistic Pierce negative resistance curve with C0 shunting
        curve = ax.plot(
            lambda g: 480.0 * (g / 6.0) / (1.0 + (g / 6.0) ** 2) * 2.0,
            x_range=[0.2, 24.5],
            color="#38bdf8",
            stroke_width=3.2,
        )
        thresh = DashedLine(
            ax.c2p(0, 200), ax.c2p(25, 200), color="#34d399", stroke_width=2.2
        )
        thresh_lbl = Text("5×Rm 安全起振裕度", font_size=15, color="#34d399").next_to(
            thresh, UP, buff=0.08
        )

        notes = VGroup(
            Text("• BVD 模型: (fs, fp) 极窄感性区", font_size=17, color="#e6ecf8"),
            Text("• Q ≈ 10⁴–10⁶ 压低 1/f² 相噪", font_size=17, color="#a78bfa"),
            Text("• TCXO 变容查表 (±0.5 ppm)", font_size=17, color="#fbbf24"),
            Text("• OCXO 恒温槽 (ppb 稳定度)", font_size=17, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).shift(RIGHT * 3.5 + DOWN * 0.7)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), FadeIn(lbl))
        self.play(Create(curve), Create(thresh), FadeIn(thresh_lbl), FadeIn(notes))
        self.wait(1.2)
        self.play(FadeOut(VGroup(hdr, eq, ax, lbl, curve, thresh, thresh_lbl, notes)))

    def act_bioafe_rld(self):
        hdr = Text(
            "2. 生物医学模拟前端 (Bio-AFE)：右腿驱动 RLD 与高 CMRR (KP 141)",
            font_size=23,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"V_{\mathrm{cm,body}} = \frac{I_{\mathrm{disp}} R_{\mathrm{RL}}}{1 + A_{\mathrm{RLD}}}, \quad \mathrm{CMRR}_{\mathrm{eff}} \approx \frac{Z_{\mathrm{cm}}}{\Delta Z_e}",
            font_size=25,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        blocks = VGroup(
            RoundedRectangle(width=2.4, height=1.1, corner_radius=0.15, color="#fbbf24"),
            RoundedRectangle(width=2.6, height=1.1, corner_radius=0.15, color="#38bdf8"),
            RoundedRectangle(width=2.5, height=1.1, corner_radius=0.15, color="#34d399"),
        ).arrange(RIGHT, buff=1.1).shift(UP * 0.1)

        labels = VGroup(
            Text("电极-皮肤界面\n±300mV 极化", font_size=16, color="#fbbf24").move_to(blocks[0]),
            Text("斩波 CCIA\n阻抗自举 GΩ", font_size=16, color="#38bdf8").move_to(blocks[1]),
            Text("24-bit Δ-Σ ADC\n数字陷波/解调", font_size=16, color="#34d399").move_to(blocks[2]),
        )
        arr1 = Arrow(blocks[0].get_right(), blocks[1].get_left(), color=WHITE, buff=0.1)
        arr2 = Arrow(blocks[1].get_right(), blocks[2].get_left(), color=WHITE, buff=0.1)

        rld_box = RoundedRectangle(width=4.2, height=0.95, corner_radius=0.15, color="#a78bfa").shift(
            DOWN * 1.9
        )
        rld_txt = Text("右腿驱动 (RLD) 反相反馈 + 100kΩ 限流保护", font_size=16, color="#a78bfa").move_to(
            rld_box
        )
        fb_in = Arrow(blocks[1].get_bottom(), rld_box.get_top(), color="#a78bfa", buff=0.1)
        fb_out = CurvedArrow(
            rld_box.get_left(), blocks[0].get_bottom(), angle=-0.45, color="#a78bfa"
        )

        self.play(Write(hdr), Write(eq))
        self.play(Create(blocks), FadeIn(labels), Create(arr1), Create(arr2))
        self.play(Create(rld_box), FadeIn(rld_txt), Create(fb_in), Create(fb_out))
        self.wait(1.2)
        self.play(FadeOut(VGroup(hdr, eq, blocks, labels, arr1, arr2, rld_box, rld_txt, fb_in, fb_out)))

    def act_bodefano_and_radhard(self):
        hdr = Text(
            "3. Bode-Fano 宽带匹配极限与深低温/抗辐射 ELT 版图 (KP 142–143)",
            font_size=23,
            color="#38bdf8",
        ).to_edge(UP)
        eq1 = MathTex(
            r"\int_0^\infty \ln\frac{1}{|\Gamma(\omega)|}\,d\omega \le \frac{\pi}{RC}, \qquad \frac{dX_{\mathrm{Non\text{-}Foster}}}{d\omega} < 0",
            font_size=24,
            color="#fbbf24",
        ).next_to(hdr, DOWN, buff=0.3)

        left_card = VGroup(
            Text("KP 142: 宽带天线与 Non-Foster", font_size=19, color="#fbbf24"),
            Text("• 微带贴片 L ≈ λ₀/(2√ε_eff) − 2ΔL", font_size=16, color="#e6ecf8"),
            Text("• Chu 电小天线 Q 下界 ∝ 1/(ka)³", font_size=16, color="#e6ecf8"),
            Text("• 有源 NIC 负电容突破 Foster 斜率", font_size=16, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).shift(LEFT * 3.1 + DOWN * 0.9)

        # Octagonal Enclosed Layout Transistor (ELT) diagram
        outer_src = RegularPolygon(n=8, radius=1.25, color="#38bdf8", stroke_width=3).shift(
            RIGHT * 3.3 + DOWN * 0.9
        )
        poly_ring = RegularPolygon(n=8, radius=0.82, color="#f87171", stroke_width=8).move_to(
            outer_src
        )
        inner_drn = RegularPolygon(n=8, radius=0.42, color="#34d399", fill_opacity=0.35).move_to(
            outer_src
        )
        elt_lbl = Text("KP 143: 环栅晶体管 (ELT)\n无 STI 边缘漏电 + 4K Cryo-CMOS", font_size=15, color="#e6ecf8").next_to(
            outer_src, DOWN, buff=0.22
        )

        self.play(Write(hdr), Write(eq1))
        self.play(FadeIn(left_card), Create(outer_src), Create(poly_ring), Create(inner_drn), FadeIn(elt_lbl))
        self.wait(1.3)
        self.play(FadeOut(VGroup(hdr, eq1, left_card, outer_src, poly_ring, inner_drn, elt_lbl)))

    def act_strongarm_tdc_cv(self):
        hdr = Text(
            "4. StrongARM 亚稳态、游标卡尺 TDC 与寄生不敏感 C-V 读出 (KP 144–145)",
            font_size=22,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"t_{\mathrm{regen}} = \tau_{\mathrm{latch}}\ln\frac{V_{\mathrm{sw}}}{A_{\mathrm{pre}}\Delta V_{\mathrm{in}}}, \quad \Delta T_{\mathrm{LSB}} = \tau_1 - \tau_2, \quad V_{\mathrm{out}} = \frac{2\Delta C}{C_f}V_{\mathrm{ref}}",
            font_size=23,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        ax = Axes(
            x_range=[0, 12, 2],
            y_range=[0, 320, 80],
            x_length=6.0,
            y_length=3.1,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 2.4 + DOWN * 0.95)
        lbl = Text("Vernier TDC 双延迟链追赶 (Start 蓝 vs Stop 黄)", font_size=15, color="#93a4c8").next_to(
            ax, UP, buff=0.12
        )
        l_start = ax.plot(lambda s: 24 * s, x_range=[0, 12], color="#38bdf8", stroke_width=3)
        l_stop = ax.plot(lambda s: 32 + 20 * s, x_range=[0, 12], color="#fbbf24", stroke_width=3)
        dot = Dot(ax.c2p(8, 192), color="#34d399", radius=0.09)
        dot_lbl = Text("第 8 级追上翻转", font_size=15, color="#34d399").next_to(dot, UR, buff=0.1)

        cv_box = VGroup(
            Text("KP 145: 精密传感读出", font_size=18, color="#a78bfa"),
            Text("• 虚地钳位免疫中心寄生 C_p", font_size=16, color="#e6ecf8"),
            Text("• 电荷放大器免疫电缆电容", font_size=16, color="#e6ecf8"),
            Text("• LVDT 相敏同步解调", font_size=16, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).shift(RIGHT * 3.5 + DOWN * 0.8)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), FadeIn(lbl), Create(l_start), Create(l_stop), FadeIn(dot), FadeIn(dot_lbl), FadeIn(cv_box))
        self.wait(1.3)
        self.play(FadeOut(VGroup(hdr, eq, ax, lbl, l_start, l_stop, dot, dot_lbl, cv_box)))

    def act_analog_cim(self):
        hdr = Text(
            "5. 模拟存内计算 (Analog CiM)：基尔霍夫乘加与 IR-Drop 校准 (KP 146)",
            font_size=23,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"I_j = \sum_{i=1}^{N} G_{ij} V_i, \qquad V_{\mathrm{BL}} = \frac{V_{\mathrm{DD}}}{N}\sum_{i=1}^{N} x_i w_i",
            font_size=26,
            color="#34d399",
        ).next_to(hdr, DOWN, buff=0.25)

        # 4x4 crossbar visualization
        crossbar = VGroup()
        x0, y0, step = -4.2, 0.4, 0.85
        for i in range(4):
            wl = Line([x0 - 0.5, y0 - i * step, 0], [x0 + 3.5 * step, y0 - i * step, 0], color="#38bdf8", stroke_width=2.5)
            bl = Line([x0 + i * step, y0 + 0.4, 0], [x0 + i * step, y0 - 3.6 * step, 0], color="#fbbf24", stroke_width=2.5)
            crossbar.add(wl, bl)
            for j in range(4):
                node = Dot([x0 + j * step, y0 - i * step, 0], color="#a78bfa", radius=0.11)
                crossbar.add(node)

        cb_lbl = Text("RRAM / 8T-SRAM 交叉阵列 (O(1) 原位 MAC)", font_size=16, color="#93a4c8").next_to(
            crossbar, DOWN, buff=0.25
        )

        notes = VGroup(
            Text("核心挑战与校准闭环:", font_size=19, color="#fbbf24"),
            Text("• 导线线阻引起 O(N²) IR-Drop", font_size=16, color="#f87171"),
            Text("• 外围 ADC 墙占 50%–80% 功耗", font_size=16, color="#e6ecf8"),
            Text("• 8T 电荷域 MOM 电容高精度匹配", font_size=16, color="#34d399"),
            Text("• 硬件感知训练 (HW-Aware Training)", font_size=16, color="#38bdf8"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).shift(RIGHT * 2.8 + DOWN * 0.7)

        self.play(Write(hdr), Write(eq))
        self.play(Create(crossbar), FadeIn(cb_lbl), FadeIn(notes))
        self.wait(1.5)
        self.play(FadeOut(VGroup(hdr, eq, crossbar, cb_lbl, notes)))
