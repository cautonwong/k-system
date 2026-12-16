"""k-system EE Manim Scene 30: H∞/μ Robust Control, SVPWM/SHE Overmodulation, VSC-HVDC, Autonomous Driving, Hydrogen PE, HGO/ESO/N4SID & Aerospace ADCS.

Covers Wave 8 Advanced Control/Power/Aerospace/Autonomous nodes 434-440:
- 434: Advanced Robust Control: H∞ Mixed Sensitivity, μ-Analysis & Glover-McFarlane Loop Shaping
- 435: Advanced Power Electronics Modulation: SVPWM, SHE-PWM & Overmodulation Regions
- 436: HVDC & Flexible DC Transmission: VSC-HVDC Decoupling, DC-FRT & Hybrid DCCB
- 437: Autonomous Vehicle Dynamics & Control: Bicycle Model, Pure Pursuit, Stanley & Lateral MPC
- 438: Fuel Cell & Hydrogen Power Electronics: Interleaved Boost, Ripple Suppression & EMS
- 439: Advanced Nonlinear Observers & System ID: HGO, ESO & Subspace Identification (N4SID)
- 440: Aerospace Attitude & Orbit Control (ADCS): Quaternion Kinematics, Reaction Wheels & MTQ Desaturation

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec30_hinf_svpwm_hvdc_ad_adcs.py EEHinfSVPWMHVDCADCS
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, PURPLE_C, RED_C, RIGHT, TEAL_C, UP, WHITE, YELLOW_C,
    Arrow, Axes, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, Line, MathTex, Polygon,
    Rectangle, RegularPolygon, Scene, Text, VGroup, Write,
)


class EEHinfSVPWMHVDCADCS(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 30 · H∞/μ 鲁棒综合、SVPWM 过调制、VSC-HVDC、自动驾驶、氢能电电、N4SID 与航天 ADCS",
            font="Noto Sans CJK SC",
            font_size=21,
            color=WHITE,
        ).to_edge(UP, buff=0.25)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)

        # ------------------------------------------------------------------
        # Act 1 (KP 434): H∞ Mixed Sensitivity & Structured Singular Value μ
        # ------------------------------------------------------------------
        eq1 = MathTex(
            r"\left\|\begin{bmatrix} W_1 S \\ W_2 K S \\ W_3 T \end{bmatrix}\right\|_\infty < \gamma"
            r"\quad|\quad \sup_\omega \mu_\Delta(M(j\omega)) < 1",
            font_size=24,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq1), run_time=0.9)

        ax1 = Axes(
            x_range=[0, 4, 1],
            y_range=[-40, 20, 20],
            x_length=6.4,
            y_length=3.0,
            axis_config={"color": WHITE, "include_tip": False},
        ).shift(DOWN * 0.55)
        w1_inv = ax1.plot(lambda x: -34 + 34 / (1 + np.exp(-2.8 * (x - 1.8))), color=BLUE_C, stroke_width=2.8)
        w3_inv = ax1.plot(lambda x: 10 - 38 / (1 + np.exp(-3.0 * (x - 2.6))), color=ORANGE, stroke_width=2.8)
        s_curve = ax1.plot(lambda x: -36 + 38 / (1 + np.exp(-2.6 * (x - 1.95))), color=GREEN_C, stroke_width=3.2)
        lbl1 = Text(
            "低频 |S| ≤ 1/|W₁| 抗扰 + 高频 |T| ≤ 1/|W₃| 抗未建模摄动，D-K 迭代降低 μ 综合保守性",
            font="Noto Sans CJK SC",
            font_size=17,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)
        act1 = VGroup(eq1, ax1, w1_inv, w3_inv, s_curve, lbl1)
        self.play(Create(ax1), Create(w1_inv), Create(w3_inv), Create(s_curve), FadeIn(lbl1), run_time=1.3)
        self.wait(0.4)
        self.play(FadeOut(act1), run_time=0.5)

        # ------------------------------------------------------------------
        # Act 2 (KP 435): SVPWM Hexagon, Overmodulation & SHE-PWM
        # ------------------------------------------------------------------
        eq2 = MathTex(
            r"U_{m,\max} = \frac{U_{dc}}{\sqrt{3}} \ (MI=0.907) \quad\longrightarrow\quad"
            r"\text{OVM-I/II} \ \longrightarrow\ \frac{2}{\pi}U_{dc}\ (\text{Six-Step})",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq2), run_time=0.8)

        hex_poly = RegularPolygon(n=6, radius=1.8, color=BLUE_C, stroke_width=2.6).shift(LEFT * 2.4 + DOWN * 0.55)
        in_circ = Circle(radius=1.8 * np.sqrt(3) / 2, color=GREEN_C, stroke_width=2.2).move_to(hex_poly.get_center())
        v_vec = Arrow(
            hex_poly.get_center(),
            hex_poly.get_center() + np.array([1.25, 0.95, 0]),
            buff=0,
            color=ORANGE,
            stroke_width=4,
        )
        she_box = Rectangle(width=4.4, height=2.2, color=PURPLE_C, fill_opacity=0.14).shift(RIGHT * 2.6 + DOWN * 0.55)
        she_txt = MathTex(
            r"b_n = \frac{4U_{dc}}{n\pi}\left[1 + 2\sum_{k=1}^N (-1)^k\cos(n\alpha_k)\right] = 0",
            font_size=20,
            color=WHITE,
        ).move_to(she_box.get_center())
        lbl2 = Text(
            "SVPWM 线性区提升母线利用率 15.47%；过调制拓展高速基波；SHE-PWM 精准消除 5/7/11/13 次谐波",
            font="Noto Sans CJK SC",
            font_size=17,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)
        act2 = VGroup(eq2, hex_poly, in_circ, v_vec, she_box, she_txt, lbl2)
        self.play(Create(hex_poly), Create(in_circ), Create(v_vec), FadeIn(she_box, she_txt, lbl2), run_time=1.3)
        self.wait(0.4)
        self.play(FadeOut(act2), run_time=0.5)

        # ------------------------------------------------------------------
        # Act 3 (KP 436): VSC-HVDC Power Decoupling & Hybrid DCCB
        # ------------------------------------------------------------------
        eq3 = MathTex(
            r"P = \frac{3}{2} u_{sd} i_d,\quad Q = -\frac{3}{2} u_{sd} i_q \quad|\quad"
            r"\frac{di_f}{dt} = \frac{U_{dc}}{L_{dc}},\quad W_{\text{MOV}} = \frac{1}{2}L_{dc}I_f^2",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq3), run_time=0.8)

        b_main = Rectangle(width=3.6, height=0.75, color=GREEN_C, fill_opacity=0.25).shift(UP * 0.45)
        b_igbt = Rectangle(width=3.6, height=0.75, color=BLUE_C, fill_opacity=0.25).shift(DOWN * 0.55)
        b_mov = Rectangle(width=3.6, height=0.75, color=RED_C, fill_opacity=0.25).shift(DOWN * 1.55)
        t_main = Text("1. 主通流支路 (UFD + 辅助 IGBT)", font="Noto Sans CJK SC", font_size=15, color=WHITE).move_to(b_main)
        t_igbt = Text("2. 主断路支路 (串联 IGBT 阀组)", font="Noto Sans CJK SC", font_size=15, color=WHITE).move_to(b_igbt)
        t_mov = Text("3. 避雷器 MOV 耗能支路 (钳位 1.5Udc)", font="Noto Sans CJK SC", font_size=15, color=WHITE).move_to(b_mov)
        lbl3 = Text(
            "混合式高压直流断路器 2–3 ms 完成直流故障转移分断；50% 全桥混合 MMC 实现直流故障自清除",
            font="Noto Sans CJK SC",
            font_size=17,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)
        act3 = VGroup(eq3, b_main, b_igbt, b_mov, t_main, t_igbt, t_mov, lbl3)
        self.play(FadeIn(b_main, t_main, b_igbt, t_igbt, b_mov, t_mov, lbl3), run_time=1.2)
        self.wait(0.4)
        self.play(FadeOut(act3), run_time=0.5)

        # ------------------------------------------------------------------
        # Act 4 (KP 437): Autonomous Vehicle Stanley vs Lateral MPC
        # ------------------------------------------------------------------
        eq4 = MathTex(
            r"\delta_{\text{Stanley}} = \theta_e + \arctan\!\left(\frac{k e_y}{v + v_s}\right)"
            r"\quad|\quad \min \sum (\|x_k\|_Q^2 + \|\Delta u_k\|_R^2 + \rho\varepsilon^2)",
            font_size=22,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq4), run_time=0.8)

        ax4 = Axes(
            x_range=[0, 10, 2],
            y_range=[-2, 2, 1],
            x_length=8.2,
            y_length=2.8,
            axis_config={"color": WHITE, "include_tip": False},
        ).shift(DOWN * 0.55)
        ref_line = ax4.plot(lambda x: 1.1 * np.sin(0.65 * x), color=WHITE, stroke_width=2.0)
        st_line = ax4.plot(lambda x: 1.28 * np.sin(0.65 * x - 0.25), color=BLUE_C, stroke_width=2.6)
        mpc_line = ax4.plot(lambda x: 1.12 * np.sin(0.65 * x - 0.04), color=GREEN_C, stroke_width=3.0)
        lbl4 = Text(
            "高速大曲率弯道下，横向 MPC 结合曲率前瞻与轮胎侧偏/转向速率约束，显著抑制 Stanley 滞后过冲",
            font="Noto Sans CJK SC",
            font_size=17,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)
        act4 = VGroup(eq4, ax4, ref_line, st_line, mpc_line, lbl4)
        self.play(Create(ax4), Create(ref_line), Create(st_line), Create(mpc_line), FadeIn(lbl4), run_time=1.3)
        self.wait(0.4)
        self.play(FadeOut(act4), run_time=0.5)

        # ------------------------------------------------------------------
        # Act 5 (KP 438): Fuel Cell Interleaved Boost & Hydrogen EMS
        # ------------------------------------------------------------------
        eq5 = MathTex(
            r"D_{\text{zero-ripple}} = \frac{k}{N} \ (k=1,\dots,N-1) \quad|\quad"
            r"\dot{m}_{\text{eq}} = \dot{m}_{\text{fc}}(P_{\text{fc}}) + s(\text{SOC})\frac{P_{\text{bat}}}{Q_{\text{LHV}}}",
            font_size=22,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq5), run_time=0.8)

        fc_box = Rectangle(width=2.6, height=1.2, color=BLUE_C, fill_opacity=0.25).shift(LEFT * 3.2 + DOWN * 0.5)
        dc_box = Rectangle(width=3.0, height=1.2, color=ORANGE, fill_opacity=0.25).shift(DOWN * 0.5)
        bat_box = Rectangle(width=2.6, height=1.2, color=GREEN_C, fill_opacity=0.25).shift(RIGHT * 3.2 + DOWN * 0.5)
        fc_t = Text("PEMFC 电堆\n(稳态基荷)", font="Noto Sans CJK SC", font_size=15, color=WHITE).move_to(fc_box)
        dc_t = Text("N 相交错 Boost\n+ 二倍频解耦", font="Noto Sans CJK SC", font_size=15, color=WHITE).move_to(dc_box)
        bat_t = Text("锂电/超容\n(瞬态削峰回馈)", font="Noto Sans CJK SC", font_size=15, color=WHITE).move_to(bat_box)
        arr5a = Arrow(fc_box.get_right(), dc_box.get_left(), buff=0.08, color=WHITE)
        arr5b = Arrow(dc_box.get_right(), bat_box.get_left(), buff=0.08, color=WHITE)
        lbl5 = Text(
            "交错并联在 D=k/N 实现输入零纹波保护质子膜；ECMS/MPC-EMS 限制电堆爬坡率并实现氢耗最优",
            font="Noto Sans CJK SC",
            font_size=17,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)
        act5 = VGroup(eq5, fc_box, dc_box, bat_box, fc_t, dc_t, bat_t, arr5a, arr5b, lbl5)
        self.play(FadeIn(act5), run_time=1.2)
        self.wait(0.4)
        self.play(FadeOut(act5), run_time=0.5)

        # ------------------------------------------------------------------
        # Act 6 (KP 439): HGO / ESO & Subspace Identification (N4SID)
        # ------------------------------------------------------------------
        eq6 = MathTex(
            r"\beta_{\text{LESO}} = [3\omega_o,\, 3\omega_o^2,\, \omega_o^3]^T \quad|\quad"
            r"\mathcal{O}_i = Y_f /_{U_f} W_p = \Gamma_i X_f \xrightarrow{\text{SVD}} (A,B,C,D,K)",
            font_size=22,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq6), run_time=0.8)

        bars = VGroup()
        vals = [2.4, 1.45, 0.78, 0.12, 0.09, 0.07]
        for idx, v in enumerate(vals):
            col = GREEN_C if idx < 3 else RED_C
            rect = Rectangle(width=0.55, height=v, color=col, fill_opacity=0.65)
            rect.move_to(np.array([-2.2 + idx * 0.9, -1.7 + v / 2, 0]))
            bars.add(rect)
        cut_line = DashedLine([-0.05, -1.8, 0], [-0.05, 0.85, 0], color=YELLOW_C, stroke_width=2.5)
        cut_lbl = Text("SVD 奇异值陡降定阶 n=3", font="Noto Sans CJK SC", font_size=16, color=YELLOW_C).next_to(
            cut_line, RIGHT, buff=0.2
        )
        lbl6 = Text(
            "高增益/ESO 观测器重构非线性状态与总扰动；N4SID 经 QR 斜投影与 SVD 免迭代辨识 MIMO 新息模型",
            font="Noto Sans CJK SC",
            font_size=17,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.28)
        act6 = VGroup(eq6, bars, cut_line, cut_lbl, lbl6)
        self.play(FadeIn(bars), Create(cut_line), FadeIn(cut_lbl, lbl6), run_time=1.2)
        self.wait(0.4)
        self.play(FadeOut(act6), run_time=0.5)

        # ------------------------------------------------------------------
        # Act 7 (KP 440): Aerospace Quaternion ADCS & Magnetorquer Desaturation
        # ------------------------------------------------------------------
        eq7 = MathTex(
            r"\dot{q} = \frac{1}{2} q \otimes \begin{bmatrix}0 \\ \omega\end{bmatrix},\quad"
            r"J\dot{\omega} + \omega\times(J\omega+h_w) = -\dot{h}_w + \tau_{\text{ext}},\quad"
            r"m = \frac{k_m}{\|B\|^2}(\Delta h_w \times B)",
            font_size=20,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(eq7), run_time=0.9)

        sat_body = Polygon(
            [-0.7, -0.5, 0], [0.7, -0.5, 0], [0.7, 0.5, 0], [-0.7, 0.5, 0],
            color=BLUE_C, fill_opacity=0.35, stroke_width=2.8,
        ).shift(DOWN * 0.55)
        wing_l = Rectangle(width=1.6, height=0.45, color=TEAL_C, fill_opacity=0.3).next_to(sat_body, LEFT, buff=0.05)
        wing_r = Rectangle(width=1.6, height=0.45, color=TEAL_C, fill_opacity=0.3).next_to(sat_body, RIGHT, buff=0.05)
        sat_grp = VGroup(sat_body, wing_l, wing_r)
        lbl7 = Text(
            "单位四元数消除万向节锁与退绕；反作用飞轮精密调姿，磁力矩器借轨道地磁场连续卸载角动量",
            font="Noto Sans CJK SC",
            font_size=17,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.28)
        self.play(FadeIn(sat_grp, lbl7), run_time=0.9)
        self.play(sat_grp.animate.rotate(0.45), run_time=1.0)
        self.wait(0.8)
