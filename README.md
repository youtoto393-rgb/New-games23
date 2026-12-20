import pygame, random, math, json, os, sys

pygame.init()
W, H = 480, 800
try:
    info = pygame.display.Info()
    if info.current_w and info.current_h: W, H = info.current_w, info.current_h
    screen = pygame.display.set_mode((W, H))
except Exception:
    screen = pygame.display.set_mode((480, 800)); W, H = 480, 800

clock = pygame.time.Clock()
SAVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nv_save.json")
C = {"bg": (12,22,48), "w": (245,250,255), "cy": (0,240,255), "r": (255,55,95), "o": (255,140,0),
     "p": (175,80,255), "g": (45,245,150), "go": (255,220,40), "blk": (16,18,26), "br": (205,24,52)}
F, SF, BF = pygame.font.SysFont(None, 28), pygame.font.SysFont(None, 19), pygame.font.SysFont(None, 46)

# (name, skill_label, color, dmg, spread, fire_rate, shape, stage_req, skill_mode)
SHIPS = [
    ("Vanguard", "Multi Barrage", C["cy"], 1, 1, 11, "dart", 0, "volley"),
    ("Striker", "Twin Dash", C["g"], 1, 2, 10, "twin", 1, "rapid"),
    ("Nova", "Nova Storm", C["p"], 2, 3, 9, "nova", 2, "burst"),
    ("Aegis", "Shield Burst", (75,165,255), 3, 3, 8, "wing", 3, "shield"),
    ("Fang", "Crimson Volley", (255,90,190), 4, 4, 7, "fang", 4, "volley"),
    ("Phantom", "Shadow Ghost", (215,230,250), 5, 4, 7, "stealth", 5, "laser"),
    ("Solaris", "Solar Beam", C["o"], 5, 5, 6, "solar", 6, "laser"),
    ("Monarch", "King Laser", C["go"], 6, 5, 6, "crown", 7, "royal"),
]
SHAPES = {
    "dart": [(0,-24),(-18,16),(0,8),(18,16)], "twin": [(0,-20),(-24,18),(-9,12),(0,22),(9,12),(24,18)],
    "nova": [(0,-26),(-22,4),(-12,20),(12,20),(22,4)], "wing": [(0,-22),(-28,12),(-14,20),(14,20),(28,12)],
    "fang": [(0,-26),(-12,22),(0,6),(12,22),(24,-2)], "stealth": [(0,-25),(-26,18),(0,2),(26,18)],
    "solar": [(0,-26),(-16,-4),(-24,18),(24,18),(16,-4)], "crown": [(0,-28),(-22,-6),(-26,20),(0,10),(26,20),(22,-6)],
}
BRS = (100, 75, 50)
stars = [[random.randint(0, W), random.randint(0, H), l] for l in (1, 2, 3) for _ in range(14)]

def load_save():
    try:
        d = json.load(open(SAVE, encoding="utf-8"))
        u = sorted(set([0] + [i for i in d.get("u", []) if 0 <= i < 8]))
        s = d.get("s", 0) if d.get("s", 0) in u else 0
        br = d.get("br", 100) if d.get("br", 100) in BRS else 100
        return u, s, bool(d.get("sh", True)), br
    except Exception: return [0], 0, True, 100

unlocked, sel, shake_on, bright = load_save()
prev = sel
def save_now():
    try: json.dump({"u": unlocked, "s": sel, "sh": shake_on, "br": bright}, open(SAVE, "w", encoding="utf-8"))
    except Exception: pass

new_g = lambda: {"px":W//2,"py":H-220,"b":[],"e":[],"el":[],"boss":None,"stg":1,"k":0,"need":15,"sc":0,"hp":3,"sh":False,"laz":0,"sk_t":0.0,"sk_cd":0.0,"st_t":0,"sp_t":0,"msg":"","msg_t":0,"shake":0,"over":False}
g, state, note, note_t, t_now = new_g(), "MENU", "", 0, 0.0

def ship(cx, cy, col, sh, sc=1.0, fire=False):
    if fire:
        fl = (20 + 6 * math.sin(t_now * 26)) * sc
        for dx in (-8*sc, 0, 8*sc):
            pygame.draw.line(screen, C["o"], (int(cx+dx), int(cy+14*sc)), (int(cx+dx), int(cy+14*sc+fl)), max(2, int(4*sc)))
            pygame.draw.line(screen, C["go"], (int(cx+dx), int(cy+14*sc)), (int(cx+dx), int(cy+14*sc+fl*0.65)), max(1, int(2*sc)))
    pts = [(int(cx+x*sc), int(cy+y*sc)) for x, y in SHAPES.get(sh, SHAPES["dart"])]
    pygame.draw.polygon(screen, col, pts); pygame.draw.polygon(screen, C["w"], pts, 2)

def lock(cx, cy, sc=1.0):
    w, h = int(16*sc), int(12*sc)
    pygame.draw.rect(screen, C["r"], (cx-w//2, cy, w, h), border_radius=2)
    pygame.draw.arc(screen, C["r"], (cx-int(5*sc), cy-int(9*sc), int(10*sc), int(12*sc)), 0, math.pi, 2)

def btn(r, txt, bg, bd):
    pygame.draw.rect(screen, bg, r, border_radius=8); pygame.draw.rect(screen, bd, r, 2, border_radius=8)
    lb = F.render(txt, True, C["w"]); screen.blit(lb, (r.x+(r.w-lb.get_width())//2, r.y+(r.h-lb.get_height())//2))

card = lambda i: pygame.Rect(12+(i%2)*((W-36)//2+12), 88+(i//2)*70, (W-36)//2, 62)
dock = lambda: [pygame.Rect(i*(W//8)+2, H-68, W//8-4, 58) for i in range(8)]
skin_top_back = lambda: pygame.Rect(14, 16, 118, 44)
skin_bot_back = lambda: pygame.Rect(W//2-110, H-78, 220, 48)
menu_rects = lambda: [pygame.Rect(W//2-115, H//2-115+i*62, 230, 48) for i in range(4)]

def activate_skill():
    mode = SHIPS[sel][8]
    g["sk_t"], g["sk_cd"], g["msg_t"] = 5.0, 13.0, 75
    if mode == "shield":
        g["sh"] = True; g["msg"] = "SHIELD BURST!"
    elif mode in ("laser", "royal"):
        g["laz"] = max(g["laz"], 140); g["msg"] = "ROYAL LASER!" if mode == "royal" else "LASER ON!"
    elif mode == "burst":
        for ang in (-3.5, -1.8, 0, 1.8, 3.5): g["b"].append([g["px"], g["py"]-35, ang, SHIPS[sel][3]*2, C["p"]])
        g["msg"] = "NOVA BURST!"
    elif mode == "rapid":
        g["msg"] = "RAPID FIRE!"
    else:
        g["msg"] = "SKILL ON!"

def hurt_player():
    if g["sh"]: g["sh"], g["msg"], g["msg_t"] = False, "SHIELD BLOCK!", 60; return
    g["hp"] -= 1; g["shake"] = 10; g["over"] = g["hp"] <= 0

def tap(mx, my):
    global state, g, sel, prev, shake_on, bright, note, note_t
    pb, rb, sb = pygame.Rect(W//2-95,12,90,36), pygame.Rect(W//2+5,12,90,36), pygame.Rect(W-130,H-128,120,42)
    if state == "MENU":
        for i, r in enumerate(menu_rects()):
            if r.collidepoint(mx, my):
                if i == 0: g = new_g(); state = "PLAY"
                elif i == 1: prev = sel; state = "SKINS"
                elif i == 2: state = "SET"
                else: save_now(); pygame.quit(); sys.exit()
    elif state == "SET":
        if pygame.Rect(W//2-130,H//2-90,260,52).collidepoint(mx,my): shake_on = not shake_on; save_now()
        elif pygame.Rect(W//2-130,H//2-15,260,52).collidepoint(mx,my): bright = BRS[(BRS.index(bright)+1)%3]; save_now()
        elif pygame.Rect(W//2-110,H-120,220,48).collidepoint(mx,my): state = "MENU"
    elif state == "SKINS":
        if skin_top_back().collidepoint(mx, my) or skin_bot_back().collidepoint(mx, my): state = "MENU"; return
        for i in range(8):
            if card(i).collidepoint(mx, my):
                prev = i
                if i in unlocked: sel = i; save_now(); note, note_t = f"Mkhlass: {SHIPS[i][0]}", 70
                else: note, note_t = f"Mghlouq! Stage {SHIPS[i][7]}", 90
    elif state == "PAUSE":
        if pygame.Rect(W//2-115,H//2-80,230,50).collidepoint(mx,my): state = "PLAY"
        elif pygame.Rect(W//2-115,H//2-12,230,50).collidepoint(mx,my): g = new_g(); state = "PLAY"
        elif pygame.Rect(W//2-115,H//2+56,230,50).collidepoint(mx,my): state = "MENU"
    else:
        if g["over"]: g = new_g(); return
        if pb.collidepoint(mx,my): state = "PAUSE"; return
        if rb.collidepoint(mx,my): g = new_g(); return
        if sb.collidepoint(mx,my) and g["sk_cd"]<=0 and g["sk_t"]<=0: activate_skill(); return
        for i, r in enumerate(dock()):
            if r.collidepoint(mx, my):
                if i in unlocked: sel = prev = i; save_now()
                else: g["msg"], g["msg_t"] = f"LOCKED: Stg {SHIPS[i][7]}", 70

while True:
    try:
        dt = clock.tick(60) / 1000.0; t_now += dt
        ox = oy = 0
        if shake_on and state == "PLAY" and g["shake"] > 0: g["shake"] -= 1; ox, oy = random.randint(-5,5), random.randint(-5,5)
        screen.fill(C["bg"])
        for s in stars:
            s[1] = 0 if s[1] > H-75 else s[1] + s[2]*1.4
            pygame.draw.circle(screen, (180,200,255), (s[0]+ox, int(s[1])+oy), s[2])
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: save_now(); pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN: tap(*ev.pos)
            elif ev.type == pygame.FINGERDOWN: tap(int(ev.x*W), int(ev.y*H))
        pb, rb, sb = pygame.Rect(W//2-95,12,90,36), pygame.Rect(W//2+5,12,90,36), pygame.Rect(W-130,H-128,120,42)
        if state == "MENU":
            lb = BF.render("NEON VANGUARD", True, C["cy"]); screen.blit(lb, (W//2-lb.get_width()//2, H//2-200))
            for r, (txt, bd) in zip(menu_rects(), (("PLAY",C["cy"]),("SKINS",C["p"]),("SETTINGS",C["go"]),("EXIT",C["r"]))):
                btn(r, txt, (25,45,78) if txt!="EXIT" else (65,25,38), bd)
        elif state == "SET":
            btn(pygame.Rect(W//2-130,H//2-90,260,52), f"SHAKE: {'ON' if shake_on else 'OFF'}", (28,42,74), C["go"])
            btn(pygame.Rect(W//2-130,H//2-15,260,52), f"LIGHT: {bright}%", (28,42,74), C["g"])
            btn(pygame.Rect(W//2-110,H-120,220,48), "BACK", (65,25,38), C["r"])
        elif state == "SKINS":
            btn(skin_top_back(), "BACK", (65, 25, 38), C["r"])
            tl = F.render("SKINS", True, C["p"]); screen.blit(tl, (W//2 - tl.get_width()//2 + 35, 24))
            for i, (nm, sk, col, dmg, spr, fr, sh, req, _) in enumerate(SHIPS):
                r, u = card(i), i in unlocked
                pygame.draw.rect(screen, (32,46,76) if u else (20,24,38), r, border_radius=8)
                pygame.draw.rect(screen, C["go"] if i==prev else (col if u else (100,115,140)), r, 3 if i==prev else 2, border_radius=8)
                ship(r.x+30, r.y+32, col if u else (120,125,145), sh, 0.58)
                if not u: lock(r.x+30, r.y+34, 0.75)
                screen.blit(SF.render(nm, True, C["w"]), (r.x+56, r.y+7)); screen.blit(SF.render(sk, True, C["go"] if u else (175,180,195)), (r.x+56, r.y+25))
                screen.blit(SF.render("ACTIVE" if i==sel else ("OK" if u else f"Stg {req}"), True, col if u else C["r"]), (r.x+56, r.y+42))
            pr_y = 380; pr = pygame.Rect(14, pr_y, W-28, max(120, H-pr_y-94))
            p_nm, p_sk, p_col, p_dmg, p_spr, p_fr, p_sh, p_req, _ = SHIPS[prev]; p_u = prev in unlocked
            pygame.draw.rect(screen, (14,24,50), pr, border_radius=12); pygame.draw.rect(screen, p_col if p_u else C["r"], pr, 2, border_radius=12)
            hy = pr.y + pr.h*0.5 + math.sin(t_now*4)*8
            ship(pr.x+pr.w//2, hy, p_col if p_u else (120,125,145), p_sh, min(2.3, max(1.6, pr.h/92)), True)
            if not p_u: lock(pr.x+pr.w//2, int(hy), 1.5)
            t1 = SF.render(f"{p_nm} | {p_sk}", True, C["go"] if p_u else C["r"]); screen.blit(t1, (pr.x+(pr.w-t1.get_width())//2, pr.y+8))
            t2 = SF.render(f"DMG {p_dmg} | SPREAD {p_spr}" if p_u else f"Mghlouq - Stage {p_req}", True, C["w"] if p_u else C["r"])
            screen.blit(t2, (pr.x+(pr.w-t2.get_width())//2, pr.y+pr.h-24))
            if note_t > 0: note_t -= 1; nl = SF.render(note, True, C["go"]); screen.blit(nl, (W//2-nl.get_width()//2, pr.y-20))
            btn(skin_bot_back(), "BACK", (65, 25, 38), C["r"])
        elif state == "PAUSE":
            for i, (txt, bd) in enumerate((("RESUME",C["g"]),("RESTART",C["go"]),("MENU",C["r"]))):
                btn(pygame.Rect(W//2-115,H//2-80+i*68,230,50), txt, (35,38,58), bd)
        else:
            nm, sk, col, dmg, spr, fr, sh, req, mode = SHIPS[sel]
            pygame.draw.rect(screen, (15,25,52), (0, H-76, W, 76))
            for i, r in enumerate(dock()):
                u = i in unlocked
                pygame.draw.rect(screen, col if i==sel else ((34,48,78) if u else (22,26,40)), r, border_radius=6)
                if u: lb = SF.render(SHIPS[i][0][:6], True, C["bg"] if i==sel else C["w"]); screen.blit(lb, (r.x+(r.w-lb.get_width())//2, r.y+18))
                else: lock(r.x+r.w//2, r.y+28, 0.8)
            if not g["over"]:
                if pygame.mouse.get_pressed()[0]:
                    mx, my = pygame.mouse.get_pos()
                    if my < H-88 and not any(b.collidepoint(mx,my) for b in (pb,rb,sb)): g["px"], g["py"] = max(30,min(W-30,mx)), max(150,min(H-175,my-35))
                g["sk_t"] = max(0.0, g["sk_t"]-dt); g["sk_cd"] = max(0.0, g["sk_cd"]-dt); sk_on = g["sk_t"] > 0
                g["sp_t"] += 1
                step_fr = 3 if (sk_on and mode == "rapid") else (max(4, fr//2) if sk_on else fr)
                if g["sp_t"] >= step_fr:
                    g["sp_t"] = 0; d = dmg*(2 if sk_on else 1)
                    offs = [(-24,-2),(-12,-1),(0,0),(12,1),(24,2)] if sk_on else [(0,0)] if spr==1 else [(-14,0),(14,0)] if spr==2 else [(-16,-1.5),(0,0),(16,1.5)] if spr==3 else [(-22,-2),(-8,0),(8,0),(22,2)] if spr==4 else [(-24,-2),(-12,-1),(0,0),(12,1),(24,2)]
                    for dx, vx in offs: g["b"].append([g["px"]+dx, g["py"]-35, vx, d, col])
                    if sk_on and mode in ("laser", "royal"): g["laz"] = max(g["laz"], 6)
                laz_on = g["laz"] > 0
                if laz_on:
                    g["laz"] -= 1
                    lw = 34 if mode == "royal" else 22
                    pygame.draw.rect(screen, C["go"] if mode=="royal" else col, (g["px"]+ox-lw//2, 0, lw, g["py"]+oy-25))
                    pygame.draw.rect(screen, C["w"], (g["px"]+ox-4, 0, 8, g["py"]+oy-25))
                for b in g["b"][:]:
                    b[1] -= 15; b[0] += b[2]
                    if b[1] < -20: g["b"].remove(b)
                    else: pygame.draw.rect(screen, b[4], (int(b[0]+ox)-4, int(b[1]+oy)-10, 8, 20))
                if not g["boss"]:
                    g["st_t"] += 1
                    if g["st_t"] >= 42:
                        g["st_t"] = 0; r = random.random(); hp_m = max(1, math.ceil(2.5**(g["stg"]-1)))
                        t, hp, rad, pts, spd = ("scout",1,22,10,5.0) if r<0.5 else ("cruiser",5,32,40,3.2) if r<0.82 else ("heavy",15,42,100,2.1)
                        g["e"].append({"x":random.randint(35,W-35),"y":-40,"t":t,"hp":hp*hp_m,"rad":rad,"pts":pts*g["stg"],"spd":spd,"cd":random.randint(45,90)})
                for e in g["e"][:]:
                    e["y"] += e["spd"]; e["cd"] -= 1
                    if e["cd"] <= 0: e["cd"] = 65; g["el"].append([e["x"], e["y"]+20, C["r"]])
                    if laz_on and abs(e["x"]-g["px"]) < e["rad"]+22: e["hp"] -= dmg*2
                    ex, ey = int(e["x"]+ox), int(e["y"]+oy)
                    pts = [(ex,ey+24),(ex-22,ey-16),(ex,ey-5),(ex+22,ey-16)] if e["t"]=="scout" else [(ex,ey+32),(ex-36,ey+6),(ex-24,ey-24),(ex+24,ey-24),(ex+36,ey+6)]
                    pygame.draw.polygon(screen, C["r"] if e["t"]=="scout" else C["o"] if e["t"]=="cruiser" else C["p"], pts); pygame.draw.polygon(screen, C["blk"], pts, 2)
                    for b in g["b"][:]:
                        if abs(b[0]-e["x"]) < e["rad"] and abs(b[1]-e["y"]) < e["rad"]: e["hp"] -= b[3]; g["b"].remove(b); break
                    if e["hp"] <= 0:
                        g["sc"] += e["pts"]; g["k"] += 1; g["e"].remove(e)
                        if random.random() < 0.1:
                            if random.random() < 0.5: g["sh"], g["msg"] = True, "DROP: SHIELD!"
                            else: g["laz"], g["msg"] = 90, "DROP: LASER!"
                            g["msg_t"] = 70
                    elif abs(e["x"]-g["px"]) < e["rad"]+18 and abs(e["y"]-g["py"]) < e["rad"]+18:
                        g["e"].remove(e); hurt_player()
                    elif e["y"] > H-75: g["e"].remove(e)
                if not g["boss"] and g["k"] >= g["need"]:
                    hp_b = 50 * max(1, math.ceil(2.5**(g["stg"]-1)))
                    g["e"].clear(); g["boss"] = {"x":W//2,"y":185,"vx":3.2+g["stg"]*0.4,"hp":hp_b,"max":hp_b,"cd":45}
                if g["boss"]:
                    bs = g["boss"]; bs["x"] += bs["vx"]
                    if bs["x"] < 82 or bs["x"] > W-82: bs["vx"] *= -1
                    if laz_on and abs(bs["x"]-g["px"]) < 78: bs["hp"] -= dmg*2
                    bx, by = int(bs["x"]+ox), int(bs["y"]+oy)
                    for d in (-1, 1):
                        pygame.draw.polygon(screen, C["blk"], [(bx+d*26,by-34),(bx+d*68,by-86),(bx+d*44,by-28)])
                    body = [(bx,by+56),(bx-72,by+10),(bx-52,by-38),(bx,by-22),(bx+52,by-38),(bx+72,by+10)]
                    pygame.draw.polygon(screen, C["br"], body); pygame.draw.polygon(screen, C["blk"], body, 4)
                    pygame.draw.rect(screen, C["g"], (40, 105, int((W-80)*max(0, bs["hp"]/bs["max"])), 12))
                    bs["cd"] -= 1
                    if bs["cd"] <= 0: bs["cd"] = 48; [g["el"].append([bs["x"]+d, bs["y"]+45, C["br"]]) for d in (-30,0,30)]
                    for b in g["b"][:]:
                        if abs(b[0]-bs["x"]) < 62 and abs(b[1]-bs["y"]) < 62: bs["hp"] -= b[3]; g["b"].remove(b)
                    if bs["hp"] <= 0:
                        g["sc"] += 300*g["stg"]; g["boss"] = None; g["el"].clear(); g["shake"] = 14; nxt = g["stg"]
                        if nxt < 8 and nxt not in unlocked: unlocked.append(nxt); sel = prev = nxt; save_now(); g["msg"] = f"UNLOCKED: {SHIPS[nxt][0]}!"
                        else: g["hp"] = min(6, g["hp"]+1); g["msg"] = "+1 LIFE!"
                        g["stg"] += 1; g["k"] = 0; g["need"] += 5; g["msg_t"] = 140
                for el in g["el"][:]:
                    el[1] += 8.5
                    if el[1] > H-85: g["el"].remove(el)
                    else:
                        pygame.draw.rect(screen, el[2], (int(el[0]+ox)-4, int(el[1]+oy), 8, 30))
                        if abs(el[0]-g["px"]) < 24 and abs(el[1]-g["py"]) < 28: g["el"].remove(el); hurt_player()
                ship(g["px"]+ox, g["py"]+oy, C["go"] if sk_on else col, sh, 1.35, True)
                if g["sh"]: pygame.draw.circle(screen, C["cy"], (g["px"]+ox, g["py"]+oy), 44, 3)
                btn(pb,"PAUSE",(25,42,70),C["cy"]); btn(rb,"RESET",(68,28,38),C["r"])
                btn(sb, f"ON {g['sk_t']:.1f}s" if g["sk_t"]>0 else f"CD {g['sk_cd']:.1f}s" if g["sk_cd"]>0 else "SKILL", (20,72,54), C["g"])
                screen.blit(SF.render(f"Sc:{g['sc']} HP:{g['hp']} Stg:{g['stg']}", True, C["w"]), (10, 56))
                if g["msg_t"] > 0: g["msg_t"] -= 1; m = F.render(g["msg"], True, C["go"]); screen.blit(m, (W//2-m.get_width()//2, H//2-110))
            else:
                t = BF.render("GAME OVER", True, C["r"]); screen.blit(t, (W//2-t.get_width()//2, H//2-50))
        if bright < 100:
            step = 100 - bright
            for y in range(0, H, 4):
                if (y // 4) % 100 < step: pygame.draw.line(screen, C["blk"], (0, y), (W, y), 2)
        pygame.display.flip()
    except Exception as err:
        print("ERR:", err); clock.tick(10)
