"""Thay biểu tượng và màn hình chờ mặc định của Capacitor. Chạy trong dong_goi, sau `npx cap add ios`."""
from pathlib import Path
from PIL import Image

ANH = Path("ios/App/App/Assets.xcassets")
nen = Image.open("www/icon-che.png").convert("RGB")
MAU = nen.getpixel((2, 2))

# iOS tự bo góc, không nhận ảnh trong suốt. Bỏ bớt lề vốn chừa cho Android.
le = round(nen.width * 0.11)
giua = nen.crop((le, le, nen.width - le, nen.height - le))
(bieu_tuong,) = (ANH / "AppIcon.appiconset").glob("*.png")
giua.resize((1024, 1024), Image.LANCZOS).save(bieu_tuong)

cho = list((ANH / "Splash.imageset").glob("*.png"))
assert cho, "Không thấy ảnh màn hình chờ"
for f in cho:
    rong, cao = Image.open(f).size
    canh = min(rong, cao) // 3  # điện thoại dọc chỉ hiện gần nửa bề ngang ảnh
    tam = Image.new("RGB", (rong, cao), MAU)
    tam.paste(nen.resize((canh, canh), Image.LANCZOS), ((rong - canh) // 2, (cao - canh) // 2))
    tam.save(f)
print("Đã thay biểu tượng iOS")