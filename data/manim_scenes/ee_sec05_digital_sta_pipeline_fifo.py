from manim import *

class EESec05DigitalSTAPipelineFIFO(Scene):
    def construct(self):
        title = Text("数字静态时序 STA、流水线与异步 FIFO 格雷码", font_size=34, color=GREEN_B).to_edge(UP)
        sub = Text("Brown & Vranesic Ch.5-7 + Floyd Ch.7-9", font_size=22, color=GREY_B).next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(sub))

        eq1 = MathTex(r"	ext{Setup: } T_{	ext{clk}} + T_{	ext{skew}} \ge T_{cq} + T_{	ext{comb},\max} + T_{	ext{su}}", font_size=30, color=BLUE_B).shift(UP*1.0)
        eq2 = MathTex(r"	ext{Hold: } T_{cq} + T_{	ext{comb},\min} \ge T_{	ext{hold}} + T_{	ext{skew}}", font_size=30, color=YELLOW_B).next_to(eq1, DOWN, buff=0.45)
        eq3 = MathTex(r"	ext{Gray}(n) = n \oplus (n \gg 1) \implies \Delta_{	ext{Hamming}} = 1 	ext{ bit}", font_size=30, color=PURPLE_B).next_to(eq2, DOWN, buff=0.45)
        self.play(Write(eq1))
        self.wait(0.8)
        self.play(Write(eq2))
        self.wait(0.8)
        self.play(Write(eq3))
        self.wait(1.5)
