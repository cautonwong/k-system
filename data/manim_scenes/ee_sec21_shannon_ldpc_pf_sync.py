from manim import *


class EESec21ShannonLDPCPFSync(Scene):
    """Wave 6 Manim scene covering KP 318-323:
    1. Shannon Capacity Limit (C = B log2(1+SNR), Eb/N0 >= -1.59 dB) & Rate-Distortion,
    2. LDPC Tanner Graph Belief Propagation (Check/Variable Node LLR) & Polar Polarization,
    3. Particle Filter (SMC) Importance Weighting, ESS Degeneracy & Systematic Resampling,
    4. Zadoff-Chu CAZAC Frame Sync, Schmidl-Cox CFO Estimation & LS/LMMSE Channel Estimation.
    """

    def construct(self):
        title = Text(
            "香农容量极限、LDPC 置信传播、粒子滤波与 Zadoff-Chu 全链路同步",
            font_size=25,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Gallager Ch.1,8 + 张贤达 Ch.6,9 + Brown & Hwang Ch.9 + Fadali Ch.8 + Kuo Ch.8–10 + Fessler Ch.9",
            font_size=16,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.14)
        self.play(Write(title), FadeIn(sub))

        # Section 1: Shannon Capacity & Rate-Distortion Limit
        sec1 = Text("1. 香农信道容量极限与率失真边界 (KP 322)", font_size=20, color=BLUE_B)
        sec1.to_edge(LEFT).shift(UP * 1.75)
        eq1 = MathTex(
            r"C = B\log_2\!\left(1 + \frac{P}{N_0 B}\right), \quad \frac{E_b}{N_0} > \frac{2^{C/B}-1}{C/B} \xrightarrow{C/B \to 0} \ln 2 \approx -1.59\text{ dB}, \quad R(D) = \frac{1}{2}\log_2\!\frac{\sigma_x^2}{D}",
            font_size=19,
            color=BLUE_A,
        ).next_to(sec1, DOWN, aligned_edge=LEFT, buff=0.14)
        self.play(FadeIn(sec1), Write(eq1))
        self.wait(0.6)

        # Section 2: LDPC Tanner Graph Belief Propagation (Sum-Product / Min-Sum)
        sec2 = Text("2. 现代信道编码：LDPC Tanner 图置信传播与极化码 (KP 318)", font_size=20, color=YELLOW_B)
        sec2.next_to(eq1, DOWN, aligned_edge=LEFT, buff=0.28)
        eq2 = MathTex(
            r"L_{v \to c} = L_{\mathrm{ch},v} + \sum_{c' \in \mathcal{N}(v)\setminus c} L_{c' \to v}, \quad L_{c \to v} \approx \left(\prod_{v' \neq v}\mathrm{sgn}(L_{v'\to c})\right)\min_{v' \neq v}\left|L_{v' \to c}\right|",
            font_size=19,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, aligned_edge=LEFT, buff=0.14)
        self.play(FadeIn(sec2), Write(eq2))
        self.wait(0.6)

        # Section 3: Particle Filter (SMC) Importance Resampling & ESS
        sec3 = Text("3. 粒子滤波 (SMC) 重要性采样、退化度 ESS 与系统重采样 (KP 320)", font_size=20, color=GREEN_B)
        sec3.next_to(eq2, DOWN, aligned_edge=LEFT, buff=0.28)
        eq3 = MathTex(
            r"w_k^{(i)} \propto w_{k-1}^{(i)}\,p\!\left(\mathbf{z}_k \mid \mathbf{x}_k^{(i)}\right), \quad N_{\mathrm{eff}} = \frac{1}{\sum_{i=1}^{N}\left(\tilde{w}_k^{(i)}\right)^2} < N_{\mathrm{th}} \;\Rightarrow\; \text{Systematic Resampling}",
            font_size=19,
            color=GREEN_A,
        ).next_to(sec3, DOWN, aligned_edge=LEFT, buff=0.14)
        self.play(FadeIn(sec3), Write(eq3))
        self.wait(0.6)

        # Section 4: Zadoff-Chu Frame Sync, CFO & LS/LMMSE Channel Estimation
        sec4 = Text("4. 通信同步全链路：Zadoff-Chu 帧同步、频偏估计与 LMMSE 信道估计 (KP 323)", font_size=20, color=ORANGE)
        sec4.next_to(eq3, DOWN, aligned_edge=LEFT, buff=0.28)
        eq4 = MathTex(
            r"x_u[n] = e^{-j\frac{\pi u n(n+1)}{N_{\mathrm{ZC}}}}, \quad \hat{\varepsilon} = \frac{1}{2\pi}\arg\!\left(\sum r^*[n]\,r[n+L]\right), \quad \hat{\mathbf{h}}_{\mathrm{LMMSE}} = \mathbf{R}_{hh}\!\left(\mathbf{R}_{hh} + \frac{\beta}{\mathrm{SNR}}\mathbf{I}\right)^{-1}\!\hat{\mathbf{h}}_{\mathrm{LS}}",
            font_size=18,
            color=GOLD_A,
        ).next_to(sec4, DOWN, aligned_edge=LEFT, buff=0.14)
        self.play(FadeIn(sec4), Write(eq4))
        self.wait(1.5)
