"""Số liệu cho app cửa hàng từ MetaTFT, TFT Academy, TFT Flex (người làm app báo đã được cả ba đồng ý, 24/12/2026).

    python web.py                 lấy số liệu rồi đưa vào app
    python web.py --khong-dua-len chỉ ghi vào ra_web/

Đội hình, số liệu 3 ngày (Bạch Kim trở lên), đồ, mã từng tướng: MetaTFT. Cách xếp ô, độ khó, hạng: TFT Academy.
Hạng để đối chiếu: TFT Flex. Tên tiếng Việt, ảnh, điều kiện mở khóa: Data Dragon của Riot.
Lỗi giữa chừng thì app giữ dữ liệu cũ.
"""
import io
import json
import os
import re
import sys
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw

import luu_y
from dua_len import dua_len_app
from dung_doi import MOC, cham, dung_cap, la_do_don, loi_nhan, sao, tim_noi, toc_he, xep_o

RA = Path(__file__).resolve().parent / "ra_web"
ANH = RA / "anh"
GIO_VN = timezone(timedelta(hours=7))  # máy chủ chạy theo giờ UTC
API = "https://api-hc.metatft.com/tft-comps-api"
API_MON = "https://api-hc.metatft.com/tft-stat-api"
LOC = ("?queue=1100&patch=current&days={}&rank=CHALLENGER,DIAMOND,EMERALD,GRANDMASTER,MASTER,PLATINUM"
       "&permit_filter_adjustment=true")
BANG = "https://data.metatft.com/lookups/{}_latest_en_us.json"
ACADEMY = "https://tftacademy.com/tierlist/comps"
FLEX = "https://tftflex.com/vi/meta"
DDRAGON = "https://ddragon.leagueoflegends.com"

def tai(url):
    yc = urllib.request.Request(url, headers={"User-Agent": "tft-stats/1.0"})
    with urllib.request.urlopen(yc, timeout=30) as r:
        return r.read()


def tai_json(url):
    return json.loads(tai(url))


def gon(ma):
    """DA_Wukong19, DA_19_Ahri -> wukong, ahri."""
    return re.sub(r"_|\d", "", re.sub(r"^(DA|TFT\d*)_(Item_)?", "", ma)).lower()


def ma_tuong(ma):
    g = gon(ma).removesuffix("heroaugment")
    return {"twistedfate": "twisted-fate"}.get(g, g)


# ---------- Data Dragon của Riot + bảng tra của metatft: tướng, đồ, tộc hệ ----------
def doc_ddragon():
    v = tai_json(f"{DDRAGON}/api/versions.json")[0]
    with ThreadPoolExecutor(4) as ex:
        tuong, do, he, khoa = ex.map(lambda n: tai_json(f"{DDRAGON}/cdn/{v}/data/vi_VN/tft-{n}.json")["data"],
                                     ("champion", "item", "trait", "unlockable"))
    return v, tuong, do, he, khoa


def doc_tuong(dd, bang):
    """Trả về tướng, tên Việt của tộc hệ (theo tên tiếng Anh), mã ba ký tự, ảnh."""
    v, tuong_dd, _, he_dd, khoa = dd
    viet = {gon(k): t["name"] for k, t in he_dd.items()}
    ten_viet = {t["name"]: viet[gon(t["apiName"])] for t in bang["traits"] if gon(t["apiName"]) in viet}
    tra = {ma_tuong(u["apiName"]): u for u in bang["units"] if u.get("shopUnit")}
    tuong, ma, anh = {}, {}, {}
    for k, t in tuong_dd.items():
        s = ma_tuong(k)
        if s not in tra:
            continue
        u, mo = tra[s], ""
        if k in khoa:
            dk = "; ".join(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c["description"])).strip(" .") for c in khoa[k]["conditions"])
            cap = khoa[k]["requiredPlayerLevel"]
            mo = f"Đạt cấp {cap}; {dk}" if cap else dk
        ten = {"akalikda": "Akali (K/DA)", "akalitruedamage": "Akali (True Damage)"}.get(s, t["name"])
        tuong[s] = dict(ten=ten, gia=t["cost"], he=[h for h in u["traits"] if h in ten_viet],
                        vai=re.sub(r"(?<=[a-z])(?=[A-Z])", " ", (u.get("role") or "").split("_")[-1]),
                        khoa=k in khoa, mo_khoa=mo, bo_do=[])
        ma[s] = u["code"]
        anh["champions", s] = f"{DDRAGON}/cdn/{v}/img/tft-champion/{t['image'].get('icon') or t['image']['full']}"
        anh["ngang", s] = f"{DDRAGON}/cdn/{v}/img/tft-champion/{t['image']['full']}"
    return tuong, ten_viet, ma, anh


def doc_manh(bang):
    """Đồ ghép -> hai mảnh, theo bảng đồ."""
    return {i["apiName"]: i["composition"] for i in bang["items"] if len(i.get("composition") or []) == 2}


def bo_do_tuong(cum, tuong, ten_do, ghep_duoc):
    """Gộp các bộ ba món của từng tướng ở mọi đội hình."""
    gom = defaultdict(lambda: [0, 0.0])
    for c in cum.values():
        for b in c["builds"]:
            if b["num_items"] == 3 and ma_tuong(b["unit"]) in tuong and all(i in ten_do for i in b["buildName"]):
                g = gom[ma_tuong(b["unit"]), tuple(sorted(b["buildName"]))]
                g[0] += b["count"]
                g[1] += b["count"] * b["avg"]
    for u, t in tuong.items():
        bo = [dict(do=list(k[1]), hang=round(tong / n, 2), tran=n) for k, (n, tong) in gom.items() if k[0] == u]
        nguong = max((b["tran"] for b in bo), default=0) * .1
        t["bo_do"] = sorted((b for b in bo if b["tran"] >= nguong), key=lambda b: b["hang"])[:4]
        nhieu = max((b["tran"] for b in t["bo_do"]), default=0)
        t["bo_do"] = sorted(t["bo_do"], key=lambda b: b["tran"] != nhieu)  # bộ đầu là bộ core
        # Bộ hay dùng nhất chỉ gồm đồ ghép được, để thay các bộ cần ấn hoặc đồ hiếm
        t["thuong"] = max((b for b in bo if all(ghep_duoc(i) for i in b["do"])), key=lambda b: b["tran"], default={}).get("do")


# ---------- đồ tạo tác ----------
def hang_tb(p):
    return sum((i + 1) * x for i, x in enumerate(p)) / sum(p)


def chon_bo(builds, ten_do, ghep_duoc):
    """Một bộ core và ba bộ thay thế, chỉ gồm đồ ghép được."""
    bo = []
    for b in builds:
        do, n = b["buildNames"].split("|"), sum(b["places"])
        if len(do) == 3 and n >= 30 and all(i in ten_do and ghep_duoc(i) for i in do):
            bo.append(dict(do=do, hang=hang_tb(b["places"]), tran=n))
    if not bo:
        return []
    bo.sort(key=lambda b: -b["tran"])
    nhieu, tong = bo[0]["tran"], sum(b["tran"] for b in bo)
    thuong = sum(b["hang"] * b["tran"] for b in bo) / tong
    diem = lambda b: (b["hang"] * b["tran"] + thuong * 200) / (b["tran"] + 200)  # ít trận thì kéo về mức thường
    core = min((b for b in bo if b["tran"] >= .5 * nhieu), key=diem)
    con = [b for b in bo if b is not core][:12]
    pho_bien = [b for b in con if b["tran"] >= .05 * nhieu]
    khac = sorted(pho_bien if len(pho_bien) >= 3 else con[:3], key=diem)[:3]
    return [b | dict(hang=round(b["hang"], 2)) for b in (core, *khac)]


def doc_tao_tac(ma_nguon, ten_do, ghep_duoc):
    """Mỗi tướng khi đủ ba món: hạng trung bình lúc cầm từng món tạo tác, so với mức thường của chính tướng đó.

    Trả về (món theo tướng, bảng xếp hạng món, các bộ ba món theo tướng)."""
    def mot(s):
        try:
            return s, tai_json(f"{API_MON}/unit_detail_items{LOC.format(3)}&unit={ma_nguon[s]}&num_items=3")
        except Exception as e:
            print(f"Bỏ qua đồ tạo tác của {s}: {e!r}")
            return s, {"items": [], "builds": []}
    with ThreadPoolExecutor(6) as ex:
        f_chung = ex.submit(tai_json, f"{API_MON}/items_matches{LOC.format(3)}")
        rieng = list(ex.map(mot, ma_nguon))
        chung = f_chung.result()["results"]
    la_tt = lambda i: "_Artifact_" in i and i in ten_do
    mon = {r["itemName"]: r["places"] for r in chung if la_tt(r["itemName"]) and sum(r["places"])}
    theo_tuong, theo_mon = defaultdict(list), defaultdict(list)
    for s, ds in rieng:
        gom = defaultdict(lambda: [0] * 8)
        for i in ds["items"]:  # đuôi -1, -2 là số món giống nhau trên người
            gom[re.sub(r"-\d$", "", i["itemName"])] = [a + b for a, b in zip(gom[re.sub(r"-\d$", "", i["itemName"])], i["places"])]
        tong = [sum(c) for c in zip(*gom.values())]
        if not sum(tong):
            continue
        thuong = hang_tb(tong)
        for i, p in gom.items():
            n = sum(p)
            if i not in mon or n < 100:
                continue
            hon = thuong - hang_tb(p)
            v = dict(hang=round(hang_tb(p), 2), hon=round(hon, 2), tran=n)
            nang = hon * n / (n + 300)  # ít trận thì kéo về 0
            theo_tuong[s].append((nang, dict(do=i, **v)))
            theo_mon[i].append((nang, n, dict(tuong=s, **v)))
    def lay(ds, sl):  # món tốt hơn mức thường; không đủ ba thì lấy thêm món đỡ thiệt nhất
        ds = [x[-1] for x in sorted(ds, key=lambda x: -x[0])]
        return ds[:max(3, min(sl, sum(v["hon"] > 0 for v in ds)))]

    bang = []
    for i, p in mon.items():
        # Bỏ tướng hiếm khi cầm món này: dưới 1% số lượt dùng
        hop = lay([x for x in theo_mon[i] if x[1] >= .01 * sum(p)], 8)
        bang.append(dict(do=i, hang=round(hang_tb(p), 2), top4=round(sum(p[:4]) / sum(p) * 100, 1), tran=sum(p), hop=hop))
    return {s: lay(ds, 5) for s, ds in theo_tuong.items()}, sorted(bang, key=lambda b: b["hang"]), {
        s: chon_bo(ds["builds"], ten_do, ghep_duoc) for s, ds in rieng}


# ---------- hai trang đối chiếu: hỏng thì bỏ qua ----------
def doc_academy():
    trang = tai(ACADEMY).decode("utf-8", "replace")
    kq = []
    for m in re.findall(r'"(?:[^"\\]|\\.)*compSlug(?:[^"\\]|\\.)*"', trang):
        def tim(o):
            if isinstance(o, dict) and "compSlug" in o:
                kq.append(o)
            elif isinstance(o, (dict, list)):
                for v in o.values() if isinstance(o, dict) else o:
                    tim(v)
        tim(json.loads(json.loads(m)))
    return [dict(hang=c["tier"], chinh=ma_tuong((c.get("mainChampion") or {}).get("apiName") or ""),
                 kho={"EASY": 1, "MEDIUM": 2, "HARD": 3}.get(c.get("difficulty"), 0),
                 link=f"{ACADEMY}/{c['compSlug']}", dau=c.get("sticker") or 0, thu=c.get("displayIndex", 9999),
                 loi=(c.get("mainAugment") or {}).get("apiName") or "",
                 cam=[ma_tuong(u["apiName"]) for u in c["finalComp"] if u.get("items")],
                 o={ma_tuong(u["apiName"]): u.get("boardIndex") for u in c["finalComp"]})
            for c in kq if c.get("isPublic") and c.get("finalComp") and c.get("tier") in list("SABCDX")]


def bang_hang(academy, doi, tuong, ten_loi):
    """Bảng hạng S tới C và X (bài tình huống), kèm dấu tăng, giảm, mới của người chấm.

    Mỗi bài trỏ tới bài gần giống nhất trong app (trùng từ 60% tướng); không có thì `doi` để trống."""
    ra = []
    for c in sorted(academy, key=lambda c: c["thu"]):
        if c["thu"] >= 1000:  # biến thể, trang gốc xếp chồng phía sau
            continue
        chinh = next((u for u in (c["chinh"], *c["cam"], *c["o"]) if u in tuong), None)
        if not chinh:
            continue
        tot, bai = 0, None
        for x in doi:
            co = set(x["cap"][x["chuan"]]["tuong"])
            trung = len(co & c["o"].keys()) / len(co | c["o"].keys())
            d = trung + .3 * (chinh in x["do"]) + .15 * (next(iter(x["do"]), None) == chinh)
            if trung >= .6 and d > tot:
                tot, bai = d, x
        dau = {1: "moi", 2: "tang", 3: "giam", 9: "A", 10: "B", 11: "C"}.get(c["dau"], "")
        ra.append(dict(hang=c["hang"], tuong=chinh, dau=dau, doi=bai["ten"] if bai else "",
                       loi=ten_loi.get(c["loi"], "") if c["hang"] == "X" else ""))
        if bai and c["hang"] != "X" and dau in ("moi", "tang", "giam"):
            bai.setdefault("dau", dau)
    return ra


def doc_flex(bang):
    trang = tai(FLEX).decode("utf-8", "replace")
    ten = {u["name"]: ma_tuong(u["apiName"]) for u in bang["units"] if u.get("shopUnit")}
    kq = []
    for khoi in re.split(r'(?=tier:"\w",comps:)', trang)[1:]:
        for slug, ds, chinh in re.findall(
                r'slug:"([\w-]+)",externalUrl:[^,]*,champions:\$R\[\d+\]=\[([^\]]*)\],carry:"(\w+)"', khoi):
            kq.append(dict(hang=khoi[6].upper(), chinh=ma_tuong(chinh), link=f"{FLEX}/set-19/{slug}",
                           o={ten[t]: None for t in json.loads(f"[{ds}]") if t in ten}))
    return kq


def thu(ham, *a):
    try:
        kq = ham(*a)
    except Exception as e:
        kq = []
        print(f"Bỏ qua {ham.__name__}: {e!r}")
    return kq


def giong_nhat(ds, chuan, chu_luc):
    """Đội ở trang đối chiếu có cùng chủ lực và trùng tướng nhiều nhất."""
    tot, kq = 0, None
    for c in ds:
        chung = len(c["o"].keys() & set(chuan))
        d = chung / max(1, len(c["o"]))
        if c["chinh"] in chu_luc and d >= .7 and (d, chung) > (tot, len(kq["o"].keys() & set(chuan)) if kq else 0):
            tot, kq = d, c
    return kq


def xep_theo(mau, o):
    """Lấy ô của người viết hướng dẫn; tướng họ không dùng thì giữ hàng cũ, tìm ô trống gần nhất."""
    dat = {u: (mau[u] % 7 + 1, 4 - mau[u] // 7) for u in o if mau.get(u) is not None}
    for u, (cot, hang) in o.items():
        if u not in dat:
            trong = [(c, h) for h in range(1, 5) for c in range(1, 8) if (c, h) not in dat.values()]
            dat[u] = min(trong, key=lambda v: (abs(v[1] - hang), abs(v[0] - cot)))
    return dat


# ---------- ảnh ----------
def luu_anh(loai, ma, url):
    dich = ANH / f"{loai}_{ma}.webp"
    if dich.exists():
        return
    try:
        a = Image.open(io.BytesIO(tai(url))).convert("RGBA")
    except Exception:  # không có ảnh thì vẽ tạm một huy hiệu
        a = Image.new("RGBA", (64, 64), "#3a2d5c")
        ImageDraw.Draw(a).polygon([(32, 6), (56, 20), (56, 44), (32, 58), (8, 44), (8, 20)], outline="#ffd479", width=4)
    tam = dich.with_suffix(".tam")
    co = {"champions": (96, 96), "ngang": (256, 152)}.get(loai, (64, 64))
    a.resize(co, Image.LANCZOS).save(tam, "WEBP", quality=90)
    os.replace(tam, dich)


def so_lieu(kq):
    """Hạng của từng đội hình từ số lần về hạng 1 tới 8."""
    ra = {}
    for r in kq["results"]:
        p = r["places"]
        if r["cluster"] not in ("", "-1") and sum(p[:8]):
            n = sum(p[:8])
            ra[r["cluster"]] = dict(count=n, avgPlacement=sum((i + 1) * x for i, x in enumerate(p[:8])) / n,
                                    top4Rate=sum(p[:4]) / n, winRate=p[0] / n)
    return ra, next(r["places"][0] for r in kq["results"] if r["cluster"] == "")


def main():
    ANH.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(5) as ex:
        f_dd, f_cum = ex.submit(doc_ddragon), ex.submit(tai_json, f"{API}/comps_data?queue=1100")
        f_ba, f_nay = (ex.submit(tai_json, f"{API}/comps_stats{LOC.format(n)}") for n in (3, 1))
        f_ac = ex.submit(thu, doc_academy)
        dd, tho, ba, nay, academy = f_dd.result(), f_cum.result(), f_ba.result(), f_nay.result(), f_ac.result()
    if len({tho["cluster_id"], ba["cluster_id"], nay["cluster_id"]}) > 1:
        raise SystemExit("Trang nguồn đang đổi cách gom đội hình, giữ dữ liệu cũ.")
    bang = tai_json(BANG.format(tho["tft_set"]))
    flex = thu(doc_flex, bang)
    ten_loi = {k: v["name"] for k, v in (thu(tai_json, f"{DDRAGON}/cdn/{dd[0]}/data/vi_VN/tft-augments.json") or {"data": {}})["data"].items()}
    huong_dan = [c for c in academy if c["hang"] != "X"]
    cum = tho["results"]["data"]["cluster_details"]
    (ba_ngay, tong_ba), (mot_ngay, tong_nay) = so_lieu(ba), so_lieu(nay)
    ds_tk = lambda d: [dict(labDeckId=k, stats=v) for k, v in d.items()]
    noi = tim_noi(ds_tk(mot_ngay), tong_nay, ds_tk(ba_ngay), tong_ba)

    tuong, ten_viet, ma, viec = doc_tuong(dd, bang)
    ten_do = {k: v["name"] for k, v in dd[2].items() if "CHANGEME" not in k}  # kho của Riot có món chưa đặt tên
    anh_do = {k: f"{DDRAGON}/cdn/{dd[0]}/img/tft-item/{v['image']['full']}" for k, v in dd[2].items()}
    for i in bang["items"]:  # ấn chưa có trong kho của Riot
        k = i["apiName"]
        if k.endswith("_Emblem") and k not in ten_do:
            he = next((v for h, v in ten_viet.items() if gon(k) == gon(h) + "emblem"), None)
            ten_do[k], anh_do[k] = f"Ấn {he}" if he else i["name"], ""
    manh = {k: [ten_do.get(m, m) for m in v] for k, v in doc_manh(bang).items()}
    ghep_duoc = lambda i: not re.search("Emblem|Component|Artifact|Radiant", i)
    bo_do_tuong(cum, tuong, ten_do, ghep_duoc)

    ma_nguon = {ma_tuong(u["apiName"]): u["apiName"] for u in bang["units"] if u.get("shopUnit") and ma_tuong(u["apiName"]) in tuong}
    tt_tuong, tao_tac, bo_tuong = thu(doc_tao_tac, ma_nguon, ten_do, ghep_duoc) or ({}, [], {})
    for u, t in tuong.items():
        t["tao_tac"] = tt_tuong.get(u, [])
        t["bo_do"] = bo_tuong.get(u) or t["bo_do"]

    ra = {}
    for k, c in cum.items():
        if k not in ba_ngay or ba_ngay[k]["count"] < 1000:
            continue
        so = ba_ngay[k]
        chuan = [u for u in dict.fromkeys(map(ma_tuong, c["units_string"].split(", "))) if u in tuong]
        if not 5 <= len(chuan) <= 9:
            continue
        do = {ma_tuong(b["unit"]): list(b["buildName"]) for b in c["builds"]
              if ma_tuong(b["unit"]) in chuan}
        can = [i for i, v in c["build_items"].items() if i.endswith("_Emblem") and i in ten_do and v["pcnt"] >= .5]
        do = {u: b if all(ghep_duoc(i) or i in can for i in b) else tuong[u]["thuong"] or [i for i in b if ghep_duoc(i)] for u, b in do.items()}
        do = {u: b for u, b in do.items() if b}
        ten_tuong = [ma_tuong(n["name"]) for n in c["name"] if n["type"] == "unit" and ma_tuong(n["name"]) in tuong]
        ten_he = [ten_viet[t["name"]] for n in c["name"] if n["type"] == "trait" for t in bang["traits"]
                  if t["apiName"] == n["name"] and t["name"] in ten_viet]
        cap = re.search(r"\d", c["levelling"])
        roll = c["levelling"].startswith("lvl")
        cap_roll = int(cap[0]) if cap else 8
        # Chủ lực: tướng cầm đồ mà không đỡ đòn, ưu tiên tướng đứng tên bài
        danh = [u for u in do if not la_do_don(tuong[u])] or list(do) or chuan
        chinh = next((u for u in ten_tuong if u in danh), danh[0])
        do = {u: do[u] for u in sorted(do, key=lambda u: u != chinh)}
        ba_sao = [u for u in dict.fromkeys(map(ma_tuong, c["stars"])) if u in chuan and tuong[u]["gia"] <= cap_roll - 4] if roll else []
        ten = "/".join(tuong[u]["ten"] for u in (ten_tuong[:2] or [chinh])) + "".join(f" {h}" for h in ten_he[:1])
        can = [ten_do[i] for i in can]
        can += [f"lõi riêng của {tuong[ma_tuong(n['name'])]['ten']}" for n in c["name"]
                if n["name"].endswith("HeroAugment") and ma_tuong(n["name"]) in tuong]
        ac, fl = (giong_nhat(ds, chuan, {chinh, *ten_tuong}) for ds in (huong_dan, flex))
        x = dict(ten=ten, diem=cham(so["avgPlacement"], so["top4Rate"], so["winRate"], so["count"]),
                 hang=round(so["avgPlacement"], 2), top4=round(so["top4Rate"] * 100, 1), top1=round(so["winRate"] * 100, 1),
                 tran=so["count"], roll=roll, cap_roll=cap_roll, kho=ac["kho"] if ac else 0, can=can, chuan=len(chuan),
                 do=do, ba_sao=ba_sao, cap={}, link=(ac or fl or {}).get("link", ""))
        x["sao"] = sao(x["diem"])
        # Chỉ báo nổi với bài đủ mạnh để chơi (từ 4 điểm)
        x["nong"], x["ly_do"] = noi.get(k, (0, [])) if x["diem"] >= 4 else (0, [])
        nang = {s: 2 + (3 if s == chinh else 1.5 if s in do else 0) for s in chuan}
        so_sao = {s: 3 if s in ba_sao else 2 for s in chuan}
        # Tộc hệ của chủ lực và tộc hệ cần kích để mở khóa tướng trong bài
        he_can = dict.fromkeys(tuong[chinh]["he"], 1.5) | {
            h: 4 for u in chuan for h in MOC if h in ten_viet and ten_viet[h] in tuong[u]["mo_khoa"]}
        truoc = []
        for cap in range(4, 10):
            truoc = ds = dung_cap(cap, chuan, nang, tuong, truoc, he_can)
            o = xep_o(ds, tuong, chinh, do)
            if ac and cap == len(chuan) and len(ac["o"].keys() & set(chuan)) >= .7 * len(chuan):
                o, x["theo_mau"] = xep_theo(ac["o"], o), True
            x["cap"][cap] = dict(
                tuong=o, ma="02" + "".join(ma[u] for u in ds).ljust(30, "0") + tho["tft_set"],
                ghi=loi_nhan(cap, x, ds, chuan, tuong),
                he=[f"{n} {ten_viet[h]}" for h, n in toc_he(ds, tuong, so_sao if cap >= len(chuan) else {}) if h in ten_viet])
        x["phu"] = dict(chinh=chinh, tranh=8 * so["count"] / tong_ba, he=toc_he(chuan, tuong, so_sao))
        if ten in ra:  # hai biến thể cùng tên: thêm tướng cầm đồ hoặc tướng chỉ bài này có
            khac = [u for u in [*do, *chuan] if u not in ten_tuong[:2] and u not in ra[ten]["cap"][ra[ten]["chuan"]]["tuong"]]
            if khac:
                x["ten"] = ten = f"{ten} + {tuong[khac[0]]['ten']}"
        if ten not in ra or ra[ten]["diem"] < x["diem"]:
            ra[ten] = x
    if len(ra) < 10:
        raise SystemExit("Nguồn trả về quá ít đội hình, giữ dữ liệu cũ.")
    doi = sorted(ra.values(), key=lambda x: (-x["diem"], x["hang"]))

    for x in doi:
        p = x["phu"]
        chung = [y["ten"] for y in sorted(doi, key=lambda y: -y["phu"]["tranh"]) if y is not x
                 and y["phu"]["tranh"] >= .1 and len(set(x["ba_sao"]) & set(y["ba_sao"])) >= 2]
        x["luu_y"] = luu_y.viet(x, tuong, p["he"], p["chinh"], ten_do, manh, p["tranh"], chung)
    for x in doi:
        del x["phu"]

    # So với lần cập nhật gần nhất của một ngày trước đó
    hom_nay = datetime.now(GIO_VN).strftime("%Y-%m-%d")
    f_ls = RA / "lich_su.json"
    ls = json.loads(f_ls.read_text(encoding="utf-8")) if f_ls.exists() else {}
    cu = ls[max(d for d in ls if d < hom_nay)] if any(d < hom_nay for d in ls) else None
    if cu and sum(x["ten"] in cu for x in doi) < len(doi) / 2:  # đổi nguồn hoặc sang mùa mới, so không có nghĩa
        ls, cu = {}, None
    for x in doi:
        x["doi"] = None if cu is None else "moi" if x["ten"] not in cu else round(x["diem"] - cu[x["ten"]], 1)
    ls[hom_nay] = {x["ten"]: x["diem"] for x in doi}
    ls = {d: ls[d] for d in sorted(ls)[-14:]}

    hang = thu(bang_hang, academy, doi, tuong, ten_loi)

    dung = {i for x in doi for b in x["do"].values() for i in b} | {i for t in tuong.values() for b in t["bo_do"] for i in b["do"]}
    dung |= {b["do"] for b in tao_tac}
    trong_bang = {b["tuong"] for b in hang}  # ảnh ngang chỉ dùng ở bảng hạng
    viec = {k: v for k, v in viec.items() if k[0] != "ngang" or k[1] in trong_bang}
    viec |= {("items", i): anh_do[i] for i in dung}
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda v: luu_anh(*v[0], v[1]), viec.items()))
    for t in tuong.values():
        t["he"] = [ten_viet[h] for h in t["he"]]
        del t["thuong"]
    b = ba["resolved_patch"]
    kq = dict(ban=b["patch"] + (b.get("b_patch_version") or ""), luc=datetime.now(GIO_VN).isoformat(timespec="minutes"),
              tran=tong_ba // 8, gio=72,
              nguon="MetaTFT, TFT Academy, TFT Flex", trang=[["MetaTFT", "https://www.metatft.com"], ["TFT Academy", "https://tftacademy.com"],
                                                              ["TFT Flex", "https://tftflex.com"]],
              tuong=tuong, do={i: ten_do[i] for i in sorted(dung)}, tao_tac=tao_tac, bang_hang=hang, doi=doi)
    for f, v in ((f_ls, ls), (RA / "meta.json", kq)):
        tam = f.with_suffix(".tam")
        tam.write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        os.replace(tam, f)
    can = {f"{loai}_{m}.webp" for loai, m in viec}
    for f in ANH.glob("*.webp"):
        if f.name not in can:
            f.unlink()
    if "--khong-dua-len" not in sys.argv:
        dua_len_app(RA)
    print(f"OK {len(doi)} doi hinh, {len(tuong)} tuong, ban {kq['ban']}, {len(tao_tac)} do tao tac, doi chieu {len(academy)} + {len(flex)}, bang hang {len(hang)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
