"""k-system EE Manim Scene 22: CBF Safety Filter, 2-DOF Robotics, VSG Swing Inertia, Thermal RC & Consensus.

Covers Wave 6 Industrial Capstone nodes 420-426:
- 420: RL & Data-Driven Control: LQR to Policy Gradient, Control Barrier Function (CBF) & Sim2Real
- 421: Robot Kinematics, Lagrangian/Newton-Euler Dynamics & Computed-Torque / Impedance Control
- 422: EV Powertrain Core: Bidirectional OBC/DCDC, 3-Level NPC/T-Type Inverter & Regenerative Braking
- 423: DC/AC Microgrid & PCS: Droop Control, Virtual Synchronous Generator (VSG) & Black Start
- 424: Fault Diagnosis & Fault-Tolerant Control (FTC): Residual Observer & Graceful Degradation
- 425: Power Semiconductor Thermal Management & Reliability: Foster/Cauer Z_th(t) & Power Cycling
- 426: Multi-Agent Coordination & Distributed Control: Graph Laplacian Consensus & Delay Compensation

Render via GitHub Actions (.github/workflows/manim-render.yml):
    manim -qh data/manim_scenes/ee_sec22_cbf_robotics_vsg_thermal_consensus.py EECBFRoboticsVSGThermalConsensus
"""

import numpy as np
from manim import (
    BLUE_C, DOWN, GREEN_C, LEFT, ORANGE, PURPLE_C, RED_C, RIGHT, TEAL_C, UP, WHITE, YELLOW_C,
    Axes, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, Line, MathTex, Rectangle,
    Scene, Text, VGroup, Write,
)


class EECBFRoboticsVSGThermalConsensus(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"

        title = Text(
            "电子工程主线 22 · CBF 安全滤波、机器人动力学、VSG 惯量、热网络与一致性",
            font="Noto Sans CJK SC",
            font_size=26,
            color=WHITE,
        ).to_edge(UP, buff=0.30)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)

        # ------------------------------------------------------------------
        # Act 1: Control Barrier Function (CBF) Safe Set & QP Safety Filter
        # ------------------------------------------------------------------
        cbf_eq = MathTex(
            r"\mathcal{C}=\{x:h(x)\ge 0\} \quad|\quad "
            r"u^*=\arg\min_u \|u-u_{\mathrm{nom}}\|^2\ \text{s.t.}\ L_f h + L_g h\,u + \alpha(h)\ge 0",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(cbf_eq), run_time=1.0)

        safe_circle = Circle(radius=1.85, color=GREEN_C, stroke_width=3.2).shift(DOWN * 0.65)
        safe_lbl = Text("安全集 C: h(x) ≥ 0", font="Noto Sans CJK SC", font_size=18, color=GREEN_C).move_to(
            safe_circle.get_top() + DOWN * 0.35
        )

        # Nominal unsafe trajectory crossing outside the safe boundary
        nom_pts = [
            safe_circle.get_center() + np.array([x, y, 0.0])
            for x, y in [(-1.2, -0.7), (-0.4, -0.3), (0.5, 0.2), (1.35, 0.75), (2.25, 1.35)]
        ]
        nom_lines = VGroup(*[
            DashedLine(nom_pts[i], nom_pts[i + 1], color=RED_C, stroke_width=2.8)
            for i in range(len(nom_pts) - 1)
        ])

        # CBF-filtered safe trajectory curving smoothly along the boundary
        cbf_pts = [
            safe_circle.get_center() + np.array([x, y, 0.0])
            for x, y in [(-1.2, -0.7), (-0.4, -0.3), (0.45, 0.18), (1.18, 0.68), (1.42, 0.92), (1.28, 1.18)]
        ]
        cbf_lines = VGroup(*[
            Line(cbf_pts[i], cbf_pts[i + 1], color=TEAL_C, stroke_width=3.5)
            for i in range(len(cbf_pts) - 1)
        ])

        act1_lbl = Text(
            "CBF-QP 安全滤波器以最小修正量拦截越界名义策略，严格保证状态前向不变性",
            font="Noto Sans CJK SC",
            font_size=19,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.30)

        self.play(Create(safe_circle), FadeIn(safe_lbl), FadeIn(act1_lbl))
        self.play(Create(nom_lines), run_time=1.2)
        self.play(Create(cbf_lines), run_time=1.5)
        self.wait(0.4)
        self.play(FadeOut(VGroup(safe_circle, safe_lbl, nom_lines, cbf_lines, act1_lbl, cbf_eq)))

        # ------------------------------------------------------------------
        # Act 2: 2-DOF Planar Robot Arm Lagrangian Dynamics & Impedance Control
        # ------------------------------------------------------------------
        rob_eq = MathTex(
            r"M(q)\ddot{q} + C(q,\dot{q})\dot{q} + G(q) = \tau + J^T(q)F_{\mathrm{ext}} \quad|\quad "
            r"M_d\Delta\ddot{x} + B_d\Delta\dot{x} + K_p\Delta x = F_{\mathrm{ext}}",
            font_size=22,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(rob_eq), run_time=1.0)

        base = np.array([-2.2, -1.6, 0.0])
        l1, l2 = 2.0, 1.65
        q1, q2 = 0.72, -0.58
        j1 = base + np.array([l1 * np.cos(q1), l1 * np.sin(q1), 0.0])
        ee = j1 + np.array([l2 * np.cos(q1 + q2), l2 * np.sin(q1 + q2), 0.0])

        link1 = Line(base, j1, color=BLUE_C, stroke_width=8)
        link2 = Line(j1, ee, color=TEAL_C, stroke_width=6)
        base_dot = Dot(base, color=WHITE, radius=0.11)
        j1_dot = Dot(j1, color=ORANGE, radius=0.09)
        ee_dot = Dot(ee, color=GREEN_C, radius=0.10)
        f_vec = Line(ee, ee + RIGHT * 1.4, color=RED_C, stroke_width=4)
        f_lbl = Text("F_ext → 柔顺偏移 Δx = F_ext / K_p", font="Noto Sans CJK SC", font_size=18, color=RED_C).next_to(
            f_vec, RIGHT, buff=0.15
        )
        act2_lbl = Text(
            "计算力矩法通过逆动力学抵消非线性耦合，阻抗控制赋予末端虚拟弹簧-阻尼柔顺性",
            font="Noto Sans CJK SC",
            font_size=19,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.30)

        rob_group = VGroup(link1, link2, base_dot, j1_dot, ee_dot, f_vec, f_lbl)
        self.play(Create(link1), Create(link2), FadeIn(base_dot, j1_dot, ee_dot), FadeIn(act2_lbl))
        self.play(Create(f_vec), FadeIn(f_lbl), run_time=1.0)
        self.wait(0.5)
        self.play(FadeOut(VGroup(rob_group, act2_lbl, rob_eq)))

        # ------------------------------------------------------------------
        # Act 3: Microgrid VSG Swing Equation & Virtual Inertia Frequency Step
        # ------------------------------------------------------------------
        vsg_eq = MathTex(
            r"2H\frac{d\Delta f}{dt} + D_p\Delta f = \Delta P_m - \Delta P_{\mathrm{load}} \quad|\quad "
            r"\mathrm{RoCoF} = -\frac{\Delta P_{\mathrm{load}}\,f_0}{2H}",
            font_size=24,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(vsg_eq), run_time=1.0)

        ax_f = Axes(
            x_range=[0, 10, 2],
            y_range=[49.0, 50.2, 0.3],
            x_length=9.0,
            y_length=3.3,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65)

        droop_curve = ax_f.plot(
            lambda t: 50.0 if t < 1.0 else 50.0 - 0.55 * (1.0 - np.exp(-(t - 1.0) / 0.15)),
            x_range=[0.0, 10.0, 0.05],
            color=RED_C,
            stroke_width=2.6,
        )
        vsg_curve = ax_f.plot(
            lambda t: 50.0 if t < 1.0 else 50.0 - 0.55 * (1.0 - np.exp(-0.45 * (t - 1.0)) * (
                np.cos(1.1 * (t - 1.0)) + 0.35 * np.sin(1.1 * (t - 1.0))
            )),
            x_range=[0.0, 10.0, 0.05],
            color=TEAL_C,
            stroke_width=3.5,
        )
        act3_lbl = Text(
            "构网型 VSG 通过虚拟惯量 H 显著抑制初始 RoCoF 并改善微电网频率最低点 Nadir",
            font="Noto Sans CJK SC",
            font_size=19,
            color=TEAL_C,
        ).to_edge(DOWN, buff=0.30)

        self.play(Create(ax_f), FadeIn(act3_lbl))
        self.play(Create(droop_curve), run_time=1.2)
        self.play(Create(vsg_curve), run_time=1.5)
        self.wait(0.4)
        self.play(FadeOut(VGroup(ax_f, droop_curve, vsg_curve, act3_lbl, vsg_eq)))

        # ------------------------------------------------------------------
        # Act 4: Power Semiconductor Foster/Cauer Thermal RC Network & T_j(t)
        # ------------------------------------------------------------------
        th_eq = MathTex(
            r"Z_{\mathrm{th}}(t) = \sum_{i=1}^{N} R_i\left(1 - e^{-t/\tau_i}\right) \quad|\quad "
            r"N_f \propto (\Delta T_j)^{-\beta}\exp\!\left(\frac{E_a}{k_B T_{j,m}}\right)",
            font_size=23,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(th_eq), run_time=1.0)

        ax_th = Axes(
            x_range=[0, 8, 2],
            y_range=[60, 160, 25],
            x_length=9.0,
            y_length=3.3,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(DOWN * 0.65)

        tj_curve = ax_th.plot(
            lambda t: 112.0 + 18.0 * np.sin(np.pi * t) - 6.0 * np.cos(2 * np.pi * t),
            x_range=[0.0, 8.0, 0.04],
            color=ORANGE,
            stroke_width=3.4,
        )
        lim_line = DashedLine(
            ax_th.c2p(0, 150),
            ax_th.c2p(8, 150),
            color=RED_C,
            stroke_width=2.4,
        )
        act4_lbl = Text(
            "Foster/Cauer 瞬态热阻网络实时估算脉冲结温 T_j(t) 与温摆 ΔT_j，支撑功率循环寿命预测",
            font="Noto Sans CJK SC",
            font_size=19,
            color=ORANGE,
        ).to_edge(DOWN, buff=0.30)

        self.play(Create(ax_th), Create(lim_line), FadeIn(act4_lbl))
        self.play(Create(tj_curve), run_time=1.6)
        self.wait(0.4)
        self.play(FadeOut(VGroup(ax_th, lim_line, tj_curve, act4_lbl, th_eq)))

        # ------------------------------------------------------------------
        # Act 5: Multi-Agent Graph Laplacian Consensus Protocol
        # ------------------------------------------------------------------
        con_eq = MathTex(
            r"\dot{x} = -L x,\quad L = D - A \quad|\quad "
            r"\lim_{t\to\infty} x_i(t) = \bar{x},\ \text{收敛速率} \propto \lambda_2(L)",
            font_size=24,
            color=YELLOW_C,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(con_eq), run_time=1.0)

        # Left: 5-node undirected communication graph
        angles = np.linspace(0, 2 * np.pi, 5, endpoint=False) + np.pi / 2
        g_center = np.array([-3.2, -0.65, 0.0])
        node_pos = [g_center + np.array([1.45 * np.cos(a), 1.45 * np.sin(a), 0.0]) for a in angles]
        edges_idx = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2), (1, 3)]
        g_edges = VGroup(*[Line(node_pos[u], node_pos[v], color="#64748B", stroke_width=2.2) for u, v in edges_idx])
        g_nodes = VGroup(*[Dot(p, color=TEAL_C, radius=0.14) for p in node_pos])

        # Right: Consensus convergence curves
        ax_c = Axes(
            x_range=[0, 5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=5.4,
            y_length=3.1,
            axis_config={"color": "#94A3B8", "include_numbers": True},
        ).shift(RIGHT * 2.2 + DOWN * 0.65)

        x0_vals = [2.1, 1.0, -0.3, -1.2, -1.6]
        colors = [TEAL_C, ORANGE, PURPLE_C, GREEN_C, BLUE_C]
        c_curves = VGroup(*[
            ax_c.plot(
                lambda t, x0=v: x0 * np.exp(-0.95 * t),
                x_range=[0.0, 5.0, 0.05],
                color=col,
                stroke_width=2.8,
            )
            for v, col in zip(x0_vals, colors)
        ])
        act5_lbl = Text(
            "连通图拉普拉斯矩阵第二小特征值 λ₂(L) > 0 保证多智能体分布式状态指数收敛至共识均值",
            font="Noto Sans CJK SC",
            font_size=19,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.30)

        self.play(Create(g_edges), FadeIn(g_nodes), Create(ax_c), FadeIn(act5_lbl))
        self.play(Create(c_curves), run_time=1.8)
        self.wait(0.8)
