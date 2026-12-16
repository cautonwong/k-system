from manim import *


class EESec20CanfdSecbootDvfsPcieCts(Scene):
    """
    K-System Video Section 20 (Nodes 220-226):
    1. CAN / CAN-FD Non-Destructive Wired-AND Bit Arbitration & BRS Dual Bit-Rate
    2. Embedded Secure Boot Chain of Trust (BootROM RoT -> ECC/SHA -> TrustZone)
    3. Low-Power DVFS Cube Law (P_dyn = alpha * C * V^2 * f, P ~ V^3) & Sleep Domains
    4. High-Speed PCIe Gen4/5/6 NRZ vs PAM4 Eye Diagram (-9.54 dB SNR Penalty)
    5. Chip-Level Physical Implementation: Clock Tree Synthesis (CTS) Skew Balancing
    """

    def construct(self):
        # ==================== INTRO ====================
        title = Text(
            "CAN-FD 仲裁、安全启动、DVFS 立方律、PCIe PAM4 与 CTS 物理实现",
            font_size=24,
            color=TEAL_B,
        ).to_edge(UP, buff=0.28)
        sub = Text(
            "魏伟 · Twomey · Bogatin · Rabaey · Harris · Wakerly · Hawkins · Baker · Nagy · 毛忠宇 (节点 220-226)",
            font_size=14,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.12)
        self.play(Write(title), FadeIn(sub))
        self.wait(0.4)

        # ==================== ACT 1: CAN-FD ARBITRATION ====================
        sec1 = Text(
            "1. CAN / CAN-FD 线与非破坏性逐位仲裁与双比特率切换 (BRS)",
            font_size=18,
            color=BLUE_B,
        ).next_to(sub, DOWN, buff=0.24).to_edge(LEFT, buff=0.5)

        eq_can = MathTex(
            r"\text{Bus} = \bigwedge_i \text{TX}_i \;(0=\text{Dominant}), \qquad "
            r"t_{\text{PropSeg}} \ge 2\,t_{\text{prop}} + 2\,t_{\text{txrx}}",
            font_size=20,
            color=BLUE_A,
        ).next_to(sec1, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec1), Write(eq_can))
        self.wait(0.4)

        # ==================== ACT 2: SECURE BOOT CHAIN OF TRUST ====================
        sec2 = Text(
            "2. 嵌入式安全启动信任链 (BootROM RoT → ECC/AES → TrustZone)",
            font_size=18,
            color=YELLOW_B,
        ).next_to(eq_can, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_sec = MathTex(
            r"\text{RoT}_{\text{ROM}} \xrightarrow{\text{SHA-256 + ECDSA}} \text{BL1/BL2} "
            r"\xrightarrow{\text{OTP Anti-Rollback}} \text{Secure / NS World}",
            font_size=19,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec2), Write(eq_sec))
        self.wait(0.4)

        # ==================== ACT 3: DVFS CUBE LAW ====================
        sec3 = Text(
            "3. 低功耗嵌入式架构：DVFS 立方律与多电源域续航",
            font_size=18,
            color=GREEN_B,
        ).next_to(eq_sec, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_dvfs = MathTex(
            r"P_{\text{dyn}} = \alpha C V_{DD}^2 f, \quad f_{\max} \propto V_{DD} "
            r"\;\Rightarrow\; P_{\text{dyn}} \propto V_{DD}^3, \quad "
            r"I_{\text{avg}} = D I_{\text{act}} + (1-D) I_{\text{slp}}",
            font_size=19,
            color=GREEN_A,
        ).next_to(sec3, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec3), Write(eq_dvfs))
        self.wait(0.4)

        # ==================== ACT 4: PCIe PAM4 vs NRZ EYE ====================
        sec4 = Text(
            "4. PCIe Gen4/5/6 物理层：PAM4 相对 NRZ 的 -9.54 dB 眼图代价",
            font_size=18,
            color=ORANGE,
        ).next_to(eq_dvfs, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_pcie = MathTex(
            r"\Delta \text{SNR}_{\text{PAM4/NRZ}} = 20\log_{10}\!\left(\frac{1}{3}\right) \approx -9.54\;\text{dB}, \qquad "
            r"\text{BER}_{\text{pre-FEC}} \le 10^{-6}",
            font_size=19,
            color=GOLD_A,
        ).next_to(sec4, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec4), Write(eq_pcie))
        self.wait(0.4)

        # ==================== ACT 5: CLOCK TREE SYNTHESIS (CTS) ====================
        sec5 = Text(
            "5. 芯片级物理实现：CTS 时钟树偏斜平衡与 Multi-Vt 漏电签核",
            font_size=18,
            color=PURPLE_B,
        ).next_to(eq_pcie, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_cts = MathTex(
            r"t_{\text{skew}} = \max(t_{\text{clk}}) - \min(t_{\text{clk}}), \qquad "
            r"t_{cq} + t_{\text{comb}} + t_{\text{setup}} - t_{\text{skew}} \le T_{\text{clk}}",
            font_size=19,
            color=PURPLE_A,
        ).next_to(sec5, DOWN, buff=0.10).align_to(sec1, LEFT)

        footer = Text(
            "交互实验：docs/livebooks/ee-lab-canfd-dvfs-pcie.html · Linux 驱动底座与 HIL/DFT 测试闭环",
            font_size=15,
            color=TEAL_A,
        ).to_edge(DOWN, buff=0.22)

        self.play(FadeIn(sec5), Write(eq_cts))
        self.play(FadeIn(footer))
        self.wait(1.5)
