# -*- coding: utf-8 -*-
# Build SHELL s23.html — Table A Sprint 23 (từ 30/11/2026, nhánh r20261130). data-s23.json do fetch_build_s23.py sinh.
# Từ Sprint 16 không còn nhánh r riêng mỗi sprint → chia theo NGÀY TẠO PR; cột "→r" gộp r0810 + r0921 + r1005.
# Page này CHỈ PR tracking (Bảng 1 common + Bảng 2 màn/fix + bảng phụ scaffold) — không có bảng phân công
# (Sprint 19 chưa có plan màn như s15-plan.json).
# RENDER_JS tái sử dụng của build_s12.py (bản PR-only) rồi retarget sang data-s17.json / r810 / Sprint 17.
# Usage: python3 build_s23.py [../data-s23.json]
import json, re, sys, ast
from sprints import nav_html

DATA = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data-s23.json"))
NAV  = nav_html("Sprint 23")
css  = re.search(r'<style>.*?</style>', open("_head.html").read(), re.S).group(0)
MASCOT = ('<script src="https://nguyenducbien-art.github.io/pixel-pets/pixel-pets.js" '
          'data-min="2" data-max="5" defer></script>')
FAVICON = ""
for _l in open("build_s14.py"):
    if _l.startswith("FAVICON = "):
        FAVICON = ast.literal_eval(re.match(r'\s*(".*")', _l[len("FAVICON = "):]).group(1)); break

# ---- RENDER_JS: lấy bản PR-only của build_s12 → retarget ----
_pr = re.search(r'RENDER_JS = r"""(.*?)"""', open("build_s12.py").read(), re.S).group(1)
for _a, _b in [("data-s12.json", "data-s23.json"), ("r20260629", "r20260810"),
               ("r629", "r810"), ("Sprint 12", "Sprint 23"), ("2026-07-27", "2026-11-30")]:
    _pr = _pr.replace(_a, _b)

# ---- CHÈN cột "Screen" (screen_id) — CHỈ Bảng 2 (normalRows), qua param showScreen (giống build_s15) ----
# r.sid nhúng sẵn trong data-s17.json (map ticket→screen_id từ s15-plan.json; Sprint 17 chưa có plan riêng
# nên chỉ khớp được ticket của màn Sprint 15 làm tiếp).
_SCR_CELL = ("+(showScreen?('<td>'+(r.sid?'<span class=\"ticket\">'+esc(String(r.sid))"
             "+'</span>':'<span class=\"cf-na\">—</span>')+'</td>'):'')")
_TICKET_CELL = "+'<td>'+tkLink(r.ticket)+'</td>'"
assert _pr.count(_TICKET_CELL) == 2, "kỳ vọng ô ticket 2 lần (mainRow+scfRow)"
_pr = _pr.replace(_TICKET_CELL, _TICKET_CELL + _SCR_CELL, 1)   # count=1 → chỉ mainRow
for _a, _b in [
    ("function mainRow(r){", "function mainRow(r,showScreen){"),
    ("function mainBlock(rows,title,sub){", "function mainBlock(rows,title,sub,showScreen){"),
    ("return mainRow(r);", "return mainRow(r,showScreen);"),
    ("'<th>Ticket</th><th>Dev</th><th>→base</th>",
     "'<th>Ticket</th>'+(showScreen?'<th>Screen</th>':'')+'<th>Dev</th><th>→base</th>"),
    ("Copilot chỉ đếm PR→base.')", "Copilot chỉ đếm PR→base.',false)"),
    # cột "→r" gộp r20260810 + r20260921 (nhánh sau chưa tồn tại) → không ghi cứng 1 tên nhánh
    ("<th>→r20260810</th>", "<th>→r 1102/1130/1214</th>"),
    # 1 ticket may have 2 rows (common-… branch → Bảng 1, screen branch → Bảng 2) → split by row flag `cm`
    ("var commonRows=D.main.filter(function(r){return COMMON.has(r.ticket);});",
     "function isCm(r){return r.cm!=null?r.cm:COMMON.has(r.ticket);}\n  var commonRows=D.main.filter(isCm);"),
    ("var normalRows=D.main.filter(function(r){return !COMMON.has(r.ticket);});",
     "var normalRows=D.main.filter(function(r){return !isCm(r);});"),
    ("(màn migration + fix lẻ).')", "(màn migration + fix lẻ).',true)"),
    # subtitle: nói rõ luật chia theo ngày + trỏ ngược về page Sprint 15+16
    ("tạo từ <b>2026-11-30</b> vào <b>develop/base</b> / <b>r20260810</b> — chia 2 bảng",
     "tạo từ <b>2026-11-30</b> đến hết <b>2026-12-13</b> (ngày cuối Sprint 23) vào <b>develop/base</b> / <b>r20261130</b> (nhánh của Sprint 23) / <b>r20261102</b> / <b>r20261214</b>"
     " — chia theo NGÀY TẠO PR, PR trước 30/11 xem ở page Sprint 21+22, PR từ 14/12 xem ở page Sprint 24. PR mới của ticket đã có ở sprint trước tự về page của sprint đó. Bên phải #PR là tag nhánh r đích."
     " Chia 2 bảng"),
    ('<a href="index.html" style="font-family:inherit;font-size:12px">← Sprint 13</a>',
     '<a href="s21.html" style="font-family:inherit;font-size:12px">← Sprint 21+22</a> · <a href="s24.html" style="font-family:inherit;font-size:12px">Sprint 24 →</a>'),
]:
    assert _a in _pr, "anchor không thấy: %s" % _a[:50]
    _pr = _pr.replace(_a, _b)
RENDER_JS = _pr

TITLE = "Table A — Sprint 23"

def build(inline):
    data_script = ('<script id="table-data" type="application/json">'
                   + (json.dumps(DATA, ensure_ascii=False) if inline else "") + '</script>')
    return ('<title>' + TITLE + '</title>\n' + FAVICON + '\n' + css + '\n'
            + NAV + '\n<div id="app"></div>\n' + MASCOT + '\n' + data_script + '\n<script>' + RENDER_JS + '</script>')

# artifact = fragment + inline JSON
open("table-a-s23.html", "w").write(build(True))

# hosted = full document, FETCH data-s23.json từ nhánh data (Sprint 23 — cron 30p từ 14/12)
doc = ('<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
       '<meta name="robots" content="noindex, nofollow">\n<title>' + TITLE + '</title>\n' + FAVICON + '\n' + css + '\n</head>\n<body>\n'
       + NAV + '\n<div id="app"></div>\n' + MASCOT + '\n<script id="table-data" type="application/json"></script>\n<script>' + RENDER_JS + '</script>\n</body>\n</html>')
open("s23.html", "w").write(doc)

print("built shell: s23.html (fetch) + table-a-s23.html (artifact,inline) từ data-s23.json |",
      len(DATA["main"]), "main +", len(DATA["scaffold"]), "scaffold")
