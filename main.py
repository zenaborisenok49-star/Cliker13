import os, json, math, array, pygame

pygame.init()
try:
    pygame.mixer.init(44100, -16, 1, 256)
    SND_OK = True
except Exception:
    SND_OK = False

info = pygame.display.Info()
NW, NH = info.current_w or 1920, info.current_h or 1080
MODES = [(NW, NH, "Полный экран", True), (1920, 1080, "1920x1080", False), (1600, 900, "1600x900", False), (1280, 720, "1280x720", False), (1024, 768, "1024x768 (4:3)", False), (800, 600, "800x600 (4:3)", False)]
BG, CARD, BDR, TXT = (204, 132, 0), (245, 238, 220), (90, 55, 0), (40, 25, 0)
BTN_ON, BTN_OFF, BTN_EXIT = (235, 175, 45), (180, 160, 130), (220, 95, 75)
SAVE_FILE = "save.json"

def make_snd():
    if not SND_OK: return None
    n = int(44100 * 0.035)
    return pygame.mixer.Sound(buffer=array.array("h", (int(12000 * (1 - i / n) * math.sin(6.28318 * 880 * i / 44100)) for i in range(n))))

def make_coin(size, k=1.0):
    s = max(32, int(size * k))
    surf = pygame.Surface((s, s), pygame.SRCALPHA)
    c = s // 2
    for deg in (0, 90, 180, 270):
        r, p = math.radians(deg), math.radians(deg + 90)
        pts = [(c + math.cos(r)*s*0.46, c + math.sin(r)*s*0.46), (c + math.cos(p)*s*0.055, c + math.sin(p)*s*0.055), (c - math.cos(p)*s*0.055, c - math.sin(p)*s*0.055)]
        pygame.draw.polygon(surf, (230, 160, 20), pts); pygame.draw.polygon(surf, BDR, pts, max(2, s // 110))
    for rad, col in [(0.34, (218, 145, 10)), (0.25, (255, 200, 30)), (0.19, (255, 225, 70))]:
        pygame.draw.circle(surf, col, (c, c), int(s * rad)); pygame.draw.circle(surf, BDR, (c, c), int(s * rad), max(2, s // 100))
    f = pygame.font.SysFont("Arial", max(16, int(s * 0.24)), bold=True)
    surf.blit(f.render("F", True, (150, 95, 0)), f.render("F", True, (150, 95, 0)).get_rect(center=(c + 2, c + 2)))
    surf.blit(f.render("F", True, (255, 255, 255)), f.render("F", True, (255, 255, 255)).get_rect(center=(c, c)))
    return surf

fmt = lambda n: f"{int(n):,}".replace(",", " ")

class Game:
    def __init__(self):
        self.ri, self.score, self.clicks, self.pwr, self.cps = 0, 0, 0, 1, 0
        self.p_cost, self.a_cost, self.snd_on, self.press_t, self.dirty = 15, 50, True, 0, True
        self.snd = make_snd()
        if os.path.exists(SAVE_FILE):
            try:
                d = json.load(open(SAVE_FILE, "r", encoding="utf-8"))
                self.score, self.clicks, self.pwr, self.cps = int(d.get("score", 0)), int(d.get("clicks", 0)), int(d.get("pwr", 1)), int(d.get("cps", 0))
                self.p_cost, self.a_cost, self.snd_on = int(d.get("p_cost", 15)), int(d.get("a_cost", 50)), bool(d.get("snd_on", True))
            except Exception: pass
        self.setup()

    def save(self):
        try: json.dump({"score": self.score, "clicks": self.clicks, "pwr": self.pwr, "cps": self.cps, "p_cost": self.p_cost, "a_cost": self.a_cost, "snd_on": self.snd_on}, open(SAVE_FILE, "w", encoding="utf-8"))
        except Exception: pass

    def setup(self):
        self.w, self.h, _, is_fs = MODES[self.ri]
        self.scr = pygame.display.set_mode((self.w, self.h), (pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.FULLSCREEN) if is_fs else (pygame.DOUBLEBUF | pygame.HWSURFACE), vsync=0)
        pygame.display.set_caption("F-Token Clicker PC")
        sc = min(self.w / 640.0, self.h / 480.0); self.sc = sc
        self.f_fps, self.f_ui = pygame.font.SysFont("Consolas", max(13, int(15*sc)), bold=True), pygame.font.SysFont("Arial", max(11, int(11.5*sc)), bold=True)
        self.f_big, self.f_st = pygame.font.SysFont("Arial", max(22, int(30*sc)), bold=True), pygame.font.SysFont("Arial", max(13, int(14.5*sc)), bold=True)
        ty, bh_top = int(12*sc), int(26*sc)
        self.r_fps, self.r_snd = pygame.Rect(int(14*sc), ty, int(86*sc), bh_top), pygame.Rect(int(106*sc), ty, int(76*sc), bh_top)
        self.r_exit, self.r_res = pygame.Rect(self.w - int(74*sc), ty, int(60*sc), bh_top), pygame.Rect(self.w - int(226*sc), ty, int(146*sc), bh_top)
        bs = int(205*sc); self.r_coin = pygame.Rect((self.w - bs)//2, int(128*sc), bs, bs); self.c_norm, self.c_sm = make_coin(bs, 1.0), make_coin(bs, 0.93)
        pw, ph = int(330*sc), int(104*sc); px, py = (self.w - pw)//2, self.h - ph - int(16*sc); self.r_pan = pygame.Rect(px, py, pw, ph)
        bw, bh = (pw - int(30*sc))//2, int(35*sc); by = py + ph - bh - int(10*sc)
        self.b_pwr, self.b_aut = pygame.Rect(px + int(10*sc), by, bw, bh), pygame.Rect(px + pw - bw - int(10*sc), by, bw, bh)
        self.bg = pygame.Surface((self.w, self.h)).convert(); self.bg.fill(BG)
        self.box(self.bg, self.r_res, CARD); self.bg.blit(self.f_ui.render(MODES[self.ri][2], True, TXT), self.f_ui.render(MODES[self.ri][2], True, TXT).get_rect(center=self.r_res.center))
        self.box(self.bg, self.r_exit, BTN_EXIT); self.bg.blit(self.f_ui.render("ВЫХОД", True, (255, 255, 255)), self.f_ui.render("ВЫХОД", True, (255, 255, 255)).get_rect(center=self.r_exit.center))
        self.box(self.bg, self.r_coin, (224, 150, 0), 8); self.box(self.bg, self.r_pan, CARD, 8)
        cw = self.r_pan.width // 3
        for i, k in enumerate(("Кликов", "За клик", "Автоклик")):
            lbl = self.f_ui.render(k, True, (110, 75, 20)); self.bg.blit(lbl, lbl.get_rect(center=(self.r_pan.left + cw*i + cw//2, self.r_pan.top + int(16*sc))))
        self.dirty = True

    def lvl(self): l = 1 + self.clicks // 25; return l, 2 ** min(l - 1, 20), self.clicks % 25
    def box(self, surf, r, col, rad=5): pygame.draw.rect(surf, col, r, border_radius=rad); pygame.draw.rect(surf, BDR, r, max(1, int(1.5*self.sc)), border_radius=rad)
    def draw_fps(self, fps): self.box(self.scr, self.r_fps, CARD); ft = self.f_fps.render(f"{fps} FPS", True, TXT); self.scr.blit(ft, ft.get_rect(center=self.r_fps.center))

    def draw(self, fps):
        sc = self.sc; self.scr.blit(self.bg, (0, 0)); self.draw_fps(fps)
        self.box(self.scr, self.r_snd, CARD if self.snd_on else BTN_OFF)
        st = self.f_ui.render("ЗВУК: ВКЛ" if self.snd_on else "ЗВУК: ВЫКЛ", True, TXT); self.scr.blit(st, st.get_rect(center=self.r_snd.center))
        sc_t = self.f_big.render(fmt(self.score), True, TXT); self.scr.blit(sc_t, sc_t.get_rect(center=(self.w//2, int(62*sc))))
        l, m, pr = self.lvl(); bw, bh, bx, by = int(300*sc), int(9*sc), (self.w - int(300*sc))//2, int(98*sc)
        self.scr.blit(self.f_ui.render(f"Уровень {l} (x{fmt(m)})", True, TXT), (bx, by - int(17*sc)))
        pt = self.f_ui.render(f"{pr} / 25 кликов", True, TXT); self.scr.blit(pt, (bx + bw - pt.get_width(), by - int(17*sc)))
        pygame.draw.rect(self.scr, (140, 85, 0), (bx, by, bw, bh), border_radius=4)
        if pr > 0: pygame.draw.rect(self.scr, (255, 225, 90), (bx, by, int(bw * pr / 25), bh), border_radius=4)
        pygame.draw.rect(self.scr, BDR, (bx, by, bw, bh), 1, border_radius=4)
        ci = self.c_sm if pygame.time.get_ticks() < self.press_t else self.c_norm; self.scr.blit(ci, ci.get_rect(center=self.r_coin.center))
        cw = self.r_pan.width // 3
        for i, v in enumerate((fmt(self.clicks), f"+{fmt(self.pwr*m)}", f"{fmt(self.cps)} /с")):
            vt = self.f_st.render(v, True, TXT); self.scr.blit(vt, vt.get_rect(center=(self.r_pan.left + cw*i + cw//2, self.r_pan.top + int(35*sc))))
        for r, ok, t1, t2 in [(self.b_pwr, self.score >= self.p_cost, "Сила +1", f"Цена: {fmt(self.p_cost)}"), (self.b_aut, self.score >= self.a_cost, "Авто +1/с", f"Цена: {fmt(self.a_cost)}")]:
            self.box(self.scr, r, BTN_ON if ok else BTN_OFF)
            self.scr.blit(self.f_ui.render(t1, True, TXT), self.f_ui.render(t1, True, TXT).get_rect(center=(r.centerx, r.top + int(11*sc))))
            self.scr.blit(self.f_ui.render(t2, True, TXT), self.f_ui.render(t2, True, TXT).get_rect(center=(r.centerx, r.top + int(24*sc))))
        pygame.display.flip()

    def run(self):
        clk, la, lf, wp, run = pygame.time.Clock(), pygame.time.get_ticks(), 0, False, True
        while run:
            now = pygame.time.get_ticks()
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE): run = False
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_F11: self.ri = 0 if self.ri != 0 else 3; self.setup()
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    p = e.pos
                    if self.r_coin.collidepoint(p):
                        self.score += self.pwr * self.lvl()[1]; self.clicks += 1; self.press_t = now + 60; self.dirty = True
                        if self.snd_on and self.snd: self.snd.play()
                    elif self.r_snd.collidepoint(p): self.snd_on = not self.snd_on; self.dirty = True
                    elif self.r_res.collidepoint(p): self.ri = (self.ri + 1) % len(MODES); self.setup()
                    elif self.r_exit.collidepoint(p): run = False
                    elif self.b_pwr.collidepoint(p) and self.score >= self.p_cost: self.score -= self.p_cost; self.pwr += 1; self.p_cost = int(self.p_cost*1.45); self.dirty = True; self.save()
                    elif self.b_aut.collidepoint(p) and self.score >= self.a_cost: self.score -= self.a_cost; self.cps += 1; self.a_cost = int(self.a_cost*1.55); self.dirty = True; self.save()
            if self.cps > 0 and now - la >= 1000: self.score += self.cps * self.lvl()[1]; la = now; self.dirty = True
            ip = now < self.press_t
            if ip != wp: wp = ip; self.dirty = True
            rf = clk.get_fps(); fps = int(rf) if math.isfinite(rf) else 999
            if self.dirty: self.draw(fps); self.dirty = False; lf = now
            elif now - lf >= 100: self.draw_fps(fps); pygame.display.update(self.r_fps); lf = now
            clk.tick(0)
        self.save(); pygame.quit()

Game().run()
