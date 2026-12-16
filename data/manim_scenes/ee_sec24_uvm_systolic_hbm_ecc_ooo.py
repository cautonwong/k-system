from manim import *


class EESec24UvmSystolicHbmEccOoo(Scene):
    """
    K-System Video Section 24 (Nodes 227-233):
    1. Advanced Verification: SVA Implication, UVM Constrained Random & Formal BMC/k-Induction
    2. AI Systolic Array & Roofline Model + FPGA HLS Initiation Interval (II)
    3. Modern Memory Hierarchy: 6T SRAM SNM Butterfly, HBM3 1024-bit TSV & NAND WAF
    4. Functional Safety & Reliability: ISO 26262 ASIL-D, Lockstep, SECDED Syndrome & TMR
    5. Superscalar Out-of-Order ROB/TAGE/TLB & Chiplet UCIe / S-Parameter Co-Design
    """

    def construct(self):
        # ==================== INTRO ====================
        title = Text(
            "UVM 形式化验证、脉动阵列、HBM/SNM、SECDED 安全与乱序 ROB/UCIe",
            font_size=23,
            color=TEAL_B,
        ).to_edge(UP, buff=0.28)
        sub = Text(
            "Harris · Rabaey · Wakerly · Bogatin · Johnson · Baker · Hawkins · Twomey · Nagy · 袁春风 (节点 227-233)",
            font_size=13,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.12)
        self.play(Write(title), FadeIn(sub))
        self.wait(0.4)

        # ==================== ACT 1: SVA / UVM / FORMAL ====================
        sec1 = Text(
            "1. 高级硬件验证：SVA 并发断言、UVM 受约束随机与形式化验证",
            font_size=18,
            color=BLUE_B,
        ).next_to(sub, DOWN, buff=0.24).to_edge(LEFT, buff=0.5)

        eq_verif = MathTex(
            r"\text{req} \;\mapsto\; \#\#[1:3]\;\text{ack}, \qquad "
            r"\text{Coverage} = \text{Code} \cap \text{Functional} \xrightarrow{\text{BMC / } k\text{-Ind}} \text{Sign-off}",
            font_size=19,
            color=BLUE_A,
        ).next_to(sec1, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec1), Write(eq_verif))
        self.wait(0.4)

        # ==================== ACT 2: SYSTOLIC ARRAY, ROOFLINE & HLS ====================
        sec2 = Text(
            "2. 脉动阵列 Roofline 屋顶线与 FPGA HLS 启动间隔 (II)",
            font_size=18,
            color=YELLOW_B,
        ).next_to(eq_verif, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_sys = MathTex(
            r"\text{Perf} \le \min\!\left(2 N^2 f,\; \text{BW}_{\text{HBM}} \cdot I\right), \qquad "
            r"T_{\text{HLS}} = L + (M - 1)\cdot \text{II}",
            font_size=19,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec2), Write(eq_sys))
        self.wait(0.4)

        # ==================== ACT 3: 6T SRAM SNM, HBM3 & NAND FTL ====================
        sec3 = Text(
            "3. 现代存储进阶：6T SRAM 稳定度、HBM3 超宽带宽与 NAND 写放大",
            font_size=18,
            color=GREEN_B,
        ).next_to(eq_sys, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_mem = MathTex(
            r"\text{CR} = \frac{\beta_{\text{pd}}}{\beta_{\text{ax}}} \ge 1.2, \qquad "
            r"\text{BW}_{\text{HBM3}} = 1024 \times 6.4\;\text{Gbps} = 819.2\;\text{GB/s}, \qquad "
            r"\text{WAF} = \frac{W_{\text{NAND}}}{W_{\text{host}}}",
            font_size=18,
            color=GREEN_A,
        ).next_to(sec3, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec3), Write(eq_mem))
        self.wait(0.4)

        # ==================== ACT 4: ISO 26262, SECDED ECC & TMR ====================
        sec4 = Text(
            "4. 功能安全与容错：ISO 26262 ASIL-D、SECDED 伴随式与 TMR",
            font_size=18,
            color=ORANGE,
        ).next_to(eq_mem, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_ecc = MathTex(
            r"\mathbf{S} = \mathbf{H}\mathbf{r}^T \;\;(d_{\min}=4), \qquad "
            r"R_{\text{TMR}} = R^3 + 3 R^2 (1 - R), \qquad "
            r"\text{SPFM} \ge 99\%",
            font_size=19,
            color=GOLD_A,
        ).next_to(sec4, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec4), Write(eq_ecc))
        self.wait(0.4)

        # ==================== ACT 5: OOO ROB/TAGE/TLB & UCIE ====================
        sec5 = Text(
            "5. 乱序微架构 (ROB/TAGE/TLB) 与 Chiplet UCIe / S 参数封装协同",
            font_size=18,
            color=PURPLE_B,
        ).next_to(eq_ecc, DOWN, buff=0.22).align_to(sec1, LEFT)

        eq_ooo = MathTex(
            r"\text{CPI} = \text{CPI}_{\text{base}} + f_{\text{br}}(1-\text{Acc}_{\text{TAGE}})P_{\text{flush}} + \text{CPI}_{\text{PTW}}, \qquad "
            r"S_{21,\text{dB}} = 20\log_{10}|S_{21}|",
            font_size=18,
            color=PURPLE_A,
        ).next_to(sec5, DOWN, buff=0.10).align_to(sec1, LEFT)

        footer = Text(
            "交互实验：docs/livebooks/ee-lab-systolic-ecc-ooo.html · 脉动阵列 / SECDED ECC / 乱序 ROB",
            font_size=15,
            color=TEAL_A,
        ).to_edge(DOWN, buff=0.22)

        self.play(FadeIn(sec5), Write(eq_ooo))
        self.play(FadeIn(footer))
        self.wait(1.5)
