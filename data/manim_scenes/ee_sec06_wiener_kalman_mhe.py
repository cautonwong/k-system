from manim import *

class EESec06WienerKalmanMHE(Scene):
    def construct(self):
        title = Text("从维纳滤波到卡尔曼递推与 MPC/MHE 对偶", font_size=34, color=ORANGE).to_edge(UP)
        sub = Text("Bozic Ch.6-7 + Rawlings, Mayne, Diehl Ch.1-4", font_size=22, color=GREY_B).next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(sub))

        eq1 = MathTex(r"\hat{x}_{k|k-1} = A \hat{x}_{k-1|k-1} + B u_{k-1}, \quad P_{k|k-1} = A P_{k-1|k-1} A^T + Q", font_size=28, color=BLUE_B).shift(UP*1.0)
        eq2 = MathTex(r"K_k = P_{k|k-1} C^T (C P_{k|k-1} C^T + R)^{-1}", font_size=30, color=YELLOW_B).next_to(eq1, DOWN, buff=0.45)
        eq3 = MathTex(r"\min_{u_{0:N-1}} \sum_{k=0}^{N-1} \left(\|x_k\|_Q^2 + \|u_k\|_R^2\right) + \|x_N\|_{P_f}^2", font_size=28, color=GREEN_B).next_to(eq2, DOWN, buff=0.45)
        self.play(Write(eq1))
        self.wait(0.8)
        self.play(Write(eq2))
        self.wait(0.8)
        self.play(Write(eq3))
        self.wait(1.5)
