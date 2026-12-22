"""Gera os banners do checkout (um por kit, desktop e mobile) e as miniaturas.
Uso: python -I banner.py   (precisa do Chrome e do ffmpeg)"""
import pathlib, subprocess, base64

HERE = pathlib.Path(__file__).parent
SRC, OUT = HERE / "src", HERE / "dist"
OUT.mkdir(exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

KITS = {
    "1-frasco":  ("1 frasco",  "30 dias de uso",  "R$ 29,90"),
    "3-frascos": ("3 frascos", "90 dias de uso contínuo", "R$ 59,90"),
    "6-frascos": ("6 frascos", "180 dias de uso", "R$ 99,90"),
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Domine:wght@500;700&family=Lora:ital,wght@0,400;0,600;1,400&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(w)spx;height:%(h)spx;overflow:hidden}
body{font-family:Lora,Georgia,serif;color:#2e1c12;background:#ecd9b4;
  background-image:radial-gradient(rgba(116,70,30,.10) 1px,transparent 1px),radial-gradient(rgba(116,70,30,.07) 1px,transparent 1px);
  background-size:7px 7px,11px 11px;background-position:0 0,3px 5px;position:relative}
.zz{position:absolute;left:0;right:0;height:16px;background:
  linear-gradient(135deg,#9b2a1d 33%%,transparent 33%%) 0 0/20px 16px repeat-x,
  linear-gradient(225deg,#9b2a1d 33%%,transparent 33%%) 0 0/20px 16px repeat-x,
  linear-gradient(135deg,transparent 66%%,#2e1c12 66%%) 0 0/20px 16px repeat-x,
  linear-gradient(225deg,transparent 66%%,#2e1c12 66%%) 0 0/20px 16px repeat-x,#e2c999}
.zz.top{top:0;border-bottom:3px solid #2e1c12}
.zz.bot{bottom:0;border-top:3px solid #2e1c12;transform:scaleY(-1)}
.wrap{position:absolute;inset:19px 0 19px 0;display:flex}
.photo{flex:0 0 auto;background:url('%(img)s') center 62%%/cover;border-right:3px solid #2e1c12}
.txt{flex:1;display:flex;flex-direction:column;justify-content:center}
.eyebrow{font-family:Domine,serif;font-weight:700;text-transform:uppercase;letter-spacing:.16em;color:#9b2a1d}
.brand{font-family:Domine,serif;font-weight:700;line-height:1}
.brand em{font-style:normal;color:#9b2a1d}
.rule{height:3px;background:#9b2a1d;border-radius:2px}
.tag{font-style:italic;color:#5a3f2c}
.kit{display:flex;align-items:baseline;gap:10px;font-family:Domine,serif;font-weight:700}
.kit .dot{color:#9b2a1d}
.chips{display:flex;flex-wrap:wrap}
.chip{background:#2e1c12;color:#f6ead2;font-family:Domine,serif;font-weight:700;border-radius:3px;white-space:nowrap}
.chip.red{background:#9b2a1d}
.leaf{display:inline-block;vertical-align:-3px}
"""

DESK = """
.photo{width:330px}
.txt{padding:0 34px;gap:10px}
.eyebrow{font-size:13px}
.brand{font-size:46px}
.rule{width:90px}
.tag{font-size:17px}
.kit{font-size:22px}
.chips{gap:8px;margin-top:4px}
.chip{font-size:13px;padding:7px 11px}
"""
MOB = """
.photo{width:142px}
.txt{padding:0 14px;gap:7px}
.eyebrow{font-size:8.5px;letter-spacing:.1em;white-space:nowrap}
.brand{font-size:25px;white-space:nowrap}
.rule{width:48px;height:2px}
.tag{display:none}
.kit{font-size:15px;flex-direction:column;align-items:flex-start;gap:1px}
.kit .dot{display:none}
.kit .days{font-size:12.5px}
.chips{gap:5px;margin-top:2px}
.chip{font-size:10px;padding:5px 7px}
.chip.third{display:none}
"""

LEAF = ('<svg class="leaf" width="%d" height="%d" viewBox="0 0 24 24"><path fill="none" stroke="#4d5a2a" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round" d="M12 2c4.5 3 7 6.8 7 11a7 7 0 0 1-14 0c0-4.2 2.5-8 7-11Z"/>'
        '<path fill="none" stroke="#4d5a2a" stroke-width="1.8" stroke-linecap="round" d="M12 22V6M12 11l-3-2.5M12 11l3-2.5M12 15.5l-4-3M12 15.5l4-3"/></svg>')

def html(kit, w, h, extra, leaf):
    name, days, price = KITS[kit]
    img = "data:image/jpeg;base64," + base64.b64encode((OUT / f"kit-{kit}.jpg").read_bytes()).decode()
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS % dict(w=w, h=h, img=img)}{extra}</style></head><body>
<div class="zz top"></div>
<div class="wrap"><div class="photo"></div><div class="txt">
  <div class="eyebrow">{LEAF % (leaf, leaf)} Extrato da Amazônia em gotas</div>
  <div class="brand">Segredo do <em>Pajé</em></div>
  <div class="rule"></div>
  <div class="tag">Catuaba, muirapuama, guaraná e suma em um só frasco.</div>
  <div class="kit">Kit {name} <span class="dot">·</span> <span class="days" style="font-weight:500;font-family:Lora,serif;font-style:italic">{days}</span></div>
  <div class="chips"><span class="chip red">Frete grátis</span><span class="chip">Até 12x no cartão</span><span class="chip third">Pix na hora</span></div>
</div></div>
<div class="zz bot"></div>
</body></html>"""

def render(page, w, h, png):
    p = HERE / "_tmp.html"
    p.write_text(page, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={w},{h}", "--virtual-time-budget=5000", f"--screenshot={png}", p.as_uri()],
                   check=True, capture_output=True)
    p.unlink()

for kit in KITS:
    # miniatura/recorte da foto do kit (jpg leve)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(SRC / f"paje-kit-{kit}.png"),
                    "-vf", "scale=700:-1", "-q:v", "4", str(OUT / f"kit-{kit}.jpg")], check=True)
    for tag, (w, h, extra, leaf) in {"desktop": (880, 250, DESK, 16), "mobile": (390, 190, MOB, 10)}.items():
        png = OUT / f"_banner-{kit}-{tag}.png"
        render(html(kit, w, h, extra, leaf), w, h, png)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "3",
                        str(OUT / f"banner-{kit}-{tag}.jpg")], check=True)
        png.unlink()
print("ok", sorted(x.name for x in OUT.iterdir()))
