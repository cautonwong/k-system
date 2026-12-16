from manim import *


class EESec25CSMIMOMUSICICATinyML(Scene):
    """Wave 7 Manim scene covering KP 324-330:
    1. Compressed Sensing (RIP, L1 Basis Pursuit & OMP Greedy Sparse Recovery),
    2. Modern MIMO & Massive MIMO (SVD Parallel Channels, Water-Filling & ZF/MMSE Precoding),
    3. Nonlinear/Non-Stationary Analysis (HHT/EMD Instantaneous Frequency & Higher-Order Bispectrum),
    4. Array Super-Resolution (MUSIC/ESPRIT Subspace Decomposition & CRLB),
    5. Video Compression (2D DCT/DWT, RDO J = D + lambda R), FastICA & TinyML Fixed-Point DSP.
    """

    def construct(self):
        title = Text(
            "压缩感知、Massive MIMO、HHT/双谱、MUSIC/CRLB、视频 RDO、ICA 与 TinyML DSP",
            font_size=23,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Fessler Ch.8–11 + 张贤达 Ch.4,8–11 + Gallager Ch.3,9 + Smith Ch.26–27 + Lyons Ch.13 + Kuo Ch.3,10",
            font_size=15,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.14)
        self.play(Write(title), FadeIn(sub))

        # Section 1: Compressed Sensing (KP 324)
        sec1 = Text("1. 压缩感知：RIP 限制等距性、L1 凸优化与 OMP 贪婪重构 (KP 324)", font_size=19, color=BLUE_B)
        sec1.to_edge(LEFT).shift(UP * 1.95)
        eq1 = MathTex(
            r"(1-\delta_{2K})\|\mathbf{s}\|_2^2 \le \|\mathbf{A}\mathbf{s}\|_2^2 \le (1+\delta_{2K})\|\mathbf{s}\|_2^2, \quad \min \|\mathbf{s}\|_1 \;\text{s.t.}\; \|\mathbf{A}\mathbf{s}-\mathbf{y}\|_2 \le \varepsilon, \quad M \ge C K \ln(N/K)",
            font_size=18,
            color=BLUE_A,
        ).next_to(sec1, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec1), Write(eq1))
        self.wait(0.6)

        # Section 2: Modern MIMO & Massive MIMO (KP 325)
        sec2 = Text("2. Massive MIMO：SVD 注水容量与 ZF/MMSE 预编码 (KP 325)", font_size=19, color=YELLOW_B)
        sec2.next_to(eq1, DOWN, aligned_edge=LEFT, buff=0.24)
        eq2 = MathTex(
            r"\mathbf{H}=\mathbf{U}\mathbf{\Sigma}\mathbf{V}^H, \quad P_i=\left(\mu-\frac{\sigma_n^2}{\sigma_i^2}\right)_+, \quad C=\sum_i \log_2\!\left(1+\frac{P_i \sigma_i^2}{\sigma_n^2}\right), \quad \mathbf{W}_{\mathrm{MMSE}}=\mathbf{H}^H(\mathbf{H}\mathbf{H}^H+\alpha\mathbf{I})^{-1}",
            font_size=18,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec2), Write(eq2))
        self.wait(0.6)

        # Section 3: HHT/EMD & Higher-Order Statistics (KP 326)
        sec3 = Text("3. 非线性非平稳分析：HHT 瞬时频率与三阶累积量双谱 (KP 326)", font_size=19, color=GREEN_B)
        sec3.next_to(eq2, DOWN, aligned_edge=LEFT, buff=0.24)
        eq3 = MathTex(
            r"x(t)=\sum_k c_k(t)+r_n(t), \quad \omega_k(t)=\frac{d\theta_k(t)}{dt}, \quad B_x(\omega_1,\omega_2)=\sum_{\tau_1,\tau_2} c_{3x}(\tau_1,\tau_2)e^{-j(\omega_1\tau_1+\omega_2\tau_2)}",
            font_size=18,
            color=GREEN_A,
        ).next_to(sec3, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec3), Write(eq3))
        self.wait(0.6)

        # Section 4: MUSIC / ESPRIT Super-Resolution & CRLB (KP 327)
        sec4 = Text("4. 阵列超分辨谱估计：MUSIC/ESPRIT 子空间与 CRLB (KP 327)", font_size=19, color=ORANGE)
        sec4.next_to(eq3, DOWN, aligned_edge=LEFT, buff=0.24)
        eq4 = MathTex(
            r"P_{\mathrm{MUSIC}}(\theta)=\frac{1}{\mathbf{a}^H(\theta)\mathbf{U}_n\mathbf{U}_n^H\mathbf{a}(\theta)}, \quad \mathrm{Var}(\hat{\theta}) \ge \frac{6}{L\cdot\mathrm{SNR}\cdot M(M^2-1)\pi^2\cos^2\theta}",
            font_size=18,
            color=GOLD_A,
        ).next_to(sec4, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec4), Write(eq4))
        self.wait(0.8)

        # Transition to Part 2 (KP 328-330)
        self.play(FadeOut(VGroup(sec1, eq1, sec2, eq2, sec3, eq3, sec4, eq4)))

        # Section 5: Modern Image & Video Compression (KP 328)
        sec5 = Text("5. 现代图像与视频压缩：2D DCT/小波与拉格朗日率失真优化 (KP 328)", font_size=20, color=PURPLE_B)
        sec5.to_edge(LEFT).shift(UP * 1.75)
        eq5 = MathTex(
            r"J = D + \lambda R, \quad \lambda = -\frac{dD}{dR} \propto 2^{(\mathrm{QP}-12)/3}, \quad \mathrm{PSNR}=10\log_{10}\!\frac{255^2}{\mathrm{MSE}}",
            font_size=20,
            color=PURPLE_A,
        ).next_to(sec5, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec5), Write(eq5))
        self.wait(0.6)

        # Section 6: Blind Source Separation & FastICA (KP 329)
        sec6 = Text("6. 盲源分离与独立成分分析：白化与 FastICA 不动点迭代 (KP 329)", font_size=20, color=TEAL_B)
        sec6.next_to(eq5, DOWN, aligned_edge=LEFT, buff=0.32)
        eq6 = MathTex(
            r"\mathbf{z}=\mathbf{D}^{-1/2}\mathbf{E}^T\mathbf{x}, \quad \mathbf{w}^+ = \mathbb{E}[\mathbf{z}\,g(\mathbf{w}^T\mathbf{z})] - \mathbb{E}[g'(\mathbf{w}^T\mathbf{z})]\mathbf{w}, \quad J(y)=H(y_{\mathrm{gauss}})-H(y)\ge 0",
            font_size=19,
            color=TEAL_A,
        ).next_to(sec6, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec6), Write(eq6))
        self.wait(0.6)

        # Section 7: Edge AI & Lightweight TinyML DSP (KP 330)
        sec7 = Text("7. 边缘 AI 与 TinyML DSP：定点量化噪声、FFT 卷积与算子融合 (KP 330)", font_size=20, color=RED_B)
        sec7.next_to(eq6, DOWN, aligned_edge=LEFT, buff=0.32)
        eq7 = MathTex(
            r"\sigma_q^2 = \frac{\Delta^2}{12}, \quad \mathrm{SQNR}\approx 6.02B+1.76\text{ dB}, \quad r=S(q-Z), \quad T_{\mathrm{dsp}}+T_{\mathrm{infer}} < T_{\mathrm{hop}}",
            font_size=20,
            color=RED_A,
        ).next_to(sec7, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec7), Write(eq7))
        self.wait(1.2)
