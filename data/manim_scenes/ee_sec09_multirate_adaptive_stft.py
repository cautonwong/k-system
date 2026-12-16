from manim import *


class EESec09MultirateAdaptiveSTFT(Scene):
    def construct(self):
        title = Text(
            "多速率多相、LMS 自适应、STFT 与现代通信/非线性估计",
            font_size=30,
            color=TEAL_B,
        ).to_edge(UP)
        sub = Text(
            "Orfanidis Ch.14,18 + Kuo Ch.2-3,7 + Brown & Hwang Ch.7 + Gallager Ch.6,8",
            font_size=20,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(sub))

        eq1 = MathTex(
            r"Y_D(e^{j\omega}) = \frac{1}{M}\sum_{k=0}^{M-1} X\!\left(e^{j(\omega - 2\pi k)/M}\right), \quad H(z) = \sum_{p=0}^{M-1} z^{-p} E_p(z^M)",
            font_size=25,
            color=BLUE_B,
        ).shift(UP * 1.4)
        eq2 = MathTex(
            r"\mathbf{w}[n+1] = \mathbf{w}[n] + \mu\, e[n]\,\mathbf{x}[n], \quad 0 < \mu < \frac{2}{\lambda_{\max}(\mathbf{R}_{xx})}",
            font_size=26,
            color=YELLOW_B,
        ).next_to(eq1, DOWN, buff=0.4)
        eq3 = MathTex(
            r"\Delta t \cdot \Delta \omega \ge \frac{1}{2}, \quad \text{SNR}_{\max} = \frac{2E_s}{N_0} \;\; \text{at}\;\; h_{\text{opt}}(t)=s^*(T-t)",
            font_size=25,
            color=GREEN_B,
        ).next_to(eq2, DOWN, buff=0.4)
        eq4 = MathTex(
            r"\mathbf{P}_{k|k-1}^{\text{EKF}} = \mathbf{F}_k \mathbf{P}_{k-1}\mathbf{F}_k^T + \mathbf{Q}_k, \quad Q15 \in [-1,\; 1 - 2^{-15}]",
            font_size=25,
            color=ORANGE,
        ).next_to(eq3, DOWN, buff=0.4)

        for eq in (eq1, eq2, eq3, eq4):
            self.play(Write(eq))
            self.wait(0.7)

        self.wait(1.5)
