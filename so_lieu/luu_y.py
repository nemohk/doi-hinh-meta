"""Viết phần "Lưu ý khi chơi" cho từng đội hình, từ số liệu và đặc điểm tướng, tộc hệ."""
from collections import Counter

GIAM_HOI_MAU = {"Quỷ Thư Morello", "Bùa Đỏ", "Áo Choàng Lửa"}
GIAM_GIAP = {"Cung Xanh", "Giáp Vai Nguyệt Thần"}
GIAM_KHANG = {"Trượng Hư Vô", "Nỏ Sét"}

TUONG = {
    "amumu": "Không để ai đứng cạnh Amumu lúc vào trận, nếu không sẽ mất hiệu ứng Emo.",
    "twisted-fate": "Twisted Fate tăng sức mạnh cho đồng minh gần nhất, luôn đặt cạnh chủ lực.",
    "alistar": "Alistar cần nhiều máu cộng thêm mới bật giảm sát thương, ưu tiên đồ máu cho Alistar.",
    "gwen": "Gwen tạo màn sương 12 giây đầu, gom đồng minh đứng gần để được giảm sát thương.",
}
# Tộc hệ có việc người chơi phải tự làm
HE_XEP = {
    "Beach Pop": "Đặt nhạc cụ Pop Bãi Biển sao cho chủ lực đứng cạnh.",
    "Manager": "Đặt chủ lực vào ô đèn sân khấu của Quản Lý.",
    "Choreographer": "Biên Đạo: hai hàng đầu nhận lá chắn, hai hàng sau nhận thêm sát thương, đừng để chủ lực đánh xa ở hai hàng đầu.",
}
HE_CHOI = {
    "K/DA": "K/DA đếm tổng số sao chứ không đếm số tướng, nâng sao cũng lên được mốc.",
    "Pentakill": "Đừng bán vội tướng Pentakill 2 sao, chúng có thể cần cho điều kiện mở khóa.",
    "True Damage": "Chọn mặt True Damage sớm: mặt A khi đang thắng, mặt B khi đang thua.",
    "Illbeats": "Nhớ chỉnh bàn trộn Illbeats: thủ khi thiếu đồ, công khi chủ lực đã đủ đồ.",
    "Heartsteel": "Đủ 3 Heartsteel được chọn 1 tướng (Bias) để cường hóa kỹ năng, ưu tiên chủ lực đang cầm đủ đồ.",
    "Jazz": "Jazz mạnh theo số tộc hệ đang kích hoạt, trừ tộc hệ riêng của một tướng, nên tránh dùng nhiều tướng độc nhất.",
}


def so(x, le=1):
    return f"{x:.{le}f}".replace(".", ",")


def viet(x, tuong, he, chinh, ten_do, manh, tranh, chung):
    """Trả về [[tiêu đề, nội dung], ...].

    he: tộc hệ đang bật ở đội chuẩn (tên tiếng Anh). manh: mã đồ -> tên các mảnh ghép.
    tranh: số người chơi bài này trung bình mỗi trận. chung: tên các bài phổ biến cùng cần tướng 3 sao này.
    """
    chuan = list(x["cap"][min(9, max(4, x["chuan"]))]["tuong"])
    ten = lambda u: tuong[u]["ten"]
    kq = []

    if x["can"]:
        kq.append(["Điều kiện", f"Chỉ vào bài khi đã có {', '.join(x['can'])}. Không có thì chọn bài khác."])

    khoa = [u for u in chuan if tuong[u]["mo_khoa"]]
    if khoa:
        kq.append(["Phải mở khóa", "\n".join(
            f"• {ten(u)}: {tuong[u]['mo_khoa'][0].lower()}{tuong[u]['mo_khoa'][1:]}." for u in khoa)])

    if x["roll"]:
        ba = ", ".join(ten(u) for u in x["ba_sao"][:4])
        c = f"Giữ trên 50 vàng rồi roll chậm ở cấp {x['cap_roll']}" + (f" tìm 3 sao: {ba}." if ba else ".")
        c += " Đừng lên cấp trước khi chủ lực đủ sao."
    else:
        c = (f"Tiết kiệm để lên cấp {x['cap_roll']} sớm, đừng roll lặt vặt trước đó. "
             "Máu xuống thấp thì roll sớm hơn để giữ mạng.")
    kq.append(["Tiền và cấp", c])

    muc = ("Rất đông người chơi" if tranh >= .35 else "Khá đông người chơi" if tranh >= .25 else "Ít người chơi")
    c = f"{muc}: khoảng {max(1, round(tranh * 10))} lượt trong 10 trận."
    if chung:
        c += f" Tranh tướng 3 sao với: {', '.join(chung[:3])}."
    if tranh >= .25 or chung:
        c += " Nhìn các nhà trước khi theo; đã có 2 người chơi thì nên đổi bài."
    kq.append(["Tranh bài", c])

    if chinh in x["do"]:
        dem = Counter(m for d in x["do"][chinh] for m in manh.get(d, []))
        if dem:
            kq.append(["Mảnh đồ nên giữ", f"Cho {ten(chinh)}: " + ", ".join(
                f"{n} {m}" if n > 1 else m for m, n in dem.most_common())])

    co_do = {ten_do[d] for ds in x["do"].values() for d in ds}
    thieu = []
    if not co_do & GIAM_HOI_MAU and "twisted-fate" not in chuan:
        thieu.append("giảm hồi máu (Quỷ Thư Morello, Bùa Đỏ hoặc Áo Choàng Lửa)")
    phep = "Magic" in tuong[chinh]["vai"]
    if phep and not co_do & GIAM_KHANG:
        thieu.append("giảm kháng phép (Trượng Hư Vô hoặc Nỏ Sét)")
    if not phep and not co_do & GIAM_GIAP:
        thieu.append("giảm giáp (Cung Xanh hoặc Giáp Vai Nguyệt Thần)")
    if thieu:
        kq.append(["Bộ đồ chính còn thiếu", "Dư mảnh thì ghép thêm " + " và ".join(thieu) + " cho tướng phụ."])

    xep = [TUONG[u] for u in chuan if u in TUONG]
    if "rell" in chuan and "mel" in chuan:
        xep.append("70% sát thương Mel phải nhận chuyển sang Rell, nên giữ Rell sống lâu để bảo vệ Mel.")
    xep += [HE_XEP[h] for h, _ in he if h in HE_XEP]
    if not xep:
        xep = ["Đặt chủ lực xa phía đối thủ hay lao vào, và đổi góc khi chỉ còn vài nhà."]
    kq.append(["Xếp cờ", "\n".join(f"• {c}" for c in xep[:3])])

    choi = [HE_CHOI[h] for h, _ in he if h in HE_CHOI][:2]
    if choi:
        kq.append(["Tộc hệ", "\n".join(f"• {c}" for c in choi)])

    if x["top1"] >= 14:
        c = f"Lên đủ đội thì rất mạnh, top 1 tới {so(x['top1'])}%. Đáng để đánh tới cùng."
    elif x["top4"] >= 53 and x["top1"] < 11:
        c = f"Hợp để giữ top 4 ({so(x['top4'])}%), nhưng khó lấy top 1 ({so(x['top1'])}%)."
    elif x["top4"] < 48:
        c = f"Rủi ro cao: chỉ {so(x['top4'])}% vào top 4. Chỉ chơi khi tướng và đồ ra rất thuận."
    else:
        c = f"Cân bằng: top 4 {so(x['top4'])}%, top 1 {so(x['top1'])}%."
    if x["tran"] < 2500:
        c += " Số trận còn ít, điểm có thể thay đổi nhiều."
    kq.append(["Đánh giá", c])
    return kq
