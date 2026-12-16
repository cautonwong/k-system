from manim import *


class EESec29RadarSDRCTGNSSGLRT(Scene):
    """Wave 8 Manim 1080p scene covering KP 331-337:
    1. Radar Pulse Compression (LFM Ambiguity Function, MTI/MTD & CA/OS-CFAR) [KP 331],
    2. Modern SDR Architecture (Zero-IF IQ Imbalance Calibration, DUC/DDC & CIC/Halfband) [KP 332],
    3. Speech Recognition & Acoustic DSP (Short-Time Energy/ZCR, HMM/CTC & Neural Vocoder) [KP 333],
    4. Medical Imaging Reconstruction (Radon/FBP CT, MRI k-Space & Ultrasound DAS) [KP 334],
    5. GNSS Baseband Processing (FFT 2D C/A Acquisition, DLL Tracking & Carrier-Phase RTK) [KP 335],
    6. Statistical Detection & Estimation (Neyman-Pearson, ROC, GLRT & Bayesian MMSE) [KP 336],
    7. Modern Sonar & Underwater Acoustic Arrays (Multipath, Wideband Beamforming & UW-OFDM) [KP 337].
    """

    def construct(self):
        title = Text(
            "雷达脉压/CFAR、现代 SDR、语音 HMM/CTC、医学成像、GNSS/RTK、GLRT 与水声阵列",
            font_size=22,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Zhang Ch.3–10 + Lyons Ch.8–13 + Kuo Ch.5–10 + Oppenheim & Verghese Ch.8–12 + Brown & Hwang Ch.2–10 + Candy Ch.5–10",
            font_size=14,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.14)
        self.play(Write(title), FadeIn(sub))

        # Section 1: Radar Pulse Compression & CFAR (KP 331)
        sec1 = Text("1. 雷达脉冲压缩、MTI/MTD 与 CA-CFAR 恒虚警检测 (KP 331)", font_size=19, color=BLUE_B)
        sec1.to_edge(LEFT).shift(UP * 1.95)
        eq1 = MathTex(
            r"G_{\mathrm{pc}}=BT,\quad \Delta R=\frac{c}{2B},\quad |H_{\mathrm{MTI}}(f_d)|=2|\sin(\pi f_d/\mathrm{PRF})|,\quad \alpha=N(P_{\mathrm{fa}}^{-1/N}-1)",
            font_size=18,
            color=BLUE_A,
        ).next_to(sec1, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec1), Write(eq1))
        self.wait(0.6)

        # Section 2: Modern SDR IQ Calibration & CIC-Halfband (KP 332)
        sec2 = Text("2. 现代 SDR：零中频 IQ 失衡抑制与 CIC/半带滤波链 (KP 332)", font_size=19, color=YELLOW_B)
        sec2.next_to(eq1, DOWN, aligned_edge=LEFT, buff=0.24)
        eq2 = MathTex(
            r"y(t)=\alpha x(t)+\beta x^*(t),\quad \mathrm{IRR}\approx\frac{1}{(\varepsilon/2)^2+(\phi/2)^2},\quad |H_{\mathrm{CIC}}(f)|=\left|\frac{\sin(\pi R f)}{\sin(\pi f)}\right|^N",
            font_size=18,
            color=YELLOW_A,
        ).next_to(sec2, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec2), Write(eq2))
        self.wait(0.6)

        # Section 3: Speech Recognition & Acoustic DSP (KP 333)
        sec3 = Text("3. 语音识别与声学前沿：短时能量/ZCR、HMM/CTC 与梅尔谱 (KP 333)", font_size=19, color=GREEN_B)
        sec3.next_to(eq2, DOWN, aligned_edge=LEFT, buff=0.24)
        eq3 = MathTex(
            r"W^*=\arg\max_W P(O|W)P(W),\quad P_{\mathrm{CTC}}(y|x)=\sum_{\pi\in\mathcal{B}^{-1}(y)}\prod_{t=1}^T p(\pi_t|x),\quad m=2595\log_{10}\!\left(1+\frac{f}{700}\right)",
            font_size=18,
            color=GREEN_A,
        ).next_to(sec3, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec3), Write(eq3))
        self.wait(0.6)

        # Section 4: Medical Imaging Reconstruction (KP 334)
        sec4 = Text("4. 医学成像重建：CT Radon/FBP、MRI k-空间与超声 DAS (KP 334)", font_size=19, color=ORANGE)
        sec4.next_to(eq3, DOWN, aligned_edge=LEFT, buff=0.24)
        eq4 = MathTex(
            r"P_\theta(\omega)=F(\omega\cos\theta,\omega\sin\theta),\quad f(x,y)=\int_0^\pi\!\!\int P_\theta(\omega)|\omega|e^{j\omega(x\cos\theta+y\sin\theta)}\frac{d\omega}{2\pi}d\theta,\quad \mathrm{FOV}=\frac{1}{\Delta k}",
            font_size=17,
            color=GOLD_A,
        ).next_to(sec4, DOWN, aligned_edge=LEFT, buff=0.12)
        self.play(FadeIn(sec4), Write(eq4))
        self.wait(0.8)

        # Transition to Part 2 (KP 335-337)
        self.play(FadeOut(VGroup(sec1, eq1, sec2, eq2, sec3, eq3, sec4, eq4)))

        # Section 5: GNSS Baseband Acquisition, DLL & RTK (KP 335)
        sec5 = Text("5. 现代 GNSS 基带：FFT 并行码相位二维捕获、DLL 与 RTK (KP 335)", font_size=20, color=PURPLE_B)
        sec5.to_edge(LEFT).shift(UP * 1.8)
        eq5 = MathTex(
            r"R(\tau,f_d)=\left|\mathcal{F}^{-1}\!\left\{\mathcal{F}(x_{\mathrm{bb}})\cdot\mathcal{F}^*(c_{\mathrm{loc}})\right\}\right|^2,\quad \nabla\Delta\phi=\frac{1}{\lambda}\nabla\Delta r + \nabla\Delta N + \varepsilon_\phi",
            font_size=19,
            color=PURPLE_A,
        ).next_to(sec5, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec5), Write(eq5))
        self.wait(0.6)

        # Section 6: Statistical Detection & Estimation (KP 336)
        sec6 = Text("6. 统计检测与估计进阶：Neyman-Pearson、ROC、GLRT 与 MMSE (KP 336)", font_size=20, color=RED_B)
        sec6.next_to(eq5, DOWN, aligned_edge=LEFT, buff=0.30)
        eq6 = MathTex(
            r"L_G(\mathbf{y})=\frac{p(\mathbf{y};\hat{\theta}_1|H_1)}{p(\mathbf{y};\hat{\theta}_0|H_0)}\gtrless\gamma,\quad P_D=Q\!\left(Q^{-1}(P_{\mathrm{FA}})-d\right),\quad \hat{\theta}_{\mathrm{MMSE}}=\mathbb{E}[\theta|\mathbf{y}]",
            font_size=19,
            color=RED_A,
        ).next_to(sec6, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec6), Write(eq6))
        self.wait(0.6)

        # Section 7: Sonar & Underwater Acoustic Arrays (KP 337)
        sec7 = Text("7. 现代声呐与水声阵列：宽带波束形成与水声 OFDM 尺度补偿 (KP 337)", font_size=20, color=TEAL_A)
        sec7.next_to(eq6, DOWN, aligned_edge=LEFT, buff=0.30)
        eq7 = MathTex(
            r"\mathrm{DT}=\mathrm{SL}-2\mathrm{TL}+\mathrm{TS}-(\mathrm{NL}-\mathrm{DI}),\quad y(t)=s((1+a)t),\quad a=\frac{v}{c},\quad \mathbf{a}(\theta,f_k)=\left[e^{-j2\pi f_k m d\sin\theta/c}\right]",
            font_size=18,
            color=TEAL_C,
        ).next_to(sec7, DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeIn(sec7), Write(eq7))
        self.wait(0.8)

        footer = Text(
            "Wave 8 · KP 331–337 · 跨域现代 DSP 与统计检测全链路闭环",
            font_size=18,
            color=YELLOW_A,
        ).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(footer))
        self.wait(1.0)
