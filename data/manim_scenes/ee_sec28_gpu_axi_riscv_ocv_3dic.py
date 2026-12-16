from manim import *


class EESec28GpuAxiRiscvOcv3dic(Scene):
    """
    K-System Video Section 28 (Nodes 234-240):
    1. GPU SIMT Microarchitecture: Warp Occupancy, Divergence, Shared-Mem Bank Conflict & Tensor Core
    2. On-Chip Interconnects: AXI4 5-Channel Outstanding Burst/Out-of-Order ID & AMBA CHI Directory Coherence
    3. RISC-V ISA & Extensions: M/S/U Privileges, RVV Vector Length Agnostic (VLA) & RoCC Coprocessor
    4. Advanced STA Sign-off: OCV -> AOCV -> POCV Gaussian Sigma, Crosstalk SI Delay & MCMM
    5. Hardware Security Side-Channel (DPA/CPA, Boolean Masking, PUF), 3D-IC TSV/Hybrid Bonding/IR-Drop & Async GALS
    """

    def construct(self):
        # ==================== INTRO ====================
        title = Text(
            "GPU SIMT、AXI4/CHI、RISC-V RVV、POCV、侧信道 PUF、3D-IC 与异步 GALS",
            font_size=22,
            color=TEAL_B,
        ).to_edge(UP, buff=0.26)
        sub = Text(
            "Harris · Rabaey · Wakerly · Baker · Hawkins · Bogatin · Johnson · Nagy · Twomey · 袁春风 · 汤勇明 (节点 234-240)",
            font_size=12.5,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.10)
        self.play(Write(title), FadeIn(sub))
        self.wait(0.4)

        # ==================== ACT 1: GPU SIMT & AXI4/CHI ====================
        sec1 = Text(
            "1. GPU SIMT 占用率/Bank 冲突 与 AXI4 Outstanding 流水",
            font_size=17,
            color=BLUE_B,
        ).next_to(sub, DOWN, buff=0.22).to_edge(LEFT, buff=0.45)

        eq_gpu_axi = MathTex(
            r"\text{Way} = \gcd(\text{Stride}, 32), \qquad "
            r"\text{BW}_{\text{AXI4}} = \text{BW}_{\text{peak}} \cdot \min\!\left(1,\;\frac{\text{Out}\cdot \text{Burst}}{\text{RTT}}\right)",
            font_size=18,
            color=BLUE_A,
        ).next_to(sec1, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec1), Write(eq_gpu_axi))
        self.wait(0.4)

        # ==================== ACT 2: RISC-V RVV & POCV STA ====================
        sec2 = Text(
            "2. RISC-V 矢量扩展 (RVV) 与 POCV 高斯统计时序签核",
            font_size=17,
            color=YELLOW_B,
        ).next_to(eq_gpu_axi, DOWN, buff=0.20).align_to(sec1, LEFT)

        eq_rvv_pocv = MathTex(
            r"\text{VLMAX} = \frac{\text{VLEN}}{\text{SEW}} \cdot \text{LMUL}, \qquad "
            r"T_{\text{POCV}} = \sum_{i=1}^{N}\mu_i + 3\sqrt{\sum_{i=1}^{N}\sigma_i^2} \;<\; \sum_{i=1}^{N}(\mu_i + 3\sigma_i)",
            font_size=18,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec2), Write(eq_rvv_pocv))
        self.wait(0.4)

        # ==================== ACT 3: SIDE-CHANNEL CPA & PUF ====================
        sec3 = Text(
            "3. 硬件安全侧信道 CPA 相关峰、布尔掩码与 PUF 硅指纹",
            font_size=17,
            color=RED_B,
        ).next_to(eq_rvv_pocv, DOWN, buff=0.20).align_to(sec1, LEFT)

        eq_sec = MathTex(
            r"\rho_{k,t} = \frac{\text{Cov}(H_k, P_t)}{\sigma_{H_k}\sigma_{P_t}}, \qquad "
            r"x' = x \oplus m \;\Rightarrow\; I(x; x') = 0, \qquad "
            r"\text{HD}_{\text{inter}}(\text{PUF}) \approx 50\%",
            font_size=18,
            color=RED_A,
        ).next_to(sec3, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec3), Write(eq_sec))
        self.wait(0.4)

        # ==================== ACT 4: 3D-IC TSV/HYBRID BONDING & ASYNC GALS ====================
        sec4 = Text(
            "4. 3D-IC 混合键合/IR-Drop 与异步 Muller C-Element / GALS",
            font_size=17,
            color=GREEN_B,
        ).next_to(eq_sec, DOWN, buff=0.20).align_to(sec1, LEFT)

        eq_3d_async = MathTex(
            r"\Delta V_{\text{IR}} = I_{\text{peak}}\!\left(R_{\text{pkg}} + \frac{R_{\text{TSV}}}{N_{\text{TSV}}}\right), \qquad "
            r"Y^{+} = A\cdot B + (A + B)\cdot Y",
            font_size=18,
            color=GREEN_A,
        ).next_to(sec4, DOWN, buff=0.10).align_to(sec1, LEFT)

        self.play(FadeIn(sec4), Write(eq_3d_async))
        self.wait(0.8)

        # ==================== CLOSING ====================
        closing = Text(
            "交互实验：docs/livebooks/ee-lab-gpu-axi-ocv.html · K-System Wave 8",
            font_size=15,
            color=TEAL_A,
        ).to_edge(DOWN, buff=0.28)
        self.play(FadeIn(closing))
        self.wait(1.0)
