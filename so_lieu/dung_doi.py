"""Chấm điểm, tìm bài đang nổi, dựng đội hình từng cấp và xếp ô."""
import math
import re

# Mốc kích hoạt dự phòng ở mùa 19; mốc thật được đọc từ trận đấu. K/DA đếm tổng số sao.
MOC = {
    "Beach Pop": [3, 5, 7], "Classical": [2, 4, 6], "EDM": [2], "Gu Feng": [2, 3, 4],
    "Heartsteel": [3, 5, 7], "Hyperpop": [2, 3, 4, 5], "Illbeats": [2, 3, 4],
    "Ionic Spark": [3, 5, 7, 10], "Jazz": [2, 3, 4], "K/DA": [3, 5, 7, 10, 13, 15, 21],
    "Pentakill": [3, 5, 7], "R&B": [2], "Rock": [3, 4, 5, 7], "True Damage": [3, 5],
    "Arcanist": [2, 4, 6], "Bodyguard": [2, 4, 6], "Choreographer": [2, 3, 4, 5],
    "Encore": [2, 4], "Frontman": [2, 4, 6], "Hitmaker": [2, 4], "Juggernaut": [2, 4, 6],
    "Manager": [2, 3, 4], "Prodigy": [2, 3, 4, 5], "Renegade": [2, 3, 4, 5],
    "Slayer": [2, 4, 6], "Swiftstriker": [2, 3, 4, 5], "Trickshot": [2, 3, 4],
}
GIA_TOI_DA = {4: 2, 5: 3, 6: 3, 7: 4, 8: 5, 9: 5}


def cham(hang, top4, top1, tran):
    """Điểm 0-10: 50% hạng trung bình, 30% tỉ lệ top 4, 20% tỉ lệ top 1.
    Đội ít trận bị kéo về mức trung bình để không ăn may."""
    tin = tran / (tran + 1000)
    hang, top4, top1 = (tin * a + (1 - tin) * b for a, b in ((hang, 4.5), (top4, .5), (top1, .125)))
    kep = lambda x: min(1, max(0, x))
    return round(10 * (.5 * kep((5.1 - hang) / 1.1) + .3 * kep((top4 - .4) / .2) + .2 * kep((top1 - .05) / .12)), 1)


def sao(diem):
    return 5 if diem >= 7.5 else 4 if diem >= 6.5 else 3 if diem >= 5 else 2 if diem >= 3 else 1


def tim_noi(nay, tong_nay, ba_ngay, tong_ba, it=300):
    """So 24 giờ qua với 2 ngày trước đó. Trả về {mã bài: (độ nóng, [lý do])}.

    Nổi khi: mới vào bảng thống kê, hoặc số người chơi tăng từ 10%, hoặc hạng trung bình tốt lên
    từ 0,05. Hai điều kiện sau phải vượt mức dao động ngẫu nhiên thì mới tính.
    """
    cu = {c["labDeckId"]: c["stats"] for c in ba_ngay}
    kq = {}
    for c in nay:
        s, u = c["stats"], cu.get(c["labDeckId"])
        if not u:
            kq[c["labDeckId"]] = (50, ["mới vào bảng thống kê trong 24 giờ qua"])
            continue
        n1, n0 = s["count"], u["count"] - s["count"]
        if n0 < it:
            continue
        nong, ly_do = 0, []
        du_kien = n0 * tong_nay / (tong_ba - tong_nay)
        tang = n1 / du_kien - 1
        if tang >= .1 and (n1 - du_kien) / math.sqrt(du_kien * (1 + du_kien / n0)) >= 3:
            nong += tang * 100
            ly_do.append(f"người chơi tăng {tang * 100:.0f}%")
        hang_cu = (u["avgPlacement"] * u["count"] - s["avgPlacement"] * n1) / n0
        tot = hang_cu - s["avgPlacement"]
        if tot >= .05 and tot / (2.2 * math.sqrt(1 / n1 + 1 / n0)) >= 2:
            nong += tot * 100
            ly_do.append(f"hạng trung bình tốt lên {tot:.2f}".replace(".", ","))
        if ly_do:
            kq[c["labDeckId"]] = (round(nong, 1), ly_do)
    return kq


def toc_he(ds, tuong, so_sao):
    dem = {}
    for u in ds:
        for h in tuong[u]["he"]:
            dem[h] = dem.get(h, 0) + (so_sao.get(u, 1) if h == "K/DA" else 1)
    kq = [(h, max(m for m in MOC[h] if m <= n)) for h, n in dem.items() if h in MOC and n >= MOC[h][0]]
    return sorted(kq, key=lambda x: (-x[1], x[0]))


def cap_mo(t):
    m = re.search(r"Đạt cấp (\d+)", t["mo_khoa"])
    return int(m[1]) if m else 5 if t["khoa"] else 0


def la_do_don(t):
    return "Tank" in t["vai"]


def dung_cap(cap, chuan, nang, tuong, truoc, he_can):
    """Tìm đội hình cấp `cap`: ưu tiên tướng trong đội chuẩn, rồi tới tộc hệ kích hoạt."""
    if cap >= len(chuan):
        goc, thieu = list(chuan), cap - len(chuan)
    else:
        goc, thieu = [], cap
    if not thieu:
        return goc
    he_chuan = {h for u in chuan for h in tuong[u]["he"]}
    ung = [u for u, t in tuong.items() if u not in goc and cap >= cap_mo(t) and t["gia"] <= GIA_TOI_DA[cap]
           and (u in chuan or (not t["khoa"] and he_chuan & set(t["he"])))]

    def diem(ds):
        d = sum(nang.get(u, 0) + (.6 if u in truoc else 0) for u in ds)
        d += sum(m * .9 + he_can.get(h, 0) for h, m in toc_he(ds, tuong, {}) if h != "K/DA")
        if goc:  # thêm người vào đội đã đủ: ưu tiên tướng đắt
            d += sum(tuong[u]["gia"] * .5 for u in ds if u not in goc)
        don = sum(la_do_don(tuong[u]) for u in ds)
        return d - 3 * max(0, min(2, len(ds) - 1) - don) - 1.5 * max(0, don - (len(ds) + 1) // 2 - 1)

    tia = [(0, tuple(goc))]
    for _ in range(thieu):
        moi = {}
        for _, ds in tia:
            for u in ung:
                if u not in ds:
                    k = tuple(sorted(ds + (u,)))
                    if k not in moi:
                        moi[k] = diem(k)
        tia = sorted(((d, k) for k, d in moi.items()), reverse=True)[:14]
    return list(tia[0][1]) if tia else goc


def xep_o(ds, tuong, chinh, do):
    """Xếp ô: đỡ đòn hàng đầu, đấu sĩ hai cánh, chủ lực đánh xa ở góc sau."""
    o, con = {}, set(ds)

    def dat(u, cho):
        for v in cho:
            if v not in o.values():
                o[u] = v
                con.discard(u)
                return

    uu_tien = lambda u: (u not in do, -tuong[u]["gia"], u)
    gan = lambda u: bool(re.search("Tank|Fighter|Assassin", tuong[u]["vai"]))
    truoc = [(4, 4), (3, 4), (5, 4), (2, 4), (6, 4), (7, 4), (4, 3), (5, 3)]
    if "amumu" in con:  # Amumu cần đứng một mình để giữ hiệu ứng Emo
        dat("amumu", [(1, 4)])
        truoc = [(4, 4), (5, 4), (3, 4), (6, 4), (7, 4), (5, 3), (6, 3)]
    for u in sorted((u for u in con if la_do_don(tuong[u])), key=uu_tien):
        dat(u, truoc)
    for u in sorted((u for u in con if gan(u)), key=uu_tien):
        dat(u, [(6, 4), (2, 4), (7, 4), (5, 4), (3, 4), (6, 3), (2, 3), (5, 3)] if "amumu" not in ds
            else truoc)
    sau = [(1, 1), (7, 1), (2, 1), (6, 1), (3, 1), (5, 1), (4, 1), (4, 2)]
    if "twisted-fate" in con and chinh in con:  # Twisted Fate tăng sức mạnh cho người đứng cạnh
        dat(chinh, sau)
        dat("twisted-fate", [(2, 1)])
    for u in sorted(con, key=lambda u: (u != chinh, *uu_tien(u))):
        dat(u, sau)
    return o


def loi_nhan(cap, x, ds, chuan, tuong):
    if cap == x["cap_roll"] and x["roll"]:
        ten = [tuong[u]["ten"] for u in x["ba_sao"]]
        return "Dừng ở cấp này để roll" + (f", tìm 3 sao: {', '.join(ten)}." if ten else ".")
    if cap == x["cap_roll"]:
        return "Cấp roll chính: tìm chủ lực và tướng đỡ đòn 2 sao."
    cho = [f"{tuong[u]['ten']}: {tuong[u]['mo_khoa'][0].lower()}{tuong[u]['mo_khoa'][1:]}"
           for u in chuan if u not in ds and tuong[u]["mo_khoa"]]
    if cap < len(chuan) and cho:
        return "Chuẩn bị mở khóa " + "; ".join(cho[:2]) + "."
    if cap > len(chuan):
        return "Đã đủ đội hình chuẩn, tướng thêm vào là gợi ý."
    return "Đội hình chuẩn." if cap == len(chuan) else "Giữ tiền và nâng sao tướng của đội hình cuối."
