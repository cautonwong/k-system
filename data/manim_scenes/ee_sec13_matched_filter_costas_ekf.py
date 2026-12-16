from manim import *


class EESec13MatchedFilterCostasEKF(Scene):
    """Wave 4 Manim scene covering KP 305-312:
    Spectral Estimation, Adaptive LMS/RLS, STFT/Wavelet, Matched Filter & RC ISI,
    Costas Loop Carrier Sync, 2D Nonlinear EKF/UKF, and Q15 Fixed-Point DSP.
    """

    def construct(self):
        title = Text(
            "匹配滤波、Costas 载波同步、非线性 EKF 与 Q15 定点 DSP",
            font_size=28,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Lyons Ch.5,8,12 + Smith Ch.4,17,28 + Fadali Ch.4,7 + Zhang Ch.3-8 + Bozic Ch.4,7",
            font_size=18,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.18)
        self.play(Write(title), FadeIn(sub))

        # Section 1: Matched Filter & Raised-Cosine Nyquist ISI
        sec1 = Text("1. 匹配滤波最大 SNR 与升余弦无 ISI 脉冲成形", font_size=22, color=BLUE_B)
        sec1.to_edge(LEFT).shift(UP * 1.65)
        eq1 = MathTex(
            r"h_{\mathrm{opt}}(t) = s^*(T - t), \quad \mathrm{SNR}_{\max} = \frac{2 E_s}{N_0}, \quad p(n T_s) = \delta[n]",
            font_size=24,
            color=BLUE_A,
        ).next_to(sec1, DOWN, aligned_edge=LEFT, buff=0.18)
        self.play(FadeIn(sec1), Write(eq1))
        self.wait(0.6)

        # Section 2: Costas Loop Carrier Phase Recovery
        sec2 = Text("2. Costas 环载波同步与二阶环路相位锁定", font_size=22, color=YELLOW_B)
        sec2.next_to(eq1, DOWN, aligned_edge=LEFT, buff=0.32)
        eq2 = MathTex(
            r"e[k] = I[k] \cdot Q[k] \propto \frac{1}{2}\sin(2\theta_e[k]), \quad \theta_{\mathrm{NCO}}[k+1] = \theta_{\mathrm{NCO}}[k] + K_p e[k] + K_i \sum e",
            font_size=23,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, aligned_edge=LEFT, buff=0.18)
        self.play(FadeIn(sec2), Write(eq2))
        self.wait(0.6)

        # Section 3: 2D Nonlinear EKF Polar Range-Bearing Linearization
        sec3 = Text("3. 2D 极坐标非线性 EKF 雅可比与协方差更新", font_size=22, color=GREEN_B)
        sec3.next_to(eq2, DOWN, aligned_edge=LEFT, buff=0.32)
        eq3 = MathTex(
            r"\mathbf{h}(\mathbf{x}) = \begin{bmatrix}\sqrt{x^2+y^2} \\ \mathrm{atan2}(y,x)\end{bmatrix}, \quad \mathbf{H}_k = \left.\frac{\partial \mathbf{h}}{\partial \mathbf{x}}\right|_{\hat{\mathbf{x}}_{k|k-1}}, \quad \mathbf{K}_k = \mathbf{P}_{k|k-1}\mathbf{H}_k^T(\mathbf{H}_k\mathbf{P}_{k|k-1}\mathbf{H}_k^T+\mathbf{R}_k)^{-1}",
            font_size=21,
            color=GREEN_A,
        ).next_to(sec3, DOWN, aligned_edge=LEFT, buff=0.18)
        self.play(FadeIn(sec3), Write(eq3))
        self.wait(0.6)

        # Section 4: Q15 Fixed-Point Quantization SNR & Saturation
        sec4 = Text("4. Q15 定点量化 SNR、饱和保护与 DMA 乒乓流水线", font_size=22, color=ORANGE)
        sec4.next_to(eq3, DOWN, aligned_edge=LEFT, buff=0.32)
        eq4 = MathTex(
            r"Q15 \in [-1,\; 1 - 2^{-15}], \quad \mathrm{SQNR}_{\mathrm{dB}} \approx 6.02 B + 1.76 + 20\log_{10}(A), \quad T_{\mathrm{proc}} \le N_{\mathrm{buf}} / f_s",
            font_size=23,
            color=GOLD_A,
        ).next_to(sec4, DOWN, aligned_edge=LEFT, buff=0.18)
        self.play(FadeIn(sec4), Write(eq4))
        self.wait(1.5)
