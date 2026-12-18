from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, glob

def _find(*pats):
    for p in pats:
        hits = sorted(glob.glob(p, recursive=True))
        if hits: return hits[0]
    return None
REG = _find("/usr/share/fonts/**/NotoSansCJK-Regular.ttc", "/usr/share/fonts/**/NotoSansCJK*.ttc", "/usr/share/fonts/**/wqy-zenhei.ttc")
BOLD = _find("/usr/share/fonts/**/NotoSansCJK-Bold.ttc") or REG
SERIF_B = _find("/usr/share/fonts/**/NotoSerifCJK-Bold.ttc") or BOLD
def _idx(p): return 3 if "NotoSansCJK" in p or "NotoSerifCJK" in p else 0
def f(s, bold=False):
    p = BOLD if bold else REG
    return ImageFont.truetype(p, s, index=_idx(p)) if p.endswith(".ttc") else ImageFont.truetype(p, s)
def fs(s):
    return ImageFont.truetype(SERIF_B, s, index=_idx(SERIF_B)) if SERIF_B.endswith(".ttc") else ImageFont.truetype(SERIF_B, s)

W = 1080
RED=(208,42,46); GREEN=(0,150,80); INK=(28,32,40); SUB=(118,126,140)
NAVY=(13,22,44); NAVY2=(32,52,96); GOLD=(206,172,96); BG=(242,244,248)
CARD=(255,255,255); LINE=(233,236,242)

# ===== DATA =====
DATE = "2026 / 12 / 18"; WEEKDAY = "星期五"
SCORE = 86
ROWS = [
 ("美股 / 費半", (37,99,235), [("S&P 500","7,197","▲3.19%","up"),("NASDAQ","24,420","▲4.14%","up"),("費半 SOX","10,180","▲8.65%","up")]),
 ("亞股", (5,150,105), [("日經 225","59,766","▲2.99%","up"),("台股加權","38,267","▲3.80%","up")]),
 ("匯率", (124,58,237), [("USD / TWD","33.13","持平","flat"),("USD / JPY","161.5","▲","up"),("USD / CNY","6.71","持平","flat"),("USD / EUR","0.932","▼","down")]),
 ("原物料 / 利率", (217,119,6), [("WTI原油","$80.98","▲2.77%","up"),("Brent原油","$89.10","▲2.98%","up"),("黃金","$3,695","▲1.04%","up"),("白銀","$43.42","▲2.31%","up"),("美 10Y","4.97%","▲0.07","up")]),
]
BOXES = [
 ("今日重點", ["輝達大漲近 12% 帶動費半飆 8.65%，台指期夜盤", "站回 4 萬點；美債 10 年期殖利率升至近 5%。"], (255,248,236), (178,104,28), GOLD),
 ("今日業務切入點", ["「殖利率仍在 5% 附近，您資產配置裡固定收益的", "角色，要不要一起再檢視一次？」"], (235,243,255), (28,68,148), (60,110,200)),
 ("貼心小語", ["冬至將近，天冷記得添衣保暖，", "也替家人多留一份溫暖的守護。"], (250,240,246), (150,40,90), (190,80,130)),
]
FOOT = ["資料來源：中央社／MoneyDJ／匯通財經／Twelve Data ・ 最近交易日收盤", "本訊息僅供內部參考，不構成投資建議，投資有風險，請審慎評估。"]
# ===== END DATA =====

PAD = 52; col_w = (W - PAD*2 - 24)//2
def card_h(rows): return 88 + len(rows)*60 + 20
grid_h = max(card_h(ROWS[0][2])+24+card_h(ROWS[2][2]), card_h(ROWS[1][2])+24+card_h(ROWS[3][2]))
boxes_h = sum(100 + len(b[1])*52 + 16 + 26 for b in BOXES)
H = 340 + 40 + grid_h + 32 + boxes_h + 170

img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
for yy in range(340):
    t = yy/340
    c = tuple(int(NAVY[i] + (NAVY2[i]-NAVY[i])*t) for i in range(3))
    d.line([(0,yy),(W,yy)], fill=c)
glow = Image.new("RGBA",(W,340),(0,0,0,0)); gd = ImageDraw.Draw(glow)
gd.ellipse([W-420,-260,W+180,340], fill=(206,172,96,46))
gd.ellipse([-220,120,260,560], fill=(60,110,200,40))
img.paste(Image.alpha_composite(img.crop((0,0,W,340)).convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(60))).convert("RGB"),(0,0))
d = ImageDraw.Draw(img)
gx,gy,gr=540,262,94
zones=[(0,30,(0,150,80)),(30,55,(234,179,8)),(55,75,(249,115,22)),(75,100,(208,42,46))]
for a,b,c in zones:
    d.arc([gx-gr,gy-gr,gx+gr,gy+gr], start=180+a*1.8, end=180+b*1.8, fill=c, width=22)
ang=math.radians(180+SCORE*1.8)
d.line([(gx,gy),(gx+math.cos(ang)*(gr-26),gy+math.sin(ang)*(gr-26))], fill=(255,255,255), width=7)
d.ellipse([gx-13,gy-13,gx+13,gy+13], fill=GOLD, outline=(255,255,255), width=3)
d.text((gx,gy+16), str(SCORE), font=f(44,True), fill=(255,255,255), anchor="ma")
d.text((gx-gr,gy+22), "偏空", font=f(24), fill=(196,206,222), anchor="ma")
d.text((gx+gr,gy+22), "偏多", font=f(24), fill=(196,206,222), anchor="ma")
d.rectangle([0,340,W,348], fill=GOLD)
d.text((64,58), "早安報報", font=fs(84), fill=(255,255,255))
d.rectangle([66,172,158,179], fill=GOLD)
d.text((64,200), "每日總經速報", font=f(40), fill=GOLD)
d.text((64,262), "GLOBAL MACRO DAILY", font=f(24), fill=(150,164,192))
d.text((W-64,66), DATE, font=f(44,True), fill=(255,255,255), anchor="ra")
d.text((W-64,130), WEEKDAY + " ・ 夥伴早安", font=f(34), fill=(196,206,222), anchor="ra")

def shadow_card(x, y, w, h, accent):
    sh = Image.new("RGBA",(W,H),(0,0,0,0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x,y+8,x+w,y+h+8], radius=26, fill=tuple(accent)+(64,))
    base = Image.alpha_composite(img.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(16))).convert("RGB")
    img.paste(base,(0,0)); dd = ImageDraw.Draw(img)
    dd.rounded_rectangle([x,y,x+w,y+h], radius=26, fill=CARD)
    return dd

y0 = 388
cols = [[ROWS[0], ROWS[2]], [ROWS[1], ROWS[3]]]
for ci, col in enumerate(cols):
    x = PAD + ci*(col_w+24); y = y0
    for title, accent, rows in col:
        h = card_h(rows); d = shadow_card(x, y, col_w, h, accent)
        d.rounded_rectangle([x+26,y+24,x+118,y+62], radius=19, fill=tuple(int(accent[i]*0.12+255*0.88) for i in range(3)))
        d.ellipse([x+40,y+37,x+52,y+49], fill=accent)
        d.text((x+62,y+30), title.split(" /")[0] if len(title)<6 else title[:2], font=f(26,True), fill=accent)
        d.text((x+132,y+26), title, font=f(37,True), fill=NAVY)
        yy = y+88
        # 自動縮字：徽章與數值字級逐步縮小，直到每列標題/數值/徽章間距都 >= 16px
        pf, vf = 31, 34
        while True:
            maxtw = max(d.textlength(r[2], font=f(pf,True)) for r in rows)
            vx = min(x+col_w-190, x+col_w-24-maxtw-24-16)
            ok = all(x+24+d.textlength(r[0], font=f(30))+16 <= vx-d.textlength(r[1], font=f(vf,True)) for r in rows)
            if ok or vf <= 24: break
            vf -= 1; pf = max(24, pf-1)
        for i,(label,val,arrow,dirn) in enumerate(rows):
            if i: d.line([(x+28,yy-9),(x+col_w-28,yy-9)], fill=LINE, width=2)
            colr = RED if dirn=="up" else GREEN if dirn=="down" else SUB
            d.text((x+24,yy+2), label, font=f(30), fill=SUB)
            tw = d.textlength(arrow, font=f(pf,True))
            px2 = x+col_w-24; px1 = px2-tw-24
            d.text((vx,yy), val, font=f(vf,True), fill=INK, anchor="ra")
            d.rounded_rectangle([px1,yy-3,px2,yy+42], radius=22, fill=tuple(int(colr[i]*0.10+255*0.90) for i in range(3)))
            d.text(((px1+px2)/2,yy+2+(31-pf)//2), arrow, font=f(pf,True), fill=colr, anchor="ma")
            # overlap check
            lw = d.textlength(label, font=f(30)); vw = d.textlength(val, font=f(vf,True))
            if x+24+lw+16 > vx-vw:
                print("OVERLAP:", label, val, arrow)
            yy += 60
        y += h + 24

y = y0 + grid_h + 32
for title, lines, bg, tc, accent in BOXES:
    h = 100 + len(lines)*52 + 16
    d.rounded_rectangle([PAD,y,W-PAD,y+h], radius=24, fill=bg)
    d.rounded_rectangle([PAD,y,PAD+12,y+h], radius=6, fill=accent)
    d.ellipse([PAD+40,y+30,PAD+52,y+42], fill=accent)
    d.text((PAD+66,y+24), title, font=f(37,True), fill=tc)
    yy = y+100
    for ln in lines:
        if PAD+66+d.textlength(ln, font=f(33)) > W-PAD-20: print("BOX OVERFLOW:", ln)
        d.text((PAD+66,yy), ln, font=f(33), fill=INK); yy += 52
    y += h + 26

y += 4; d.line([(PAD,y),(W-PAD,y)], fill=LINE, width=2); y += 26
for ln in FOOT:
    if d.textlength(ln, font=f(25)) > W-2*PAD: print("FOOT OVERFLOW:", ln)
    d.text((W//2,y), ln, font=f(25), fill=SUB, anchor="ma"); y += 40
img.crop((0,0,W,y+16)).save("daily_macro_card_" + DATE.replace(" / ", "-") + ".png")
print("done", REG)
