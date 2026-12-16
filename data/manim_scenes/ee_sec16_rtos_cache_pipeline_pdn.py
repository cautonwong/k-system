from manim import *


class EESec16RTOSCachePipelinePDN(Scene):
    """
    K-System Video Section 16 (Nodes 215-219):
    1. Embedded MCU/SoC DMA Zero-Copy Ring Buffer & NVIC/PLIC Interrupt Nesting
    2. RTOS Preemptive Scheduling, Priority Inversion & Priority Inheritance (PIP)
    3. 5-Stage Pipeline Forwarding & Multi-Core MESI Cache Coherence
    4. Advanced PDN Target Impedance, Decoupling Anti-Resonance & SSN Ground Bounce
    """

    def construct(self):
        # ==================== INTRO ====================
        title = Text(
            "DMA 零拷贝、RTOS 优先级继承、流水线/MESI 与 PDN 反谐振",
            font_size=26,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Harris · Twomey · Bogatin · Johnson · Rabaey · Wakerly · 袁春风 · 汤勇明 · 毛忠宇 · 魏伟 (节点 215-219)",
            font_size=15,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.14)
        self.play(Write(title), FadeIn(sub))
        self.wait(0.5)

        # ==================== ACT 1: DMA ZERO-COPY & NVIC ====================
        sec1 = Text(
            "1. MCU/SoC 存储器映射、DMA 零拷贝与中断嵌套",
            font_size=20,
            color=BLUE_B,
        ).next_to(sub, DOWN, buff=0.28).to_edge(LEFT, buff=0.55)

        eq_dma = MathTex(
            r"T_{\text{ISR}} = t_{\text{lat}} + t_{\text{ctx}} + t_{\text{exec}}, \qquad "
            r"\text{Ring: } \text{next} = (\text{head}+1)\bmod 2^k",
            font_size=22,
            color=BLUE_A,
        ).next_to(sec1, DOWN, buff=0.14).align_to(sec1, LEFT)

        self.play(FadeIn(sec1), Write(eq_dma))
        self.wait(0.5)

        # ==================== ACT 2: RTOS PRIORITY INHERITANCE ====================
        sec2 = Text(
            "2. RTOS 抢占调度、优先级反转与优先级继承 (PIP)",
            font_size=20,
            color=YELLOW_B,
        ).next_to(eq_dma, DOWN, buff=0.28).align_to(sec1, LEFT)

        eq_rtos = MathTex(
            r"R_i = C_i + B_i + \sum_{j \in hp(i)} \left\lceil \frac{R_i}{T_j} \right\rceil C_j \le D_i, \qquad "
            r"\text{PIP: } P_{\text{eff}}(L) \leftarrow P(H)",
            font_size=22,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, buff=0.14).align_to(sec1, LEFT)

        self.play(FadeIn(sec2), Write(eq_rtos))
        self.wait(0.5)

        # ==================== ACT 3: PIPELINE FORWARDING & MESI ====================
        sec3 = Text(
            "3. 5 级流水线旁路前递与多核 MESI Cache 一致性",
            font_size=20,
            color=GREEN_B,
        ).next_to(eq_rtos, DOWN, buff=0.28).align_to(sec1, LEFT)

        eq_pipe = MathTex(
            r"\text{CPI} = 1 + p_{\text{LU}} \cdot 1 + p_{\text{br}} \cdot p_{\text{mis}} \cdot N_{\text{flush}}, \qquad "
            r"\text{MESI: } M \leftrightarrow E \leftrightarrow S \leftrightarrow I",
            font_size=22,
            color=GREEN_A,
        ).next_to(sec3, DOWN, buff=0.14).align_to(sec1, LEFT)

        self.play(FadeIn(sec3), Write(eq_pipe))
        self.wait(0.5)

        # ==================== ACT 4: PDN ANTI-RESONANCE & SSN ====================
        sec4 = Text(
            "4. 高速 PDN 目标阻抗、去耦电容反谐振与 SSN 地弹",
            font_size=20,
            color=PURPLE_B,
        ).next_to(eq_pipe, DOWN, buff=0.28).align_to(sec1, LEFT)

        eq_pdn = MathTex(
            r"Z_{\text{target}} = \frac{V_{DD}\cdot \Delta_{\text{rip}}}{\Delta I_{\max}}, \qquad "
            r"f_{\text{anti}} \approx \frac{1}{2\pi\sqrt{L_{\text{eq1}} C_2}}, \qquad "
            r"\Delta V_{\text{SSN}} = N_{\text{IO}}\, L_{\text{gnd}}\,\frac{di}{dt}",
            font_size=21,
            color=PURPLE_A,
        ).next_to(sec4, DOWN, buff=0.14).align_to(sec1, LEFT)

        footer = Text(
            "交互实验：docs/livebooks/ee-lab-rtos-cache-pdn.html · SVA 断言与形式化验证签核",
            font_size=16,
            color=TEAL_A,
        ).to_edge(DOWN, buff=0.26)

        self.play(FadeIn(sec4), Write(eq_pdn))
        self.play(FadeIn(footer))
        self.wait(1.5)
