from manim import *

class EESec04TheveninOpAmp(Scene):
    def construct(self):
        title = Text("戴维南等效、最大功率匹配与运放虚短虚断", font_size=34, color=BLUE_B).to_edge(UP)
        sub = Text("Schaum's Electric Circuits Ch.4, 15 + Lathi Ch.4", font_size=22, color=GREY_B).next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(sub))

        eq1 = MathTex(r"V_{th} = V_{oc}, \quad R_{th} = rac{V_{oc}}{I_{sc}}, \quad P_{L,\max} = rac{V_{th}^2}{4 R_{th}} 	ext{ at } R_L = R_{th}", font_size=30, color=YELLOW_B).shift(UP*0.9)
        eq2 = MathTex(r"v_+ pprox v_- 	ext{ (虚短)}, \quad i_+ = i_- pprox 0 	ext{ (虚断)}", font_size=30, color=GREEN_B).next_to(eq1, DOWN, buff=0.45)
        eq3 = MathTex(r"A_v^{	ext{inv}} = -rac{R_f}{R_{	ext{in}}}, \quad H_{	ext{int}}(s) = -rac{1}{s R C}", font_size=30, color=TEAL_B).next_to(eq2, DOWN, buff=0.45)
        self.play(Write(eq1))
        self.wait(0.8)
        self.play(Write(eq2))
        self.wait(0.8)
        self.play(Write(eq3))
        self.wait(1.5)
