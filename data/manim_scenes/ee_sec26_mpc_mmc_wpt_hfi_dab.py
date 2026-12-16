"""k-system EE Manim Scene 26: Real-Time MPC, MMC Balancing, WPT Resonance, HFI/SMO, Grid-Forming SSO, SE(3) Quadrotor & DAB/SST.

Covers Wave 7 Engineering Frontier nodes 427-433:
- 427: Model Predictive Control Deployment: Explicit MPC, OSQP/ADMM & Real-Time Control Budget
- 428: Multilevel & Modular Power Electronics: CHB, MMC & Submodule Capacitor Balancing
- 429: Wireless Power Transfer (WPT) & Magnetic Resonance: SS/LCC Compensation & CC/CV Switching
- 430: Advanced Sensorless Motor Control: High-Frequency Injection (HFI) & Sliding Mode Observer (SMO)
- 431: Grid-Forming Converters & Power System Stability: SSO Impedance Analysis & Virtual Inertia
- 432: UAV & Underactuated Nonlinear Control: Quadrotor SE(3) Geometric Control & Differential Flatness
- 433: Solid-State Transformer (SST) & Dual Active Bridge (DAB): SPS/TPS, Backflow Power & ZVS Boundary

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec26_mpc_mmc_wpt_hfi_dab.py EEMPCMMCWPTHFIDAB
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, PURPLE_C, RED_C, RIGHT, TEAL_C, UP, WHITE, YELLOW_C,
    Axes, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, Line, MathTex, Polygon, Rectangle,
    Scene, Text, VGroup, Write,
)


class EEMPCMMCWPTHFIDAB(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 26 · 实时 MPC、MMC 均压、WPT 谐振、无感电机、构网 SSO、SE(3) 与 DAB",
            font="Noto Sans CJK SC",
            font_size=24,
            color=WHITE,
        ).to_edge(UP, buff=0.28)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)

        # ------------------------------------------------------------------
        # Act 1 (KP 427): Explicit MPC Polytopic Partition & OSQP/ADMM Budget
        # ------------------------------------------------------------------
        mpc_eq = MathTex(
            r"u^*(x) = F_i x + g_i \ (x \in \mathcal{CR}_i) \quad|\quad "
            r"\text{OSQP: } (P + \sigma I + A^T\rho A)\,x^{k+1} = \text{rhs}",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(mpc_eq), run_time=0.9)

        cr_center = Polygon(
            [-1.1, -0.8, 0], [1.1, -0.8, 0], [1.4, 0.7, 0], [-1.4, 0.7, 0],
            color=GREEN_C, fill_opacity=0.22, stroke_width=2.6,
        ).shift(LEFT * 2.5 + DOWN * 0.5)
        cr_left = Polygon(
            [-2.6, -1.3, 0], [-1.1, -0.8, 0], [-1.4, 0.7, 0], [-2.8, 1.2, 0],
            color=BLUE_C, fill_opacity=0.18, stroke_width=2.2,
        ).shift(LEFT * 2.5 + DOWN * 0.5)
        cr_right = Polygon(
            [1.1, -0.8, 0], [2.6, -1.3, 0], [2.8, 1.2, 0], [1.4, 0.7, 0],
            color=ORANGE, fill_opacity=0.18, stroke_width=2.2,
        ).shift(LEFT * 2.5 + DOWN * 0.5)
        cr_lbl = Text("显式 MPC 临界分区 CR_i", font="Noto Sans CJK SC", font_size=17, color=GREEN_C).next_to(
            cr_center, DOWN, buff=0.25
        )

        # Real-time budget bar on right
        bar_adc = Rectangle(width=0.9, height=0.6, color=BLUE_C, fill_opacity=0.6).move_to([1.3, -0.4, 0])
        bar_qp = Rectangle(width=2.3, height=0.6, color=TEAL_C, fill_opacity=0.6).next_to(bar_adc, RIGHT, buff=0.04)
        bar_mrg = Rectangle(width=1.0, height=0.6, color=PURPLE_C, fill_opacity=0.35).next_to(bar_qp, RIGHT, buff=0.04)
        bar_lbl = Text("T_s 周期预算：ADC + OSQP 热启动 + 25% WCET 裕度", font="Noto Sans CJK SC", font_size=16, color=TEAL_C).next_to(
            bar_qp, UP, buff=0.25
        )
        act1_lbl = Text(
            "低维高速用显式 MPC 查表，高维多约束用 OSQP 离线 LDL^T 分解 + 热启动满足硬实时预算",
            font="Noto Sans CJK SC",
            font_size=18,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)

        act1_grp = VGroup(cr_center, cr_left, cr_right, cr_lbl, bar_adc, bar_qp, bar_mrg, bar_lbl, act1_lbl, mpc_eq)
        self.play(Create(cr_center), Create(cr_left), Create(cr_right), FadeIn(cr_lbl))
        self.play(FadeIn(bar_adc, bar_qp, bar_mrg, bar_lbl, act1_lbl), run_time=1.0)
        self.wait(0.4)
        self.play(FadeOut(act1_grp))

        # ------------------------------------------------------------------
        # Act 2 (KP 428): MMC Submodule Capacitor Sorting & Balancing
        # ------------------------------------------------------------------
        mmc_eq = MathTex(
            r"v_u = \tfrac{1}{2}V_{\mathrm{dc}} - v_s - v_{\mathrm{cir}}, \quad "
            r"i_{\mathrm{arm}}>0 \Rightarrow \text{投入低电压 SM}, \quad "
            r"i_{\mathrm{arm}}<0 \Rightarrow \text{投入高电压 SM}",
            font_size=22,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(mmc_eq), run_time=0.9)

        voltages = [1.85, 2.25, 1.65, 2.15, 1.95, 2.30]
        bars = VGroup()
        for idx, val in enumerate(voltages):
            col = RED_C if val > 2.1 else (GREEN_C if val < 1.9 else BLUE_C)
            r = Rectangle(width=0.8, height=val * 1.1, color=col, fill_opacity=0.65)
            r.move_to([-3.0 + idx * 1.2, -1.6 + val * 0.55, 0])
            lbl = Text(f"SM{idx+1}", font="Noto Sans CJK SC", font_size=15, color=WHITE).next_to(r, DOWN, buff=0.12)
            bars.add(VGroup(r, lbl))
        avg_line = DashedLine([-3.8, -1.6 + 2.02 * 1.1, 0], [3.8, -1.6 + 2.02 * 1.1, 0], color=YELLOW_C)
        avg_lbl = Text("目标均压 V_c*", font="Noto Sans CJK SC", font_size=16, color=YELLOW_C).next_to(avg_line, RIGHT, buff=0.12)
        act2_lbl = Text(
            "MMC 结合最近电平逼近 (NLM) 与电流方向排序均压，将数百级子模块电容电压锁定在 ±5% 纹波带",
            font="Noto Sans CJK SC",
            font_size=18,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)

        self.play(FadeIn(bars), Create(avg_line), FadeIn(avg_lbl, act2_lbl), run_time=1.0)
        self.wait(0.4)
        self.play(FadeOut(VGroup(bars, avg_line, avg_lbl, act2_lbl, mmc_eq)))

        # ------------------------------------------------------------------
        # Act 3 (KP 429): WPT SS/LCC Magnetic Resonance & Frequency Splitting
        # ------------------------------------------------------------------
        wpt_eq = MathTex(
            r"Z_r = \frac{(\omega M)^2}{Z_2}, \quad "
            r"\eta_{\max} = \frac{(kQ)^2}{\left(1+\sqrt{1+(kQ)^2}\right)^2}, \quad "
            r"f_{\mathrm{odd,even}} = \frac{f_0}{\sqrt{1 \pm k}}",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(wpt_eq), run_time=0.9)

        ax_wpt = Axes(
            x_range=[0.75, 1.25, 0.1],
            y_range=[0, 1.1, 0.25],
            x_length=6.8,
            y_length=3.3,
            axis_config={"color": WHITE},
        ).shift(DOWN * 0.55)
        # Critical single-peak curve vs over-coupled frequency-splitting double peak
        single_peak = ax_wpt.plot(lambda f: 1.0 / (1.0 + 180.0 * (f - 1.0) ** 2), x_range=[0.76, 1.24], color=GREEN_C)
        split_peak = ax_wpt.plot(
            lambda f: 0.92 * np.exp(-260.0 * (f - 0.89) ** 2) + 0.92 * np.exp(-260.0 * (f - 1.13) ** 2),
            x_range=[0.76, 1.24],
            color=ORANGE,
        )
        act3_lbl = Text(
            "松耦合 WPT 过耦合时在 f_0 处发生频率分裂；双边 LCC 可在空载与停车偏移下保持恒流与高效率",
            font="Noto Sans CJK SC",
            font_size=18,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)

        self.play(Create(ax_wpt), Create(single_peak), Create(split_peak), FadeIn(act3_lbl), run_time=1.2)
        self.wait(0.4)
        self.play(FadeOut(VGroup(ax_wpt, single_peak, split_peak, act3_lbl, wpt_eq)))

        # ------------------------------------------------------------------
        # Act 4 (KP 430 & 431): Sensorless HFI/SMO & Grid-Forming SSO Nyquist
        # ------------------------------------------------------------------
        hs_eq = MathTex(
            r"i_{qh} \propto \sin(2\Delta\theta)\ \text{(HFI)} \quad|\quad "
            r"\mathrm{PM}_{\mathrm{SSO}} = 180^\circ - |\angle Z_g - \angle Z_c| > 30^\circ",
            font_size=22,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(hs_eq), run_time=0.9)

        # Left: HFI -> SMO speed fusion bar
        hfi_box = Rectangle(width=2.2, height=0.8, color=BLUE_C, fill_opacity=0.45).move_to([-3.3, -0.3, 0])
        hfi_txt = Text("0–8% 速：HFI 注入", font="Noto Sans CJK SC", font_size=16, color=WHITE).move_to(hfi_box)
        smo_box = Rectangle(width=2.6, height=0.8, color=GREEN_C, fill_opacity=0.45).next_to(hfi_box, RIGHT, buff=0.25)
        smo_txt = Text("中高速：SMO 反电势", font="Noto Sans CJK SC", font_size=16, color=WHITE).move_to(smo_box)

        # Right: Nyquist unit circle & (-1, j0) critical point for SSO
        nyq_c = Circle(radius=1.35, color=PURPLE_C, stroke_width=2.6).move_to([3.2, -0.4, 0])
        crit_pt = Dot([3.2 - 1.35, -0.4, 0], color=RED_C, radius=0.09)
        crit_lbl = Text("(-1, j0)", font="Noto Sans CJK SC", font_size=15, color=RED_C).next_to(crit_pt, LEFT, buff=0.1)
        act4_lbl = Text(
            "全速域无感电机融合零低速 HFI 与中高速 SMO；构网型变流器借广义奈奎斯特阻抗判据抑制弱网 SSO",
            font="Noto Sans CJK SC",
            font_size=18,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)

        self.play(
            FadeIn(hfi_box, hfi_txt, smo_box, smo_txt),
            Create(nyq_c), FadeIn(crit_pt, crit_lbl, act4_lbl),
            run_time=1.1,
        )
        self.wait(0.4)
        self.play(FadeOut(VGroup(hfi_box, hfi_txt, smo_box, smo_txt, nyq_c, crit_pt, crit_lbl, act4_lbl, hs_eq)))

        # ------------------------------------------------------------------
        # Act 5 (KP 432 & 433): Quadrotor SE(3) Control & DAB SPS/TPS ZVS
        # ------------------------------------------------------------------
        qd_eq = MathTex(
            r"\Psi(R,R_d) = \tfrac{1}{2}\mathrm{tr}(I - R_d^T R) \quad|\quad "
            r"P_{\mathrm{DAB}} = \frac{n V_1 V_2}{2 f_s L_k}\,d(1-|d|)",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(qd_eq), run_time=0.9)

        # Left: Quadrotor tilted frame + thrust vector
        q_c = np.array([-2.8, -0.6, 0.0])
        arm = Line(q_c + np.array([-1.0, -0.35, 0]), q_c + np.array([1.0, 0.35, 0]), color=WHITE, stroke_width=6)
        thrust = Line(q_c, q_c + np.array([-0.55, 1.55, 0]), color=ORANGE, stroke_width=4)
        q_lbl = Text("SE(3) 无奇异几何姿态控制", font="Noto Sans CJK SC", font_size=17, color=ORANGE).next_to(arm, DOWN, buff=0.45)

        # Right: DAB power curve P(d)
        ax_dab = Axes(
            x_range=[0, 0.5, 0.1],
            y_range=[0, 1.15, 0.25],
            x_length=4.6,
            y_length=2.8,
            axis_config={"color": WHITE},
        ).move_to([2.6, -0.55, 0])
        dab_curve = ax_dab.plot(lambda d: 4.0 * d * (1.0 - d), x_range=[0.0, 0.5], color=TEAL_C)
        dab_lbl = Text("DAB 移相功率 P(d) 与 ZVS 边界", font="Noto Sans CJK SC", font_size=17, color=TEAL_C).next_to(
            ax_dab, UP, buff=0.15
        )
        act5_lbl = Text(
            "微分平坦与 SE(3) 几何控制实现敏捷飞行；DAB 三重移相 (TPS) 消除回流功率并拓宽全负载 ZVS 区",
            font="Noto Sans CJK SC",
            font_size=18,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)

        self.play(Create(arm), Create(thrust), FadeIn(q_lbl), Create(ax_dab), Create(dab_curve), FadeIn(dab_lbl, act5_lbl), run_time=1.2)
        self.wait(0.8)
