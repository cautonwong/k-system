from manim import *


class EESec17OFDMFMCWBeamforming(Scene):
    """Wave 5 Manim scene covering KP 313-317:
    OFDM IFFT/CP Circular Convolution & 1-Tap Equalizer,
    ULA Beamforming Steering Vector, Grating Lobes & MUSIC Subspace,
    FMCW Chirp Beat-Frequency 2D-FFT & CA-CFAR Detection,
    and Compressed Sensing L1 Sparse Recovery & Edge DSP Feature Pipeline.
    """

    def construct(self):
        title = Text(
            "OFDM 循环前缀、ULA 波束成形、FMCW 2D-FFT 与压缩感知 L1 重构",
            font_size=26,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Gallager Ch.6–8 + Zhang Ch.5–9 + Lyons Ch.10–13 + Fessler Ch.8 + Kuo Ch.3–8",
            font_size=17,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.16)
        self.play(Write(title), FadeIn(sub))

        # Section 1: OFDM IFFT/CP Circular Convolution & Single-Tap Frequency-Domain Equalizer
        sec1 = Text("1. OFDM IFFT/FFT 子载波正交性与循环前缀 (CP) 单抽头均衡", font_size=21, color=BLUE_B)
        sec1.to_edge(LEFT).shift(UP * 1.65)
        eq1 = MathTex(
            r"x[n] = \frac{1}{\sqrt{N}}\sum_{k=0}^{N-1} X[k]\,e^{j\frac{2\pi}{N}kn}, \quad N_{\mathrm{cp}} \ge L-1 \;\Rightarrow\; Y[k] = H[k]X[k] + W[k], \quad \hat{X}[k] = \frac{Y[k]}{H[k]}",
            font_size=21,
            color=BLUE_A,
        ).next_to(sec1, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec1), Write(eq1))
        self.wait(0.6)

        # Section 2: ULA Beamforming Steering Vector, Grating Lobes & MUSIC
        sec2 = Text("2. ULA 均匀线阵波束成形导向矢量、栅瓣判据与 MUSIC 超分辨", font_size=21, color=YELLOW_B)
        sec2.next_to(eq1, DOWN, aligned_edge=LEFT, buff=0.30)
        eq2 = MathTex(
            r"\mathbf{a}(\theta) = \left[1, e^{-j\frac{2\pi d}{\lambda}\sin\theta}, \dots, e^{-j(M-1)\frac{2\pi d}{\lambda}\sin\theta}\right]^T, \quad d \le \frac{\lambda}{2}, \quad P_{\mathrm{MUSIC}}(\theta) = \frac{1}{\mathbf{a}^H(\theta)\mathbf{U}_N\mathbf{U}_N^H\mathbf{a}(\theta)}",
            font_size=19,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec2), Write(eq2))
        self.wait(0.6)

        # Section 3: FMCW Chirp Beat-Frequency 2D-FFT & CA-CFAR Threshold
        sec3 = Text("3. FMCW 雷达拍频 2D-FFT 测距测速与 CA-CFAR 恒虚警检测", font_size=21, color=GREEN_B)
        sec3.next_to(eq2, DOWN, aligned_edge=LEFT, buff=0.30)
        eq3 = MathTex(
            r"f_b = \frac{2 S R}{c}, \quad \Delta R = \frac{c}{2B}, \quad \Delta\phi_D = \frac{4\pi v T_c}{\lambda}, \quad T_{\mathrm{CFAR}} = \alpha \cdot \frac{1}{N_{\mathrm{ref}}}\sum_{i\in\mathcal{T}} P_i",
            font_size=21,
            color=GREEN_A,
        ).next_to(sec3, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec3), Write(eq3))
        self.wait(0.6)

        # Section 4: Compressed Sensing L1 Sparse Recovery & Edge DSP Inference
        sec4 = Text("4. 压缩感知 (CS) L1 稀疏重构与边缘音频/AFCI 实时特征流水线", font_size=21, color=ORANGE)
        sec4.next_to(eq3, DOWN, aligned_edge=LEFT, buff=0.30)
        eq4 = MathTex(
            r"\min_{\mathbf{s}} \|\mathbf{s}\|_1 \;\;\text{s.t.}\;\; \mathbf{y} = \mathbf{\Phi}\mathbf{\Psi}\mathbf{s}, \quad M \ge C\,K\log(N/K), \quad \mathbf{f}_{\mathrm{edge}} = [\text{STFT/MFCC}, E_{\mathrm{HF}}, \text{ZCR}] \xrightarrow{\text{INT8}} \hat{y}",
            font_size=20,
            color=GOLD_A,
        ).next_to(sec4, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec4), Write(eq4))
        self.wait(1.5)
