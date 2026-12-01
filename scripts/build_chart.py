#!/usr/bin/env python3
"""生成可独立打开的高清字根图 SVG（宣纸墨韵配色 + 官方 V9 键帽排版）。

所有文字均转为矢量路径，不依赖系统字体，在相册 / 浏览器 / 设计软件中均清晰无方框。
输出：src/zigen-chart.svg
"""
import base64
import io
import pathlib

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

# 与网站 :root 1:1 同一套宣纸墨韵配色
BG = "#f8f7f4"
SURFACE = "#ffffff"
SURFACE_2 = "#f1efe9"
INK = "#1a1816"
INK_SOFT = "#57534e"
INK_FAINT = "#847e77"
LINE = "#e8e5de"
KEY_STROKE = "#d6d2c9"
BLUE = "#25548a"
ACCENT = "#c23b32"
BADGE_BG = "#f9eceb"

W, H = 1440, 920
KW, KH, GAP = 122, 134, 10


def load(name):
    b64 = (SRC / (name + ".b64")).read_text().strip()
    font = TTFont(io.BytesIO(base64.b64decode(b64)))
    return font.getBestCmap(), font.getGlyphSet(), font["head"].unitsPerEm


PUA_CMAP, PUA_GS, PUA_UPEM = load("jdh_font.woff")
CJK_CMAP, CJK_GS, CJK_UPEM = load("jdh_roots_font.woff")


def resolve(ch):
    cp = ord(ch)
    if cp in PUA_CMAP:
        return PUA_GS, PUA_UPEM, PUA_CMAP[cp]
    if cp in CJK_CMAP:
        return CJK_GS, CJK_UPEM, CJK_CMAP[cp]
    return None, None, None


# 与 zg-data-jdh.js 的 mapZg 完全一致的窄偏旁光学字宽与左缩进
OPTICAL_WIDTH = {
    "纟": 0.5, "钅": 0.5, "扌": 0.5, "⻊": 0.5, "氵": 0.5, "亻": 0.5, "阝": 0.5, "": 0.5,
    "礻": 0.8, "衤": 0.8,
    "讠": 0.7, "牜": 0.7, "": 0.7,
    "犭": 0.7, "忄": 0.7,
}
OPTICAL_INDENT = {"犭": 0.25, "忄": 0.25}


def advance(ch, size, optical=False):
    if optical and ch in OPTICAL_WIDTH:
        return size * OPTICAL_WIDTH[ch]
    gs, upem, name = resolve(ch)
    if gs is None:
        return size * 0.5
    return gs[name].width * size / upem


def glyph_path(ch, x, baseline, size):
    gs, upem, name = resolve(ch)
    if gs is None:
        print(f"警告：字体缺字 {ch!r} U+{ord(ch):04X}")
        return ""
    s = size / upem
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x, baseline)))
    d = pen.getCommands()
    return f'<path d="{d}"/>' if d else ""


def text_width(text, size, optical=False):
    return sum(advance(c, size, optical=optical) for c in text)


def text_paths(text, x, baseline, size, color, anchor="start", optical=False):
    total = text_width(text, size, optical=optical)
    if anchor == "end":
        x -= total
    elif anchor == "middle":
        x -= total / 2
    out, cursor = [], x
    for ch in text:
        dx = size * OPTICAL_INDENT.get(ch, 0.0) if optical else 0.0
        d = glyph_path(ch, cursor + dx, baseline, size)
        if d:
            out.append(d)
        cursor += advance(ch, size, optical=optical)
    body = "".join(out)
    return f'<g fill="{color}">{body}</g>' if body else ""


# 与官方 V9 字根图（Ver.261201_1310）完全一致的每键行排布：
# 每项为 (主字根串, 右侧灰字标注)
CHART_LAYOUT = {
    "q": [("鱼", ""), ("户尸", ""), ("走辶廴", "")],
    "w": [("木", ""), ("付田", "")],
    "e": [("而", ""), ("电厉", ""), ("人𠂉入丝纟", ""), ("夫失朱未末", "")],
    "r": [("止", ""), ("广厂", "")],
    "t": [("石", ""), ("火", ""), ("车舟", ""), ("巴巳已己⺋", "")],
    "y": [("雨⻗", ""), ("女乂", ""), ("巾", "")],
    "u": [("二三", ""), ("力为", "")],
    "i": [("几", ""), ("勿句", ""), ("刀刂", ""), ("亠宀冖", "")],
    "o": [("口", "kǒu"), ("水氺", ""), ("门冂⺆", "")],
    "p": [("工", ""), ("山西覀", ""), ("厶龴", "")],
    "a": [("子皿罒", ""), ("匕七\ue416\ue079", ""), ("弋戈戋\ue03f", ""), ("王玉丰龶", "")],
    "s": [("鬼", ""), ("气彐⼹", ""), ("目自白臼", ""), ("十𠂇干千于", "")],
    "d": [("麻", ""), ("习钅", "")],
    "f": [("方", ""), ("虫\ue0c1", ""), ("八冫丷", ""), ("夕歹死", "")],
    "g": [("五", ""), ("⺈", ""), ("足⻊", ""), ("土士", "")],
    "h": [("礻衤彳", ""), ("釆爫⺍⺌", "")],
    "j": [("扌", ""), ("丁可", ""), ("册\ue055", ""), ("文夂攵", "")],
    "k": [("儿", ""), ("衣", ""), ("寸氵", "")],
    "l": [("又", ""), ("米", ""), ("丬\ue012", ""), ("月⺝", "")],
    "z": [("马", ""), ("艹\ue050", "")],
    "x": [("大", ""), ("亻", "")],
    "c": [("鸟", ""), ("骨", ""), ("讠言音", "")],
    "v": [("日曰⺜", ""), ("廿甘\ue414", "")],
    "b": [("立", ""), ("犬犭", ""), ("牛⺧牜", ""), ("卩\ue0b2阝", "")],
    "n": [("囗", "框"), ("心忄", ""), ("竹⺮灬", "")],
    "m": [("贝", ""), ("疒", "")],
}

STROKE_BADGE = {"d": "横", "p": "竖", "u": "撇", "h": "点", "r": "折"}
ROW_KEYS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
NOTES = [
    "1. 键位 H 的笔画“点”类包括了笔画“捺（乀）”（如“哀”的末形）。",
    "2. 键位 D 的笔画“横”类包括了笔画“提（㇀）”（如“刁”的末形）。",
    "3. 键位 P 的笔画“竖”类包括了笔画“竖钩”（如“手”的末形）。",
    "4. 键位 R 的笔画“折”类包括了各种折撇、折钩、横折钩、竖折钩、折折钩等（如“乃”的首形）。",
    "5. 键位 N 的字根“囗”是框（如“圆”和“黑”的首形），而键位 O 的“口”是 kǒu（如“员”、“史”和“哟”的首形）。",
    "6. 键位 H 的字根“釆”并非“采集”的“采”字，而是“番”字的上部。",
    "7. 键位 Z 的字根“艹”是草字头（如“花”的首形），并非“廾”，类似“弄”的末形取“竖”。",
]


def main():
    parts = [
        "<defs>",
        '  <filter id="cardShadow" x="-4%" y="-4%" width="108%" height="112%">',
        '    <feDropShadow dx="0" dy="6" stdDeviation="12" flood-color="#1a1816" flood-opacity="0.045"/>',
        "  </filter>",
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="{BG}"/>',
    ]

    # 1. 顶部编辑感页头（与官网首屏徽标 & 标题风格统一）
    parts.append(f'<circle cx="58" cy="52" r="3.5" fill="{ACCENT}"/>')
    parts.append(text_paths("简单鹤 · 音形输入方案", 70, 57, 13.5, INK_FAINT))
    parts.append(text_paths("简单鹤 26 键字根图", 52, 100, 32, INK))

    # 右上角胶囊规格标签
    pill_txt = "V9 · 26 键 · 97 字根"
    pill_w = text_width(pill_txt, 13) + 32
    pill_x = W - 52 - pill_w
    parts.append(
        f'<rect x="{pill_x:.1f}" y="70" width="{pill_w:.1f}" height="32" rx="16" '
        f'fill="{SURFACE}" stroke="{LINE}" stroke-width="1"/>'
    )
    parts.append(text_paths(pill_txt, pill_x + pill_w / 2, 91, 13, INK_SOFT, anchor="middle"))

    # 2. 白色宣纸主卡片容器（包裹 26 键键盘，与官网 .card 一致）
    card_x, card_y, card_w, card_h = 52, 126, W - 104, 486
    parts.append(
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="22" '
        f'fill="{SURFACE}" stroke="{LINE}" stroke-width="1" filter="url(#cardShadow)"/>'
    )

    # 三行 QWERTY 居中排布（官方 V9 右下对齐排版）
    row_y0 = card_y + 30
    row_step = KH + 12
    fsize = 18.5
    note_size = 12.0
    line_h = 27.5
    for ri, keys in enumerate(ROW_KEYS):
        n = len(keys)
        row_w = n * KW + (n - 1) * GAP
        ox = (W - row_w) / 2
        oy = row_y0 + ri * row_step
        for idx, ch in enumerate(keys):
            x = ox + idx * (KW + GAP)
            y = oy
            parts.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{KW}" height="{KH}" rx="13" '
                f'fill="{BG}" stroke="{KEY_STROKE}" stroke-width="1"/>'
            )
            # 左上角粗体键位字母（双层轻微偏移增强字重）
            parts.append(text_paths(ch.upper(), x + 11, y + 27, 19, INK))
            parts.append(text_paths(ch.upper(), x + 11.6, y + 27, 19, INK))

            # 右上角五笔画红色徽标（折/撇/竖/横/点）
            if ch in STROKE_BADGE:
                label = STROKE_BADGE[ch]
                bsize = 15.5
                tw = text_width(label, bsize)
                bw, bh = tw + 12, 26
                bx = x + KW - 10 - bw
                by = y + 9
                parts.append(
                    f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh}" rx="7" '
                    f'fill="{BADGE_BG}" stroke="{ACCENT}" stroke-opacity="0.55" stroke-width="1.3"/>'
                )
                parts.append(text_paths(label, bx + bw / 2, by + 18.5, bsize, ACCENT, anchor="middle"))

            # 右下对齐渲染各行字根（最多 4 行）
            lines = CHART_LAYOUT.get(ch, [])
            num_lines = len(lines)
            rx = x + KW - 11
            base_bottom = y + KH - 15
            for li, (txt, note) in enumerate(lines):
                ly = base_bottom - (num_lines - 1 - li) * line_h
                if note:
                    nw = text_width(note, note_size)
                    parts.append(text_paths(note, rx, ly - 1.0, note_size, INK_FAINT, anchor="end"))
                    parts.append(text_paths(txt, rx - nw - 2.5, ly, fsize, INK, anchor="end"))
                else:
                    parts.append(text_paths(txt, rx, ly, fsize, INK, anchor="end", optical=True))

    # 3. 底部补充辨析卡片（朱红左竖线，与官网 .motto-card / 卡片风格一致）
    note_x, note_y, note_w, note_h = 52, 636, W - 104, 234
    parts.append(
        f'<rect x="{note_x}" y="{note_y}" width="{note_w}" height="{note_h}" rx="18" '
        f'fill="{SURFACE}" stroke="{LINE}" stroke-width="1" filter="url(#cardShadow)"/>'
    )
    parts.append(
        f'<rect x="{note_x}" y="{note_y + 18}" width="3.5" height="{note_h - 36}" rx="2" fill="{ACCENT}"/>'
    )
    parts.append(text_paths("提示与注释", note_x + 26, note_y + 38, 15.5, INK))
    for i, note in enumerate(NOTES):
        parts.append(text_paths(note, note_x + 26, note_y + 66 + i * 23.5, 13, INK_SOFT))

    svg = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
        + "\n".join(p for p in parts if p)
        + "\n</svg>\n"
    )
    out = SRC / "zigen-chart.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"已生成 {out.name}：{len(svg.encode('utf-8')):,} 字节，路径 {svg.count('<path')} 条")


if __name__ == "__main__":
    main()
