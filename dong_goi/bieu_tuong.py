"""Thay biểu tượng mặc định của Capacitor. Chạy trong dong_goi, sau `npx cap add android`."""
from pathlib import Path
from PIL import Image, ImageDraw

RES = Path("android/app/src/main/res")
vuong = Image.open("www/icon-512.png").convert("RGBA")
nen = Image.open("www/icon-che.png").convert("RGBA")
MAU = nen.getpixel((2, 2))

for ten, ti_le in {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}.items():
    thu_muc = RES / f"mipmap-{ten}"
    thu_muc.mkdir(exist_ok=True)
    co = int(48 * ti_le)
    vuong.resize((co, co), Image.LANCZOS).save(thu_muc / "ic_launcher.png")
    lon = nen.resize((co * 4, co * 4), Image.LANCZOS)
    tron = Image.new("L", lon.size, 0)
    ImageDraw.Draw(tron).ellipse((0, 0, co * 4 - 1, co * 4 - 1), fill=255)
    lon.putalpha(tron)
    lon.resize((co, co), Image.LANCZOS).save(thu_muc / "ic_launcher_round.png")
    # Khung 108dp, máy chỉ chắc chắn hiện phần giữa 66dp nên hình đặt ở 90dp
    khung, trong = int(108 * ti_le), int(90 * ti_le)
    truoc = Image.new("RGBA", (khung, khung), MAU)
    truoc.paste(nen.resize((trong, trong), Image.LANCZOS), ((khung - trong) // 2,) * 2)
    truoc.save(thu_muc / "ic_launcher_foreground.png")

# Màn hình chờ mặc định mang logo Capacitor
for f in RES.glob("drawable*/splash.png"):
    rong, cao = Image.open(f).size
    canh = min(rong, cao) // 2
    cho = Image.new("RGB", (rong, cao), MAU[:3])
    cho.paste(nen.resize((canh, canh), Image.LANCZOS).convert("RGB"), ((rong - canh) // 2, (cao - canh) // 2))
    cho.save(f)

(RES / "values/ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <color name="ic_launcher_background">#%02X%02X%02X</color>\n</resources>\n' % MAU[:3],
    encoding="utf-8")
print("Đã thay biểu tượng")
