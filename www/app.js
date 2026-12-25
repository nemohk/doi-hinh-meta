"use strict";
// Bản web lấy số liệu cùng chỗ với trang. App đã đóng gói có sẵn số liệu lúc đóng gói, rồi tải bản mới từ MANG.
const GOI = !!window.Capacitor?.isNativePlatform?.();
const MANG = "https://nemohk.github.io/doi-hinh-meta/";
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const so = (x, le = 1) => x.toFixed(le).replace(".", ",");
const nghin = x => String(x).replace(/\B(?=(\d{3})+$)/g, ".");
const gon = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/['’.]/g, "");
const anh = (loai, ma) => `anh/${loai}_${encodeURIComponent(ma)}.webp`;

let D, capXem = {}, kieu = "tat", tim = { doi: "", tuong: "", do: "", "tao-tac": "" }, cuon = {}, truoc = "";

const hinhTuong = (u, co) => `<img class="t g${D.tuong[u].gia}" src="${anh("champions", u)}" width="${co}" height="${co}" alt="${esc(D.tuong[u].ten)}" loading="lazy">`;
const hangDo = ds => `<div class="do">${ds.map(m =>
  `<a href="#/do/${encodeURIComponent(D.do[m])}"><img src="${anh("items", m)}" alt="" loading="lazy">${esc(D.do[m])}</a>`).join("")}</div>`;
const hangNguoi = (u, ds, tt = []) => `<div class="khung"><div class="hang"><a class="nguoi" href="#/tuong/${u}">${hinhTuong(u, 48)}${esc(D.tuong[u].ten)}</a>${hangDo(ds)}</div>${tt.length
  ? `<p class="mo">Tạo tác hợp: ${tt.map(v => `<a href="${linkTT(v.do)}">${esc(D.do[v.do])}</a>`).join(", ")}</p>` : ""}</div>`;
const hon = v => v.hon > 0 ? `<span class="hon">tốt hơn ${so(v.hon, 2)}</span>` : `<span>${v.hon ? "kém " + so(-v.hon, 2) : "ngang mức thường"}</span>`;
const linkTT = m => "#/tao-tac/" + encodeURIComponent(D.do[m]);
const linkDoi = x => "#/doi/" + encodeURIComponent(x.ten);

function dauMuc(ten, muc, goiY, them = "") {
  const luc = new Date(D.luc);
  const chu = luc.toLocaleString("vi-VN", { hour: "2-digit", minute: "2-digit", day: "2-digit", month: "2-digit" });
  $("#dau").innerHTML = `<div><h1>${ten}</h1><div class="mo">Bản ${esc(D.ban)} · cập nhật ${chu}</div>${them}
    <input type="search" placeholder="${goiY}" aria-label="${goiY}" value="${esc(tim[muc])}" autocomplete="off"></div>`;
  $("#dau input").oninput = e => { tim[muc] = e.target.value; DS[muc](); };
}
const dauCon = (ten, phu, muc) => {
  $("#dau").innerHTML = `<div class="hang"><button class="lui" aria-label="Quay lại">←</button><div><h1>${ten}</h1><div class="mo">${phu}</div></div></div>`;
  $(".lui").onclick = () => truoc ? history.back() : location.replace("#/" + muc);
};

// --- danh sách ---
const DAU = { tang: ["▲", "Mạnh lên"], giam: ["▼", "Yếu đi"], moi: ["+", "Mới vào bảng"] };
const xuHuong = (d, chu) => DAU[d] ? `<span class="xu ${d}"${chu ? "" : ` role="img" aria-label="${DAU[d][1]}"`}>${DAU[d][0]}${chu ? " " + DAU[d][1] : ""}</span>` : "";
const BAC = { S: "Mạnh nhất", A: "Rất mạnh", B: "Ổn", C: "Kém hơn", D: "Yếu", X: "Tình huống" };
function theBac(b) {
  const x = D.doi.find(x => x.ten === b.doi), ds = x?.cap[x.chuan].he || [], ten = h => h.replace(/^\d+ /, "");
  // Hệ chính: hệ có trong tên bài, rồi tới hệ của chính tướng này
  const he = ds.find(h => x.ten.includes(ten(h))) || ds.find(h => D.tuong[b.tuong].he.includes(ten(h))) || ds[0] || D.tuong[b.tuong].he[0] || "";
  const lon = b.hang === "S" || b.hang === "A", do_ = lon && x?.do[b.tuong] || [];
  return `<a class="the" href="${x ? linkDoi(x) : "#/tuong/" + b.tuong}"><img class="nen" src="${anh("ngang", b.tuong)}" alt="" loading="lazy">
    ${b.hang === "X" ? `<span class="xu muc">Hạng ${esc(b.dau)}</span>` : xuHuong(b.dau, lon)}
    <span class="chu"><b>${esc(D.tuong[b.tuong].ten)}</b><small>${b.hang === "X" ? b.loi ? "Lõi: " + esc(b.loi) : esc(he) : esc(he) + (lon && x ? ` · ${x.roll ? "roll" : "lên"} ${x.cap_roll}` : "")}</small>
    ${do_.length ? `<span class="mon">${do_.map(m => `<img src="${anh("items", m)}" alt="${esc(D.do[m])}" loading="lazy">`).join("")}</span>` : ""}</span></a>`;
}
function veBangHang(q) {
  const hop = b => gon(D.tuong[b.tuong].ten + " " + b.doi + " " + b.loi).includes(q);
  const hang = Object.keys(BAC).map(h => [h, D.bang_hang.filter(b => b.hang === h && hop(b))]).filter(([, ds]) => ds.length);
  $("#trang").innerHTML = hang.length ? `${hang.map(([h, ds]) => `<section class="bac b${h}"><h2><span>${h}</span>${BAC[h]}<i>${ds.length} bài</i></h2>
    ${h === "X" ? `<p class="mo">Chỉ chơi khi có đúng lõi hoặc ấn. Hạng ghi trên ảnh là độ mạnh khi đã có đủ.</p>` : ""}<div>${ds.map(theBac).join("")}</div></section>`).join("")}
    <p class="mo">${["tang", "giam", "moi"].map(d => xuHuong(d, true)).join(" &nbsp; ")}</p>
    <p class="mo">Bảng này do người viết hướng dẫn chấm, nên có thể khác điểm tính theo số trận ở mục Tất cả.</p>${CHAN}`
    : `<p class="trong">Không tìm thấy đội hình.</p>`;
}
const DS = {
  doi() {
    const q = gon(tim.doi.trim());
    if (kieu === "hang") return veBangHang(q);
    const chiNoi = kieu === "noi";
    let ds = chiNoi ? D.doi.filter(x => x.ly_do.length).sort((a, b) => b.nong - a.nong) : D.doi;
    ds = ds.filter(x => gon(x.ten).includes(q) || Object.keys(x.cap[x.chuan]?.tuong || {}).some(u => gon(D.tuong[u].ten).includes(q)));
    $("#trang").innerHTML = ds.map(x => {
      const dau = x.dau || (x.doi === "moi" ? "moi" : "");
      return `<a class="doi s${x.sao}" href="${linkDoi(x)}"><b>${esc(x.ten)}${x.can.length ? " *" : ""}</b><span class="diem">${so(x.diem)}</span>
        <div><span class="sao" aria-label="${x.sao} sao">${"★".repeat(x.sao)}</span><div class="anh-nho">${Object.keys(x.do).slice(0, 5).map(u => hinhTuong(u, 34)).join("")}</div></div>
        <div class="phai">${dau ? `<div>${xuHuong(dau, true)}</div>` : ""}${x.roll ? "Roll" : "Lên"} cấp ${x.cap_roll}</div>
        ${x.ly_do.length ? `<div class="nhan-noi">Đang nổi: ${esc(x.ly_do.join("; "))}</div>` : ""}</a>`;
    }).join("") + (ds.length ? `<p class="mo">* Chỉ nên chơi khi có đúng lõi hoặc ấn.</p>${CHAN}`
      : `<p class="trong">${chiNoi && !q ? "Hôm nay chưa có bài nào nổi." : "Không tìm thấy đội hình."}</p>`);
  },
  tuong() {
    const q = gon(tim.tuong.trim());
    const ds = Object.keys(D.tuong).filter(u => gon(D.tuong[u].ten + " " + D.tuong[u].he.join(" ")).includes(q));
    const gia = [...new Set(ds.map(u => D.tuong[u].gia))].sort((a, b) => a - b);
    $("#trang").innerHTML = gia.map(g => `<h2>${g} vàng</h2><div class="luoi">${ds.filter(u => D.tuong[u].gia === g)
      .sort((a, b) => D.tuong[a].ten.localeCompare(D.tuong[b].ten, "vi")).map(u => `<a href="#/tuong/${u}">${hinhTuong(u, 60)}${esc(D.tuong[u].ten)}</a>`).join("")}</div>`).join("")
      || `<p class="trong">Không tìm thấy tướng.</p>`;
  },
  do() {
    const q = gon(tim.do.trim()), ds = [...DO].filter(([ten, v]) => v.nguoi.length + v.doi.length && gon(ten).includes(q)).sort((a, b) => a[0].localeCompare(b[0], "vi"));
    $("#trang").innerHTML = ds.length ? `<div class="luoi">${ds.map(([ten, v]) =>
      `<a href="#/do/${encodeURIComponent(ten)}"><img class="vuong" src="${anh("items", v.ma)}" alt="" loading="lazy">${esc(ten)}</a>`).join("")}</div>`
      : `<p class="trong">Không tìm thấy đồ.</p>`;
  },
};

DS["tao-tac"] = () => {
  const q = gon(tim["tao-tac"].trim()), tat = D.tao_tac || [];
  const ds = tat.map((b, i) => [b, i + 1]).filter(([b]) => gon(D.do[b.do] + " " + b.hop.map(h => D.tuong[h.tuong].ten).join(" ")).includes(q));
  $("#trang").innerHTML = ds.length ? `<p class="mo">Xếp theo hạng trung bình khi có món này. Ba tướng bên dưới là ba tướng hợp nhất.</p>${ds.map(([b, i]) =>
    `<a class="khung tt" href="${linkTT(b.do)}"><span class="thu">${i}</span><img class="vuong" src="${anh("items", b.do)}" width="52" height="52" alt="" loading="lazy">
      <div><b>${esc(D.do[b.do])}</b><div class="hop">${b.hop.slice(0, 3).map(h => `<span>${hinhTuong(h.tuong, 34)}${esc(D.tuong[h.tuong].ten)}</span>`).join("")}</div></div>
      <div class="phai">Hạng TB<br><b>${so(b.hang, 2)}</b></div></a>`).join("")}`
    : `<p class="trong">${tat.length ? "Không tìm thấy đồ tạo tác." : "Chưa có số liệu đồ tạo tác."}</p>`;
};

// Cùng một món có hai mã từ hai nguồn, nên gộp theo tên
let DO;
function gopDo() {
  DO = new Map();
  for (const [ma, ten] of Object.entries(D.do)) if (!DO.has(ten)) DO.set(ten, { ma, nguoi: [], doi: [] });
  for (const [u, t] of Object.entries(D.tuong)) for (const b of t.bo_do) for (const ten of new Set(b.do.map(m => D.do[m]))) {
    const v = DO.get(ten);
    if (!v.nguoi.some(n => n.u === u)) v.nguoi.push({ u, b });
  }
  for (const x of D.doi) for (const [u, ds] of Object.entries(x.do)) for (const ten of new Set(ds.map(m => D.do[m]))) DO.get(ten).doi.push({ u, x });
}

// --- trang chi tiết ---
function veDoi(x) {
  const kho = { 1: "Dễ", 2: "Trung bình", 3: "Khó" }[x.kho];
  dauCon(esc(x.ten), `<span class="s${x.sao}"><span class="sao">${"★".repeat(x.sao)}</span></span> ${so(x.diem)}/10${kho ? " · " + kho : ""} · ${x.roll ? "roll ở" : "lên"} cấp ${x.cap_roll}`, "doi");
  const chuan = Math.min(9, Math.max(4, x.chuan)), cap = capXem[x.ten] || chuan, c = x.cap[cap];
  let ban = "";
  const viTri = (cot, hang) => { const y = 4 - hang; return [((cot - 1) + (y % 2 ? .5 : 0) + .02) / 7.5 * 100, y * .87 / 4.02 * 100]; };
  for (let h = 1; h < 5; h++) for (let k = 1; k < 8; k++) { const [a, b] = viTri(k, h); ban += `<i class="luc" style="left:${a}%;top:${b}%"></i>`; }
  for (const [u, [k, h]] of Object.entries(c.tuong)) {
    const [a, b] = viTri(k, h), t = D.tuong[u];
    ban += `<a class="luc g${t.gia}" href="#/tuong/${u}" style="left:${a}%;top:${b}%" aria-label="${esc(t.ten)}"><img src="${anh("champions", u)}" alt=""></a>
      <div class="ten" style="left:${a - .27}%;top:${b + 23.5}%"><span>${esc(t.ten)}</span></div>`;
    if (cap >= x.cap_roll && x.ba_sao.includes(u)) ban += `<div class="ba" style="left:${a - .27}%;top:${b + 3}%">★★★</div>`;
  }
  $("#trang").innerHTML = `
    <div class="so"><span>Hạng TB<br><b>${so(x.hang, 2)}</b></span><span>Top 4<br><b>${so(x.top4)}%</b></span><span>Top 1<br><b>${so(x.top1)}%</b></span><span>Số trận<br><b>${nghin(x.tran)}</b></span></div>
    ${x.ly_do.length ? `<p class="nhan-noi">Đang nổi: ${esc(x.ly_do.join("; "))} (so với 2 ngày trước).</p>` : ""}
    <div class="cap">${[4, 5, 6, 7, 8, 9].map(n => `<button data-cap="${n}" aria-pressed="${n === cap}">Cấp ${n}</button>`).join("")}</div>
    <div class="ban">${ban}</div>
    <div class="he">${c.he.map(h => `<span>${esc(h)}</span>`).join("")}</div>
    <p>${esc(c.ghi)}</p>
    ${c.ma ? `<button class="ma">Chép mã đội hình cấp ${cap}</button>` : ""}
        <h2>Lên đồ</h2>${Object.entries(x.do).map(([u, ds]) => hangNguoi(u, ds, D.tuong[u].tao_tac?.filter(v => v.hon > 0).slice(0, 3))).join("")}
    <h2>Lưu ý khi chơi</h2><div class="khung luu">${x.luu_y.map(([a, b]) => `<h3>${esc(a)}</h3><p>${esc(b)}</p>`).join("")}</div>
    <p class="mo">Hàng trên cùng là hàng đầu, sát đối thủ. ${cap === x.chuan ? `Đây là đội hình chuẩn theo số liệu ${D.gio || 24} giờ; vị trí ô là gợi ý.` : `Cấp này là gợi ý; đội hình chuẩn ở cấp ${x.chuan}.`}</p>`;
  document.querySelectorAll("[data-cap]").forEach(b => b.onclick = () => { capXem[x.ten] = +b.dataset.cap; veDoi(x); $(`[data-cap="${b.dataset.cap}"]`).focus({ preventScroll: true }); });
  if (c.ma) $(".ma").onclick = () => chep(c.ma);
}

function veTuong(u) {
  const t = D.tuong[u];
  dauCon(esc(t.ten), `${t.gia} vàng · ${esc(t.he.join(", "))}`, "tuong");
  const bai = D.doi.filter(x => u in (x.cap[x.chuan]?.tuong || {}));
  $("#trang").innerHTML = `${t.mo_khoa ? `<div class="khung"><b>Mở khóa:</b> ${esc(t.mo_khoa)}.</div>` : ""}
    ${t.bo_do.length ? "" : "<h2>Bộ đồ</h2>"}
    ${t.bo_do.map((b, i) => `${["<h2>Bộ đồ core</h2>", "<h2>Có thể dùng</h2>"][i] || ""}<div class="khung${i ? "" : " core"}">${hangDo(b.do)}<div class="so"><span>Hạng TB <b>${so(b.hang, 2)}</b></span>${b.top4 ? `<span>Top 4 <b>${so(b.top4)}%</b></span>` : ""}<span><b>${nghin(b.tran)}</b> trận</span></div></div>`).join("")
      || `<p class="mo">Trang thống kê chưa có đủ số liệu cho tướng này.</p>${D.doi.filter(x => u in x.do).map(x => `<p>Trong bài ${esc(x.ten)}:</p><div class="khung">${hangDo(x.do[u])}</div>`).join("")}`}
    <p class="mo">Core là bộ mạnh nhất trong các bộ được dùng nhiều nhất. Hạng trung bình càng thấp càng tốt. Bộ đồ đi cùng tướng nhiều sao thường có hạng đẹp hơn, nên hãy xem cả số trận.</p>
    ${t.tao_tac?.length ? `<h2>Đồ tạo tác hợp nhất</h2>${t.tao_tac.map(v => `<a class="khung tt" href="${linkTT(v.do)}"><img class="vuong" src="${anh("items", v.do)}" width="44" height="44" alt="" loading="lazy">
      <div><b>${esc(D.do[v.do])}</b><div class="so"><span>Hạng TB <b>${so(v.hang, 2)}</b></span>${hon(v)}<span><b>${nghin(v.tran)}</b> trận</span></div></div></a>`).join("")}
    <p class="mo">"Tốt hơn", "kém" là so với hạng trung bình của ${esc(t.ten)} khi đủ ba món.</p>` : ""}
    <h2>Đội hình có ${esc(t.ten)}</h2>${dsBai(bai)}`;
}
const dsBai = ds => ds.map(x => `<a class="doi s${x.sao}" href="${linkDoi(x)}"><b>${esc(x.ten)}</b><span class="diem">${so(x.diem)}</span></a>`).join("") || `<p class="mo">Chưa có trong đội hình nào.</p>`;

function veDo(ten, muc = "do") {
  const v = DO.get(ten), doi = [...new Map(v.doi.map(n => [n.u, n])).values()].filter(n => !v.nguoi.some(m => m.u === n.u));
  dauCon(esc(ten), "Tướng nên cầm và đội hình dùng món này", muc);
  const tt = (D.tao_tac || []).find(b => D.do[b.do] === ten);
  $("#trang").innerHTML = `<div class="hang"><img class="vuong" src="${anh("items", v.ma)}" width="64" height="64" alt="">${tt
      ? `<div class="so"><span>Hạng TB<br><b>${so(tt.hang, 2)}</b></span><span>Top 4<br><b>${so(tt.top4)}%</b></span><span>Lượt dùng<br><b>${nghin(tt.tran)}</b></span></div>`
      : `<p class="mo">Bộ đồ đề xuất có món này của từng tướng, xếp theo hạng trung bình.</p>`}</div>
    ${tt ? `<h2>Tướng cầm hợp nhất</h2>${tt.hop.map(h => `<a class="khung tt" href="#/tuong/${h.tuong}">${hinhTuong(h.tuong, 48)}<div><b>${esc(D.tuong[h.tuong].ten)}</b>
      <div class="so"><span>Hạng TB <b>${so(h.hang, 2)}</b></span>${hon(h)}<span><b>${nghin(h.tran)}</b> trận</span></div></div></a>`).join("") || `<p class="mo">Chưa có tướng nào cầm món này tốt hơn mức thường.</p>`}
      <p class="mo">"Tốt hơn", "kém" là so với hạng trung bình của chính tướng đó khi đủ ba món. Ít trận thì bị trừ bớt khi xếp.</p>` : ""}
    ${tt && !v.nguoi.length ? "" : `<h2>${tt ? "Bộ đồ có món này" : "Tướng cầm hợp nhất"}</h2>`}${v.nguoi.sort((a, b) => a.b.hang - b.b.hang).slice(0, 15).map(n => `<div class="khung"><div class="hang"><a class="nguoi" href="#/tuong/${n.u}">${hinhTuong(n.u, 48)}${esc(D.tuong[n.u].ten)}</a>${hangDo(n.b.do)}</div>
      <div class="so"><span>Hạng TB <b>${so(n.b.hang, 2)}</b></span><span><b>${nghin(n.b.tran)}</b> trận</span></div></div>`).join("") || (tt ? "" : `<p class="mo">Chưa đủ số liệu theo tướng.</p>`)}
    ${doi.length ? `<h2>Cũng dùng trong đội hình</h2>${doi.map(n => hangNguoi(n.u, n.x.do[n.u])).join("")}` : ""}
    <h2>Đội hình dùng món này</h2>${dsBai([...new Set(v.doi.map(n => n.x))].slice(0, 12))}`;
}

// iPhone: đóng bàn phím xong thanh menu có thể bị kẹt lệch, cuộn nhẹ để Safari tính lại
addEventListener("focusout", e => { if (e.target.matches("input")) setTimeout(() => { const y = scrollY; scrollTo(0, y + 1); scrollTo(0, y); }, 250); });

const CHAN = `<p class="mo chan">Ứng dụng không do Riot Games phát hành hay xác nhận. <a href="#/gioi-thieu">Giới thiệu và quyền riêng tư</a></p>`;
function veGioiThieu() {
  dauCon("Giới thiệu", "Pháp lý và quyền riêng tư", "doi");
  $("#trang").innerHTML = `<h2>Về ứng dụng</h2><p>Tra cứu đội hình, tướng và đồ soạn sẵn cho Đấu Trường Chân Lý. Ứng dụng không đọc trận đang đánh và không theo dõi đối thủ.</p>
    <h2>Quyền sở hữu</h2><p>Hỗ trợ TFT không được Riot Games xác nhận và không thể hiện quan điểm của Riot Games hay bất kỳ ai chính thức tham gia sản xuất, quản lý tài sản của Riot Games. Riot Games và mọi tài sản liên quan là nhãn hiệu hoặc nhãn hiệu đã đăng ký của Riot Games, Inc.</p>
    <p class="mo" lang="en">Hỗ trợ TFT isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.</p>
    <h2>Nguồn số liệu</h2><p>${D.trang ? `Số liệu đội hình: ${D.trang.map(([t, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`).join(", ")}. Tên, ảnh tướng và đồ: Riot Games.` : esc(D.nguon || "") + "."}</p>
    <h2>Quyền riêng tư</h2><p>Ứng dụng không yêu cầu đăng nhập, không có quảng cáo và không thu thập thông tin cá nhân. Dữ liệu đội hình được lưu trên máy bạn để xem khi mất mạng; gỡ ứng dụng là xóa hết.</p>
    <p>Khi tải dữ liệu mới, máy chủ có thể ghi lại địa chỉ IP và thời điểm truy cập như mọi trang web.</p>`;
}

// --- điều hướng ---
function ve() {
  const [, muc = "doi", ma = ""] = location.hash.split("/");
  if (muc === "gioi-thieu") { document.querySelectorAll("nav a").forEach(a => a.removeAttribute("aria-current")); veGioiThieu(); return; }
  const m = DS[muc] ? muc : "doi";
  let id = "";
  try { id = decodeURIComponent(ma); } catch { /* địa chỉ hỏng: về danh sách */ }
  document.querySelectorAll("nav a").forEach(a => a.dataset.muc === m ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  const x = m === "doi" && D.doi.find(x => x.ten === id);
  if (x) veDoi(x);
  else if (m === "tuong" && Object.hasOwn(D.tuong, id)) veTuong(id);
  else if ((m === "do" || m === "tao-tac") && DO.has(id)) veDo(id, m);
  else {
    if (m === "doi") {
      const n = D.doi.filter(x => x.ly_do.length).length;
      const nut = [["tat", `Tất cả (${D.doi.length})`], ...(D.bang_hang?.length ? [["hang", "Bảng hạng"]] : []), ["noi", `Đang nổi (${n})`]];
      if (!nut.some(([k]) => k === kieu)) kieu = "tat";
      dauMuc("Đội hình", "doi", "Tìm đội hình hoặc tướng", `<div class="chon">${nut.map(([k, t]) => `<button class="${k === "noi" ? "noi" : ""}" data-kieu="${k}" aria-pressed="${k === kieu}">${t}</button>`).join("")}</div>`);
      document.querySelectorAll("[data-kieu]").forEach(b => b.onclick = () => { kieu = b.dataset.kieu; ve(); scrollTo(0, 0); });
    } else dauMuc(...{ tuong: ["Tướng", m, "Tìm tướng hoặc tộc hệ"], do: ["Đồ", m, "Tìm đồ"], "tao-tac": ["Top đồ tạo tác", m, "Tìm đồ tạo tác hoặc tướng"] }[m]);
    DS[m]();
  }
}
let dang = "";
addEventListener("hashchange", () => {
  if (!D) return;
  cuon[dang] = viTriCuon; truoc = dang; dang = location.hash;
  ve();
  scrollTo(0, /^#\/[\w-]+$/.test(dang) ? cuon[dang] || 0 : 0);
});
let viTriCuon = 0;
addEventListener("scroll", () => { if (location.hash === dang) viTriCuon = scrollY; }, { passive: true });

let henBao;
function bao(chu) {
  $("#bao").textContent = chu; $("#bao").classList.add("hien");
  clearTimeout(henBao); henBao = setTimeout(() => $("#bao").classList.remove("hien"), 2200);
}
async function chep(chu) {
  let duoc = false;
  try { await navigator.clipboard.writeText(chu); duoc = true; } catch {
    const o = document.createElement("textarea"); // dự phòng khi không có https
    o.value = chu; o.style.cssText = "position:fixed;opacity:0"; document.body.append(o); o.select();
    duoc = document.execCommand("copy"); o.remove();
  }
  bao(duoc ? "Đã chép mã. Mở Kế Hoạch Đội Hình trong game để dán." : "Không chép được, hãy thử lại.");
}

async function tai() {
  if (!GOI) return hien(await doc(""));
  if (!D) {
    let luu = null;
    try { luu = JSON.parse(localStorage.getItem("meta")); } catch { /* bản lưu hỏng: dùng bản kèm app */ }
    const kem = await doc("");
    hien(luu && new Date(luu.luc) > new Date(kem.luc) ? luu : kem);
  }
  const moi = await doc(MANG).catch(() => null); // mất mạng: giữ bản đang có
  if (!moi || new Date(moi.luc) <= new Date(D.luc)) return;
  hien(moi);
  try { localStorage.setItem("meta", JSON.stringify(moi)); } catch { /* máy hết chỗ: lần sau tải lại */ }
}
async function doc(goc) {
  const r = await fetch(goc + "du_lieu/meta.json", { cache: "no-store" });
  if (!r.ok) throw new Error(r.status);
  return r.json();
}
function hien(m) {
  if (D && m.luc === D.luc) return;
  const lanDau = !D;
  D = m; gopDo();
  if (lanDau) { dang = location.hash; ve(); }
  else if (document.activeElement?.tagName !== "INPUT") { const y = scrollY; ve(); scrollTo(0, y); }
}
// Tướng, đồ ra sau lúc đóng gói thì chưa có ảnh trong app: lấy ảnh trên mạng
if (GOI) addEventListener("error", e => {
  const o = e.target, s = o.tagName === "IMG" && o.getAttribute("src");
  if (s && s.startsWith("anh/")) o.src = MANG + s;
}, true);
tai().catch(() => $("#trang").innerHTML = `<p class="trong">Không tải được dữ liệu. Kiểm tra mạng rồi mở lại app.</p>`);
// Mở lại app thì xem có đội hình mới không
document.addEventListener("visibilitychange", () => { if (!document.hidden) tai().catch(() => {}); });
if (!GOI && "serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
