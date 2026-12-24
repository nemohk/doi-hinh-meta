"""Chép số liệu và ảnh đã tính xong vào www/ của app."""
import shutil
from pathlib import Path

WWW = Path(__file__).resolve().parent.parent / "www"


def dua_len_app(ra):
    anh = WWW / "anh"
    anh.mkdir(parents=True, exist_ok=True)
    moi = {f.name for f in (ra / "anh").glob("*.webp")}
    for t in moi:
        shutil.copyfile(ra / "anh" / t, anh / t)
    (WWW / "du_lieu").mkdir(exist_ok=True)
    shutil.copyfile(ra / "meta.json", WWW / "du_lieu" / "meta.tmp")
    (WWW / "du_lieu" / "meta.tmp").replace(WWW / "du_lieu" / "meta.json")
    for f in anh.glob("*.webp"):  # bỏ ảnh của nguồn cũ
        if f.name not in moi:
            f.unlink()
