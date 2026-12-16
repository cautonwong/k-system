from manim import *
import numpy as np


class EESec27MmwaveDacGmcClassdTia(Scene):
    """
    K-System EE Circuits & Analog Electronics — Section 27 (KP 133-139)
    Covers:
      - Act 1 (KP 133): Wilkinson Power Divider & Microstrip Coupler Even/Odd Mode S-Parameters
      - Act 2 (KP 134): Current-Steering DAC Thermometer Segmentation, DWA DEM & SFDR Optimization
      - Act 3 (KP 135-136): SC Bilinear / Gm-C Master-Slave Auto-Tuning & Microwatt MPPT Cold-Start
      - Act 4 (KP 137): Class-D PWM Dead-Time Distortion, LC Demodulation Filter & THD+N
      - Act 5 (KP 138-139): Silicon Photonics Shunt-Peaked TIA / Driver & Verilog-A Monte Carlo Yield
    """

    def construct(self):
        self.camera.background_color = "#0b1020"
        self.act_intro()
        self.act_wilkinson_mmwave()
        self.act_current_steering_dac()
        self.act_gmc_and_harvesting()
        self.act_classd_pwm_lc()
        self.act_photonics_tia_and_mc()

    def act_intro(self):
        title = Text(
            "EE Section 27: 毫米波无源、电流舵 DAC、Gm-C、Class-D 与硅光 TIA",
            font_size=26,
            color="#38bdf8",
        )
        sub = Text(
            "KP 133–139  |  射频、混合信号与高速模拟前端系统实战",
            font_size=21,
            color="#93a4c8",
        )
        sub.next_to(title, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2))
        self.wait(1.1)
        self.play(FadeOut(title), FadeOut(sub))

    def act_wilkinson_mmwave(self):
        hdr = Text(
            "1. 毫米波无源网络：威尔金森功分器与微带耦合器 (KP 133)",
            font_size=25,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"Z_b = \sqrt{2}\,Z_0 = 70.7\,\Omega, \quad R_{\mathrm{iso}} = 2Z_0 = 100\,\Omega, \quad Z_0 = \sqrt{Z_{0e}Z_{0o}}",
            font_size=25,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        ax = Axes(
            x_range=[0.2, 1.8, 0.4],
            y_range=[-45, 0, 15],
            x_length=6.4,
            y_length=3.3,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 2.3 + DOWN * 0.85)
        lbl = Text("归一化频响 |S21| (绿) 与隔离度 |S23| (紫) [dB]", font_size=16, color="#93a4c8").next_to(
            ax, UP, buff=0.12
        )

        def s21_db(u):
            th = 0.5 * np.pi * u
            val = 1.0 / np.sqrt(2.0 + 0.25 * (np.cos(th) ** 2))
            return float(max(-45.0, 20.0 * np.log10(val)))

        def s23_db(u):
            err = abs(np.cos(0.5 * np.pi * u))
            val = max(1e-2, 0.72 * err / np.sqrt(1.0 + err * err))
            return float(max(-45.0, 20.0 * np.log10(val)))

        g21 = ax.plot(s21_db, x_range=[0.2, 1.8], color="#34d399", stroke_width=3)
        g23 = ax.plot(s23_db, x_range=[0.2, 1.8], color="#a78bfa", stroke_width=3)

        note = VGroup(
            Text("偶模: 对称面开路 → 零耗散等分 (-3 dB)", font_size=17, color="#34d399"),
            Text("奇模: 对称面虚地 → 100 Ω 吸收反射", font_size=17, color="#a78bfa"),
            Text("微带线: λ_g = λ_0 / √ε_eff", font_size=17, color="#fbbf24"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).shift(RIGHT * 3.4 + DOWN * 0.7)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), FadeIn(lbl))
        self.play(Create(g21), Create(g23), FadeIn(note))
        self.wait(1.3)
        self.play(FadeOut(hdr), FadeOut(eq), FadeOut(ax), FadeOut(lbl), FadeOut(g21), FadeOut(g23), FadeOut(note))

    def act_current_steering_dac(self):
        hdr = Text(
            "2. 高速电流舵 DAC：温度计码分段与 DEM SFDR 优化 (KP 134)",
            font_size=25,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"\mathrm{SFDR}_{Z} \approx 20\log_{10}\!\left(\frac{4|Z_{\mathrm{out}}|}{N R_L}\right), \quad H_{\mathrm{DWA}}(z) = 1 - z^{-1}",
            font_size=25,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        ax = Axes(
            x_range=[0, 10, 2],
            y_range=[-100, 0, 25],
            x_length=6.6,
            y_length=3.2,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 2.1 + DOWN * 0.85)
        lbl = Text("失配谐波尖峰 (红) vs DWA 噪声整形 (绿)", font_size=16, color="#93a4c8").next_to(ax, UP, buff=0.12)

        def raw_floor(f):
            base = -82.0
            for h, amp in [(1.2, 82.0), (2.4, 34.0), (3.6, 42.0), (4.8, 22.0)]:
                base += amp * np.exp(-((f - h) / 0.14) ** 2)
            return float(min(0.0, base))

        def dwa_floor(f):
            shaped = -96.0 + 28.0 * np.sin(0.5 * np.pi * (f / 10.0))
            fund = 96.0 * np.exp(-((f - 1.2) / 0.14) ** 2)
            return float(min(0.0, shaped + fund))

        g_raw = ax.plot(raw_floor, x_range=[0.1, 9.9], color="#f87171", stroke_width=2.6)
        g_dwa = ax.plot(dwa_floor, x_range=[0.1, 9.9], color="#34d399", stroke_width=2.8)

        bullets = VGroup(
            Text("MSB 温度计码: 天然单调 + 毛刺降 2^M 倍", font_size=16, color="#38bdf8"),
            Text("Cascode 阵列: 抑制码字相关阻抗调制", font_size=16, color="#fbbf24"),
            Text("DWA/Random DEM: 杂散搬移或白化", font_size=16, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).shift(RIGHT * 3.55 + DOWN * 0.7)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), FadeIn(lbl))
        self.play(Create(g_raw))
        self.play(Create(g_dwa), FadeIn(bullets))
        self.wait(1.3)
        self.play(FadeOut(hdr), FadeOut(eq), FadeOut(ax), FadeOut(lbl), FadeOut(g_raw), FadeOut(g_dwa), FadeOut(bullets))

    def act_gmc_and_harvesting(self):
        hdr = Text(
            "3. SC/Gm-C 滤波器调谐与微瓦级能量采集 MPPT (KP 135–136)",
            font_size=25,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"s = \frac{2}{T_s}\frac{1-z^{-1}}{1+z^{-1}}, \quad \omega_0 = \frac{g_m}{C}, \quad V_{\mathrm{MPP}} = k_{\mathrm{FOCV}} V_{\mathrm{OC}}",
            font_size=24,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        left_box = RoundedRectangle(width=5.4, height=3.2, corner_radius=0.18, color="#38bdf8").shift(
            LEFT * 3.1 + DOWN * 0.9
        )
        left_txt = VGroup(
            Text("SC 与 Gm-C 滤波器 (KP 135)", font_size=19, color="#38bdf8"),
            Text("• 寄生不敏感 SC 积分器: 0.1% 电容比精度", font_size=15, color=WHITE),
            Text("• 双线性变换: s 左半面无混叠映射至单位圆", font_size=15, color=WHITE),
            Text("• 主从 PLL 自动调谐锁定 Gm/C 抵消 PVT", font_size=15, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to(left_box)

        right_box = RoundedRectangle(width=5.4, height=3.2, corner_radius=0.18, color="#fbbf24").shift(
            RIGHT * 3.1 + DOWN * 0.9
        )
        right_txt = VGroup(
            Text("微瓦级能量采集 (KP 136)", font_size=19, color="#fbbf24"),
            Text("• TEG (0.5 Voc) / PV (0.8 Voc) FOCV MPPT", font_size=15, color=WHITE),
            Text("• 冷启动电荷泵/阿姆斯特朗自激打破 0 V 死锁", font_size=15, color=WHITE),
            Text("• 亚阈值纳瓦级滞回比较器 + PFM ZCD", font_size=15, color="#34d399"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to(right_box)

        self.play(Write(hdr), Write(eq))
        self.play(Create(left_box), FadeIn(left_txt), Create(right_box), FadeIn(right_txt))
        self.wait(1.4)
        self.play(FadeOut(hdr), FadeOut(eq), FadeOut(left_box), FadeOut(left_txt), FadeOut(right_box), FadeOut(right_txt))

    def act_classd_pwm_lc(self):
        hdr = Text(
            "4. Class-D 音频功放：PWM 死区失真与 LC 解调滤波 (KP 137)",
            font_size=25,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"\Delta V_{\mathrm{err}} = \pm V_{\mathrm{bus}}\frac{t_d}{T_{\mathrm{sw}}}, \quad L = \frac{\sqrt{2}R_L}{2\pi f_c}, \quad C = \frac{1}{\sqrt{2}\cdot 2\pi f_c R_L}",
            font_size=24,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        ax = Axes(
            x_range=[0, 2 * np.pi, np.pi / 2],
            y_range=[-1.2, 1.2, 0.6],
            x_length=6.6,
            y_length=3.1,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(LEFT * 2.0 + DOWN * 0.9)
        lbl = Text("理想音频 (绿) vs 死区过零台阶畸变 (红)", font_size=16, color="#93a4c8").next_to(ax, UP, buff=0.12)

        g_ideal = ax.plot(lambda t: float(0.9 * np.sin(t)), x_range=[0, 2 * np.pi], color="#34d399", stroke_width=3)
        g_dead = ax.plot(
            lambda t: float(0.9 * np.sin(t) - 0.16 * np.sign(np.sin(t))),
            x_range=[0.05, 2 * np.pi - 0.05],
            color="#f87171",
            stroke_width=2.6,
        )

        notes = VGroup(
            Text("效率 η ≈ 90–95% (开关导通/关断)", font_size=16, color="#34d399"),
            Text("PFFB 滤后反馈压制死区与电感非线性", font_size=16, color="#38bdf8"),
            Text("AES17 20 kHz 砖墙滤波精确测 THD+N", font_size=16, color="#fbbf24"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).shift(RIGHT * 3.55 + DOWN * 0.75)

        self.play(Write(hdr), Write(eq))
        self.play(Create(ax), FadeIn(lbl))
        self.play(Create(g_ideal), Create(g_dead), FadeIn(notes))
        self.wait(1.3)
        self.play(FadeOut(hdr), FadeOut(eq), FadeOut(ax), FadeOut(lbl), FadeOut(g_ideal), FadeOut(g_dead), FadeOut(notes))

    def act_photonics_tia_and_mc(self):
        hdr = Text(
            "5. 硅光子高速 TIA 峰化与 Verilog-A 蒙特卡洛签核 (KP 138–139)",
            font_size=25,
            color="#38bdf8",
        ).to_edge(UP)
        eq = MathTex(
            r"R_{T,\max} \le \frac{A_0 f_A}{2\pi C_T f_{-3\mathrm{dB}}^2}, \quad C_{pk} = \min\!\left(\frac{\mathrm{USL}-\mu}{3\sigma},\,\frac{\mu-\mathrm{LSL}}{3\sigma}\right)",
            font_size=24,
            color=WHITE,
        ).next_to(hdr, DOWN, buff=0.25)

        ax = Axes(
            x_range=[-4, 4, 1],
            y_range=[0, 0.5, 0.25],
            x_length=6.2,
            y_length=2.9,
            axis_config={"color": "#64748b", "include_tip": False},
        ).shift(RIGHT * 2.5 + DOWN * 0.9)
        lbl = Text("蒙特卡洛 3σ/4σ 良率分布 (Cpk ≥ 1.33)", font_size=16, color="#93a4c8").next_to(ax, UP, buff=0.12)
        gauss = ax.plot(lambda x: float(0.4 * np.exp(-0.5 * x * x)), x_range=[-3.8, 3.8], color="#34d399", stroke_width=3)

        left_notes = VGroup(
            Text("硅光子前端 (KP 138)", font_size=19, color="#38bdf8"),
            Text("• 并联电感峰化 (1.72×) & T-Coil (2.7×)", font_size=15, color=WHITE),
            Text("• Cherry-Hooper 限幅级 + DCOC 失调消除", font_size=15, color=WHITE),
            Text("• VCSEL/MZM 行波高压驱动器", font_size=15, color=WHITE),
            Text("行为建模与验证 (KP 139)", font_size=19, color="#a78bfa"),
            Text("• Verilog-A/AMS 平滑可微防收敛崩溃", font_size=15, color=WHITE),
            Text("• PSS/PNOISE + Monte Carlo 良率签核", font_size=15, color="#fbbf24"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).shift(LEFT * 3.4 + DOWN * 0.75)

        self.play(Write(hdr), Write(eq))
        self.play(FadeIn(left_notes), Create(ax), FadeIn(lbl), Create(gauss))
        self.wait(1.5)
        self.play(FadeOut(hdr), FadeOut(eq), FadeOut(left_notes), FadeOut(ax), FadeOut(lbl), FadeOut(gauss))
