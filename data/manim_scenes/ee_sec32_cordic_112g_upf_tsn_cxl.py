from manim import *


class EESec32Cordic112gUpfTsnCxl(Scene):
    """
    K-System Video Section 32 (Nodes 241-247):
    1. Baseband Hardware Acceleration: Viterbi/LDPC Decoders, CORDIC Pipeline & Fixed-Point SQNR
    2. High-Speed Data Center Switching: 112G PAM4 ADC-DSP, VOQ Shared Buffer & RoCEv2/RDMA Offload
    3. SoC Power Management & UPF Flow: Multi-Voltage Level Shifter, Isolation, Retention & Power Gating
    4. Modern Memory Interfaces: LPDDR5X/GDDR6 Write Leveling, DQ DFE & On-Die ECC
    5. Autonomous/Robotics Real-Time SoC (TSN 802.1Qbv, WWDT), CGRA Spatial Mapping & IOMMU/SR-IOV/CXL Pooling
    """

    def construct(self):
        # ==================== INTRO ====================
        title = Text(
            "CORDIC/LDPC 基带、112G PAM4 交换、UPF 电源门控、LPDDR5X、TSN、CGRA 与 CXL",
            font_size=20,
            color=TEAL_B,
        ).to_edge(UP, buff=0.25)
        sub = Text(
            "Nagy · Bogatin · Rabaey · Harris · Baker · Hawkins · Johnson · Wakerly · Twomey · 袁春风 · 汤勇明 · 王剑宇 · 毛忠宇 · 魏伟 (节点 241-247)",
            font_size=11.5,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.09)
        self.play(Write(title), FadeIn(sub))
        self.wait(0.4)

        # ==================== ACT 1: BASEBAND CORDIC & 112G PAM4 ====================
        sec1 = Text(
            "1. 基带 CORDIC 移位旋转 / 定点 SQNR 与 112G PAM4 交换 VOQ",
            font_size=16.5,
            color=BLUE_B,
        ).next_to(sub, DOWN, buff=0.20).to_edge(LEFT, buff=0.45)

        eq_bb_pam4 = MathTex(
            r"x_{i+1} = x_i - d_i y_i 2^{-i},\quad "
            r"\text{SQNR} \approx 6.02B + 1.76\text{ dB},\quad "
            r"\text{Headroom}_{\text{PFC}} = \text{BW}\cdot(\text{RTT} + t_{\text{proc}})",
            font_size=17,
            color=BLUE_A,
        ).next_to(sec1, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec1), Write(eq_bb_pam4))
        self.wait(0.4)

        # ==================== ACT 2: UPF POWER GATING & LPDDR5X DFE ====================
        sec2 = Text(
            "2. UPF 多电压域电源门控漏电 与 LPDDR5X/GDDR6 DFE 均衡",
            font_size=16.5,
            color=YELLOW_B,
        ).next_to(eq_bb_pam4, DOWN, buff=0.18).align_to(sec1, LEFT)

        eq_upf_ddr = MathTex(
            r"I_{\text{leak}} \propto 10^{-\Delta V_{\text{th}}/S},\qquad "
            r"t_{\text{ramp}} \ge \frac{C\Delta V}{I_{\text{inrush}}},\qquad "
            r"y_{\text{eq}}[k] = y[k] - h_1 d[k-1] - h_2 d[k-2]",
            font_size=17,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec2), Write(eq_upf_ddr))
        self.wait(0.4)

        # ==================== ACT 3: TSN, CGRA & CXL POOLING ====================
        sec3 = Text(
            "3. 自动驾驶 TSN 802.1Qbv、CGRA 模调度 与 IOMMU/SR-IOV/CXL 池化",
            font_size=16.5,
            color=GREEN_B,
        ).next_to(eq_upf_ddr, DOWN, buff=0.18).align_to(sec1, LEFT)

        eq_tsn_cxl = MathTex(
            r"\text{MII} = \max(\text{ResMII}, \text{RecMII}),\qquad "
            r"T_{\text{avg}} = p_{\text{local}} T_{\text{DDR5}} + (1 - p_{\text{local}}) T_{\text{CXL}}",
            font_size=17,
            color=GREEN_A,
        ).next_to(sec3, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec3), Write(eq_tsn_cxl))
        self.wait(0.5)

        # ==================== SUMMARY FLOW BOXES ====================
        labels = [
            ("241 基带", "CORDIC/LDPC", TEAL),
            ("242 交换", "112G/VOQ/RDMA", BLUE),
            ("243 UPF", "LS/ISO/RFF", ORANGE),
            ("244 存储", "LPDDR5X/DFE", YELLOW),
            ("245 实时", "TSN/WWDT", GREEN),
            ("246 CGRA", "空间映射/II", PURPLE),
            ("247 虚拟化", "SMMU/CXL", RED),
        ]
        boxes = VGroup()
        for head, body, col in labels:
            rect = RoundedRectangle(
                corner_radius=0.10, width=1.65, height=0.88, color=col, fill_opacity=0.16
            )
            t_head = Text(head, font_size=13, color=col, weight=BOLD)
            t_body = Text(body, font_size=11, color=WHITE)
            txt = VGroup(t_head, t_body).arrange(DOWN, buff=0.06).move_to(rect)
            boxes.add(VGroup(rect, txt))

        boxes.arrange(RIGHT, buff=0.16).to_edge(DOWN, buff=0.42)
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.15) for b in boxes], lag_ratio=0.08))
        self.wait(1.0)
