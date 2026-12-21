#!/usr/bin/env python3
"""Gera as ilustrações da documentação do AgentSpec.

Padrão visual: editorial limpo em papel (fundo off-white com textura de
jornal nas bordas, título serifado sobre faixas de papel recortado,
marca-texto amarelo, magenta como acento, painéis de papel claro com nós
circulares). Nos GIFs, a composição fica parada e só os conectores
tracejados fluem no sentido das setas, com um ponto "pacote" viajando e
halo pulsante nos nós de resultado. Conectores são polilinhas explícitas
com barramentos para ramificações alternativas (escolha de caminho,
reprovação de gate): o pacote viaja por uma ramificação de cada vez,
nunca pelas alternativas ao mesmo tempo. Gera 7 GIFs (visão geral,
resumo e detalhe de cada caminho) e os 3 cartões da tabela do README.

Uso:  python3 doc/img/gerar-ilustracoes.py
Requer Pillow e fontes Noto Serif / Noto Sans (ou equivalentes nos
caminhos de FONT_CANDIDATES abaixo).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling
W, H = 1080, 1350
INK = (26, 26, 26)
GRAY = (90, 88, 84)
FAINT = (205, 199, 186)
PAPER = (244, 241, 234)
PANEL = (251, 249, 244)
BORDER = (216, 210, 196)
DOTS = (227, 222, 210)
YELLOW = (255, 230, 0)
MAGENTA = (214, 0, 109)
MAGENTA_SOFT = (194, 24, 122)
WHITE = (255, 255, 255)
OUT = os.path.dirname(os.path.abspath(__file__))

FONT_CANDIDATES = {
    "serif_b": ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"],
    "serif_bi": ["/usr/share/fonts/truetype/noto/NotoSerif-BoldItalic.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"],
    "serif_i": ["/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"],
    "sans": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "sans_b": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "sans_i": ["/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}


def font_path(kind):
    for p in FONT_CANDIDATES[kind]:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Fonte não encontrada para {kind}: {FONT_CANDIDATES[kind]}")


def F(kind, size):
    return ImageFont.truetype(font_path(kind), size * S)


def pt(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def text(d, xy, s, font, fill=INK, anchor="la", spacing=3):
    d.multiline_text(pt(*xy), s, font=font, fill=fill, anchor=anchor,
                     spacing=spacing * S,
                     align="center" if anchor[0] == "m" else "left")


def text_w(d, s, font):
    return d.textlength(s, font=font) / S


def torn_strip(d, x0, y0, x1, y1, fill, seed=7, amp=5):
    rnd = random.Random(seed)
    pts = []
    n = 9
    for i in range(n + 1):
        pts.append(pt(x0 + (x1 - x0) * i / n, y0 + rnd.uniform(-amp, amp)))
    for i in range(n, -1, -1):
        pts.append(pt(x0 + (x1 - x0) * i / n, y1 + rnd.uniform(-amp, amp)))
    d.polygon(pts, fill=fill)


# ------------------------------------------------------------------ ícones
def icon(d, kind, cx, cy, color):
    w = 3 * S
    if kind == "user":
        d.ellipse(box(cx - 7, cy - 13, cx + 7, cy + 1), outline=color, width=w)
        d.arc(box(cx - 13, cy - 2, cx + 13, cy + 20), 180, 360, fill=color, width=w)
    elif kind == "search":
        d.ellipse(box(cx - 13, cy - 13, cx + 5, cy + 5), outline=color, width=w)
        d.line([pt(cx + 3, cy + 3), pt(cx + 14, cy + 14)], fill=color, width=w + S)
    elif kind == "layers":
        for dy in (-9, 0, 9):
            d.polygon([pt(cx, cy + dy - 7), pt(cx + 15, cy + dy),
                       pt(cx, cy + dy + 7), pt(cx - 15, cy + dy)],
                      outline=color, width=w)
    elif kind == "doc":
        d.rounded_rectangle(box(cx - 11, cy - 15, cx + 11, cy + 15),
                            radius=3 * S, outline=color, width=w)
        for dy in (-6, 0, 6):
            d.line([pt(cx - 6, cy + dy), pt(cx + 6, cy + dy)], fill=color, width=w - S)
    elif kind == "docplus":
        d.rounded_rectangle(box(cx - 11, cy - 15, cx + 11, cy + 15),
                            radius=3 * S, outline=color, width=w)
        d.line([pt(cx, cy - 7), pt(cx, cy + 7)], fill=color, width=w)
        d.line([pt(cx - 7, cy), pt(cx + 7, cy)], fill=color, width=w)
    elif kind == "list":
        for dy in (-9, 0, 9):
            d.ellipse(box(cx - 14, cy + dy - 2.4, cx - 9.2, cy + dy + 2.4), fill=color)
            d.line([pt(cx - 4, cy + dy), pt(cx + 14, cy + dy)], fill=color, width=w)
    elif kind == "chip":
        d.rounded_rectangle(box(cx - 10, cy - 10, cx + 10, cy + 10),
                            radius=3 * S, outline=color, width=w)
        for t in (-6, 0, 6):
            d.line([pt(cx + t, cy - 16), pt(cx + t, cy - 10)], fill=color, width=w)
            d.line([pt(cx + t, cy + 10), pt(cx + t, cy + 16)], fill=color, width=w)
            d.line([pt(cx - 16, cy + t), pt(cx - 10, cy + t)], fill=color, width=w)
            d.line([pt(cx + 10, cy + t), pt(cx + 16, cy + t)], fill=color, width=w)
        d.ellipse(box(cx - 3, cy - 3, cx + 3, cy + 3), fill=color)
    elif kind == "bolt":
        d.rounded_rectangle(box(cx - 14, cy - 14, cx + 14, cy + 14),
                            radius=5 * S, outline=color, width=w)
        d.polygon([pt(cx + 3, cy - 10), pt(cx - 6, cy + 2), pt(cx - 0.5, cy + 2),
                   pt(cx - 3, cy + 10), pt(cx + 6, cy - 2), pt(cx + 0.5, cy - 2)],
                  fill=color)
    elif kind == "spark":
        for dx, dy, rr in ((-7, -6, 8), (9, 2, 6), (-3, 10, 5)):
            x, y = cx + dx, cy + dy
            d.polygon([pt(x, y - rr), pt(x + rr * .28, y - rr * .28), pt(x + rr, y),
                       pt(x + rr * .28, y + rr * .28), pt(x, y + rr),
                       pt(x - rr * .28, y + rr * .28), pt(x - rr, y),
                       pt(x - rr * .28, y - rr * .28)], fill=color)
    elif kind == "reset":
        d.arc(box(cx - 12, cy - 12, cx + 12, cy + 12), -60, 250, fill=color, width=w)
        d.polygon([pt(cx + 13, cy - 13), pt(cx + 4, cy - 14), pt(cx + 10, cy - 5)],
                  fill=color)
    elif kind == "shield":
        d.polygon([pt(cx, cy - 15), pt(cx + 13, cy - 9), pt(cx + 13, cy + 3),
                   pt(cx, cy + 15), pt(cx - 13, cy + 3), pt(cx - 13, cy - 9)],
                  outline=color, width=w)
        d.line([pt(cx - 6, cy - 1), pt(cx - 1.5, cy + 4), pt(cx + 7, cy - 6)],
               fill=color, width=w, joint="curve")
    elif kind == "scale":
        d.line([pt(cx, cy - 14), pt(cx, cy + 12)], fill=color, width=w)
        d.line([pt(cx - 14, cy - 9), pt(cx + 14, cy - 9)], fill=color, width=w)
        for dx in (-14, 14):
            d.line([pt(cx + dx, cy - 9), pt(cx + dx - 6, cy + 3)], fill=color, width=w - S)
            d.line([pt(cx + dx, cy - 9), pt(cx + dx + 6, cy + 3)], fill=color, width=w - S)
            d.arc(box(cx + dx - 7, cy - 1, cx + dx + 7, cy + 9), 0, 180, fill=color, width=w)
        d.line([pt(cx - 8, cy + 14), pt(cx + 8, cy + 14)], fill=color, width=w)
    elif kind == "book":
        d.line([pt(cx, cy - 13), pt(cx, cy + 13)], fill=color, width=w)
        d.polygon([pt(cx, cy - 11), pt(cx - 15, cy - 14), pt(cx - 15, cy + 11),
                   pt(cx, cy + 14)], outline=color, width=w)
        d.polygon([pt(cx, cy - 11), pt(cx + 15, cy - 14), pt(cx + 15, cy + 11),
                   pt(cx, cy + 14)], outline=color, width=w)
    elif kind == "answer":
        d.rounded_rectangle(box(cx - 13, cy - 11, cx + 13, cy + 8),
                            radius=5 * S, fill=color)
        d.polygon([pt(cx - 7, cy + 7), pt(cx - 7, cy + 15), pt(cx + 1, cy + 7)],
                  fill=color)


def answer_check(d, cx, cy, color):
    d.line([pt(cx - 6, cy - 2), pt(cx - 1.5, cy + 3), pt(cx + 7, cy - 6)],
           fill=color, width=3 * S, joint="curve")


R_NODE = 34


def node(d, cx, cy, kind, color, filled=None, icon_color=None):
    if filled:
        d.ellipse(box(cx - R_NODE, cy - R_NODE, cx + R_NODE, cy + R_NODE), fill=filled)
        icon(d, "answer", cx, cy - 1, icon_color)
        answer_check(d, cx, cy - 3, filled)
    else:
        d.ellipse(box(cx - R_NODE, cy - R_NODE, cx + R_NODE, cy + R_NODE),
                  fill=WHITE, outline=color, width=3 * S)
        icon(d, kind, cx, cy, color)


# ------------------------------------------------------------------ layout
# Um diagrama: título em 2 partes, subtítulo com destaque, 2 painéis com
# 2 fileiras de 3 nós cada. Conectores ligam nós por índice global
# (painel, fileira, coluna) e são desenhados animados por cima do estático.
COLS = [235, 555, 875]
PANEL_Y = [356, 742]
ROW_DY = [98, 246]  # centro dos nós dentro do painel (altura 352)
ROW_LABEL_DY = [16, 204]


def node_xy(p, r, c):
    return COLS[c], PANEL_Y[p] + ROW_DY[r]


def build_static(spec):
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img)
    words = ["contexto", "agentes", "arquitetura", "testes", "software",
             "qualidade", "especificação", "processo", "produto", "código",
             "revisão", "gates"]
    f_edge = F("sans", 17)
    for i, y in enumerate(range(14, H, 36)):
        text(d, (-14, y), words[i % len(words)], f_edge, fill=FAINT)
        text(d, (W - 42, y + 8), words[(i + 5) % len(words)], f_edge, fill=FAINT)

    text(d, (W / 2, 34), spec["kicker"], F("sans_b", 21), fill=GRAY, anchor="ma")

    f_title, f_mid = F("serif_b", 92), F("serif_i", 54)
    a, mid, b = spec["title"]
    wa, wm, wb = text_w(d, a, f_title), text_w(d, mid, f_mid), text_w(d, b, f_title)
    gap = 24
    x = (W - (wa + wm + wb + 2 * gap)) / 2
    torn_strip(d, x - 18, 76, x + wa + 18, 186, YELLOW, seed=3)
    text(d, (x, 80), a, f_title)
    x += wa + gap
    text(d, (x, 112), mid, f_mid)
    x += wm + gap
    torn_strip(d, x - 18, 76, x + wb + 18, 186, WHITE, seed=11)
    text(d, (x, 80), b, F("serif_bi", 92))
    d.rectangle(box(x - 4, 182, x + wb + 4, 190), fill=MAGENTA)

    f_sub = F("sans", 29)
    text(d, (W / 2, 208), spec["subtitle"][0], f_sub, fill=GRAY, anchor="ma")
    pre, hl, post = spec["subtitle"][1]
    total = text_w(d, pre, f_sub) + text_w(d, hl, F("sans_b", 29)) + text_w(d, post, f_sub)
    x = (W - total) / 2
    torn_strip(d, x + text_w(d, pre, f_sub) - 5, 246,
               x + text_w(d, pre, f_sub) + text_w(d, hl, F("sans_b", 29)) + 5,
               284, YELLOW, seed=5, amp=3)
    text(d, (x, 248), pre, f_sub, fill=GRAY)
    text(d, (x + text_w(d, pre, f_sub), 248), hl, F("sans_b", 29))
    text(d, (x + text_w(d, pre, f_sub) + text_w(d, hl, F("sans_b", 29)), 248),
         post, f_sub, fill=GRAY)

    answers = []
    for p, panel in enumerate(spec["panels"]):
        y0 = PANEL_Y[p]
        color = INK if p == 0 else MAGENTA
        text(d, (56, y0 - 52), panel["name"], F("serif_b", 38), fill=color)
        text(d, (56 + text_w(d, panel["name"], F("serif_b", 38)) + 16, y0 - 42),
             panel["full"], F("serif_i", 26), fill=GRAY)
        text(d, (W - 56, y0 - 38), panel["note"], F("sans_i", 21),
             fill=GRAY, anchor="ra")
        d.rounded_rectangle(box(56, y0, W - 56, y0 + 352), radius=22 * S,
                            fill=PANEL, outline=BORDER, width=2 * S)
        for gx in range(96, W - 80, 44):
            for gy in range(y0 + 34, y0 + 340, 44):
                d.ellipse(box(gx - 2, gy - 2, gx + 2, gy + 2), fill=DOTS)
        for r, row in enumerate(panel["rows"]):
            cy = y0 + ROW_DY[r]
            text(d, (76 if row["label"] == "SAÍDA" else 82,
                     y0 + ROW_LABEL_DY[r]), row["label"], F("sans_b", 17),
                 fill=color if p else INK)
            for c, (kind, label) in enumerate(row["nodes"]):
                cx = COLS[c]
                if kind == "result":
                    fill_c = INK if p == 0 else MAGENTA
                    icon_c = YELLOW if p == 0 else WHITE
                    answers.append((cx, cy, fill_c, icon_c))
                else:
                    node(d, cx, cy, kind, color)
                if r == 0:
                    text(d, (cx, cy - R_NODE - 56), label, F("sans_b", 22),
                         anchor="ma", spacing=2)
                else:
                    text(d, (cx, cy + R_NODE + 9), label, F("sans_b", 22),
                         anchor="ma", spacing=2)

    # cartões de decisão / rodapé
    cards = spec["cards"]
    f_card_t, f_card = F("serif_bi", 29), F("sans", 23)
    for i, (title, color, bar, lines) in enumerate(cards):
        x0 = 56 + i * 496
        d.rounded_rectangle(box(x0, 1112, x0 + 472, 1252), radius=16 * S,
                            fill=WHITE, outline=BORDER, width=2 * S)
        d.rectangle(box(x0 + 24, 1112, x0 + 448, 1120), fill=bar)
        text(d, (x0 + 26, 1132), title, f_card_t, fill=color)
        y = 1182
        for ln in lines:
            d.rectangle(box(x0 + 26, y + 9, x0 + 36, y + 19), fill=bar)
            text(d, (x0 + 48, y), ln, f_card)
            y += 34
    text(d, (W / 2, 1274), spec["footer"], F("serif_i", 26), fill=GRAY, anchor="ma")
    d.rectangle(box(W / 2 - 120, 1312, W / 2 + 120, 1318), fill=MAGENTA)
    for x, y, s, color in spec.get("rotated", []):
        f = F("sans_b", 17)
        tw = int(text_w(d, s, f)) + 8
        layer = Image.new("RGBA", (tw * S, 30 * S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((4 * S, 4 * S), s, font=f, fill=color + (255,))
        layer = layer.rotate(90, expand=True)
        img.paste(layer, (int((x - 15) * S), int((y - tw / 2) * S)), layer)
    return img, answers


def conn(pts, color, arrow=True, window=None, packet=True, style="dash"):
    """Conector explícito por polilinha.

    window=(início, duração) em quadros do ciclo de 60: o pacote só viaja
    nessa janela, para ramificações alternativas não andarem ao mesmo
    tempo. Sem window, o pacote viaja no ciclo de 30 quadros.
    """
    return {"pts": pts, "color": color, "arrow": arrow, "window": window,
            "packet": packet, "style": style}


def _xy(p, r, c, dx=0, dy=0):
    x, y = node_xy(p, r, c)
    return x + dx, y + dy


def hlink(a, b, color, **kw):
    return conn([_xy(*a, dx=R_NODE + 4), _xy(*b, dx=-R_NODE - 10)], color, **kw)


def vlink(a, b, color, **kw):
    """Vertical entre fileiras: desce se b está abaixo, sobe se acima."""
    if b[1] > a[1]:
        pts = [_xy(*a, dy=R_NODE + 4), _xy(*b, dy=-R_NODE - 10)]
    else:
        pts = [_xy(*a, dy=-R_NODE - 4), _xy(*b, dy=R_NODE + 10)]
    return conn(pts, color, **kw)


def dashed(d, pts, color, phase, pattern=19, dash=12, width=3):
    segs, total = [], 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        ln = math.hypot(x1 - x0, y1 - y0)
        segs.append((x0, y0, x1, y1, ln, total))
        total += ln
    s = 0.0
    while s < total:
        if (s + phase) % pattern < dash:
            for x0, y0, x1, y1, ln, start in segs:
                if start <= s < start + ln:
                    t0 = (s - start) / ln
                    t1 = (min(s + 2.0, start + ln) - start) / ln
                    d.line([pt(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                            pt(x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)],
                           fill=color, width=int(width * S))
                    break
        s += 2.0
    return total, segs


def point_at(segs, total, dist):
    dist %= total
    for x0, y0, x1, y1, ln, start in segs:
        if start <= dist < start + ln:
            t = (dist - start) / ln
            return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    return segs[-1][2], segs[-1][3]


def draw_connector(d, c, phase, frame=None):
    if c["style"] == "dot":
        total, segs = dashed(d, c["pts"], c["color"], phase,
                             pattern=11, dash=3, width=2.5)
    else:
        total, segs = dashed(d, c["pts"], c["color"], phase)
    if frame is None or not c["packet"]:
        return
    if c["window"] is not None:
        start, dur = c["window"]
        local = (frame - start) % 60
        if local >= dur:
            return
        progress = local / dur
    else:
        progress = (frame % 30) / 30
    px, py = point_at(segs, total, progress * total)
    d.ellipse(box(px - 5, py - 5, px + 5, py + 5), fill=c["color"] + (255,))


def arrowheads(d, conns):
    for c in conns:
        if not c["arrow"]:
            continue
        pts, color = c["pts"], c["color"]
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.65, -2.65):
            d.line([pt(x1, y1),
                    pt(x1 + 11 * math.cos(ang + da), y1 + 11 * math.sin(ang + da))],
                   fill=color, width=3 * S)


def draw_annotations(d, spec):
    for x, y, color in spec.get("junctions", []):
        d.ellipse(box(x - 5, y - 5, x + 5, y + 5), fill=color + (255,))
    f = F("sans_b", 18)
    for x, y, s, color in spec.get("pills", []):
        w = text_w(d, s, f) + 26
        d.rounded_rectangle(box(x - w / 2, y - 15, x + w / 2, y + 15),
                            radius=15 * S, fill=WHITE + (255,),
                            outline=color + (255,), width=2 * S)
        text(d, (x, y - 12), s, f, fill=INK, anchor="ma")


def render_gif(spec, filename):
    static, answers = build_static(spec)
    conns = spec["links"]
    pal = static.resize((W, H), Image.LANCZOS).quantize(colors=256)
    frames = []
    n = 60
    for fr in range(n):
        img = static.copy()
        d = ImageDraw.Draw(img, "RGBA")
        phase = (fr / n) * 19 * 3
        for c in conns:
            draw_connector(d, c, phase, frame=fr)
        arrowheads(d, conns)
        draw_annotations(d, spec)
        t = (fr % 30) / 30
        for cx, cy, fill_c, icon_c in answers:
            rr = R_NODE + 5 + t * 20
            d.ellipse(box(cx - rr, cy - rr, cx + rr, cy + rr),
                      outline=fill_c + (int(190 * (1 - t)),), width=3 * S)
            node(d, cx, cy, None, fill_c, filled=fill_c, icon_color=icon_c)
        frames.append(img.resize((W, H), Image.LANCZOS)
                      .quantize(palette=pal, dither=Image.NONE))
    path = os.path.join(OUT, filename)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=50,
                   loop=0, optimize=True, disposal=1)
    print(filename, os.path.getsize(path) // 1024, "KB")


def render_png(spec, filename):
    static, answers = build_static(spec)
    conns = spec["links"]
    d = ImageDraw.Draw(static, "RGBA")
    for c in conns:
        draw_connector(d, c, 0)
    arrowheads(d, conns)
    draw_annotations(d, spec)
    for cx, cy, fill_c, icon_c in answers:
        node(d, cx, cy, None, fill_c, filled=fill_c, icon_color=icon_c)
    path = os.path.join(OUT, filename)
    static.resize((W, H), Image.LANCZOS).save(path, optimize=True)
    print(filename, os.path.getsize(path) // 1024, "KB")


# Painel de execução idêntico nos 7 GIFs. Semântica fiel às skills de run:
# linha principal sequencial Executor -> Gate 1 -> Gate 2 -> Código (o
# Gate 2 só roda se o Gate 1 aprovar); reprovação de cada gate desce para
# o loop, que volta ao executor; débito baixo é anotação lateral
# pontilhada, nunca etapa entre loop e código.
EXEC_PANEL = {
    "name": "Execução", "full": "mesmo motor nos 3 caminhos",
    "note": "por task · loop até 3 tentativas",
    "rows": [
        {"label": "EXECUÇÃO", "nodes": [("chip", "Executor\nda stack"),
                                        ("shield", "Gate 1\nQA Validator"),
                                        ("scale", "Gate 2\nStaff Review")]},
        {"label": "SAÍDA", "nodes": [("reset", "Loop de\ncorreção"),
                                     ("list", "Débito baixo\nanotado"),
                                     ("result", "Código\nconfiável")]},
    ],
}
_EY0, _EY1 = PANEL_Y[1] + ROW_DY[0], PANEL_Y[1] + ROW_DY[1]  # 840, 988
_BUS = _EY0 + 56  # 896: barramento de reprovação, acima dos nós da saída
EXEC_LINKS = [
    hlink((1, 0, 0), (1, 0, 1), MAGENTA_SOFT, window=(0, 15)),
    hlink((1, 0, 1), (1, 0, 2), MAGENTA_SOFT, window=(15, 15)),
    vlink((1, 0, 2), (1, 1, 2), MAGENTA_SOFT, window=(30, 15)),
    # reprovação do Gate 1: desce ao barramento e vai ao loop (Gate 2 nem roda)
    conn([(COLS[1], _EY0 + R_NODE + 4), (COLS[1], _BUS),
          (COLS[0], _BUS), (COLS[0], _EY1 - R_NODE - 10)],
         MAGENTA_SOFT, window=(45, 8)),
    # reprovação do Gate 2: sai pela diagonal até o mesmo barramento
    conn([(COLS[2] - 24, _EY0 + 24), (COLS[2] - 60, _BUS),
          (COLS[0], _BUS), (COLS[0], _EY1 - R_NODE - 10)],
         MAGENTA_SOFT, window=(53, 7)),
    # loop volta ao executor pela esquerda
    conn([(COLS[0] - R_NODE - 4, _EY1), (168, _EY1), (168, _EY0),
          (COLS[0] - R_NODE - 10, _EY0)], MAGENTA_SOFT, window=(0, 12)),
    # débito baixo: anotação pontilhada sem seta, ligada aos gates
    conn([(COLS[1], _EY1 - R_NODE - 4), (COLS[1], _BUS + 14)],
         MAGENTA_SOFT, arrow=False, packet=False, style="dot"),
]
EXEC_PILLS = [
    (715, _EY0, "aprovou", MAGENTA),
    (945, _BUS + 15, "aprovou", MAGENTA),
    (380, _BUS, "reprovou: crítico/alto/médio", MAGENTA),
    (COLS[1], _BUS + 36, "só baixo: anota, não bloqueia", MAGENTA),
]
EXEC_JUNCTIONS = [(COLS[1], _BUS, MAGENTA_SOFT), (COLS[0], _BUS, MAGENTA_SOFT)]
EXEC_ROTATED = [(152, (_EY0 + _EY1) / 2, "volta ao executor", MAGENTA)]


def spec_links(*links):
    return list(links) + EXEC_LINKS


def spec_pills(*pills):
    return list(pills) + EXEC_PILLS


# Ramificação de escolha da visão geral: o selector recomenda e o usuário
# escolhe 1 dos 3 caminhos de código (OU, nunca os 3 em série).
_CY0, _CY1 = PANEL_Y[0] + ROW_DY[0], PANEL_Y[0] + ROW_DY[1]  # 454, 602
_CHOICE_BUS = _CY0 + 72  # 526
CHOICE_LINKS = [
    conn([(COLS[2], _CY0 + R_NODE + 4), (COLS[2], _CHOICE_BUS),
          (COLS[c], _CHOICE_BUS), (COLS[c], _CY1 - R_NODE - 10)],
         INK, window=(c * 20, 20))
    for c in range(3)
]
CHOICE_JUNCTIONS = [(COLS[c], _CHOICE_BUS, INK) for c in range(3)]


def approval_links():
    """Etapas -> artefatos verticais (miniSpec/SDD), pacotes em sequência."""
    return [
        hlink((0, 0, 0), (0, 0, 1), INK, window=(0, 20)),
        hlink((0, 0, 1), (0, 0, 2), INK, window=(20, 20)),
        vlink((0, 0, 0), (0, 1, 0), INK, window=(40, 20)),
        vlink((0, 0, 1), (0, 1, 1), INK, window=(40, 20)),
        vlink((0, 0, 2), (0, 1, 2), INK, window=(40, 20)),
    ]


APPROVAL_PILLS = [
    (395, _CY0 - 30, "aprova", INK),
    (395, _CY0 + 2, "tech alignment opcional", INK),
    (715, _CY0, "aprova", INK),
]


def taskcard_links():
    return [
        hlink((0, 0, 0), (0, 0, 1), INK, window=(0, 20)),
        hlink((0, 0, 1), (0, 0, 2), INK, window=(20, 20)),
        hlink((0, 1, 0), (0, 1, 1), INK, window=(0, 15)),
        vlink((0, 1, 1), (0, 0, 1), INK, window=(15, 15)),
        vlink((0, 0, 2), (0, 1, 2), INK, window=(40, 20)),
    ]


TASKCARD_PILLS = [
    (395, _CY1 - 28, "contribui", INK),
    (COLS[1], _CHOICE_BUS, "entra na geração", INK),
    (COLS[2], _CHOICE_BUS, "contidos no arquivo", INK),
]



DIAGRAMS = {
    "fluxograma-visao-geral.gif": {
        "kicker": "* SPEC-DRIVEN DEVELOPMENT COM IA",
        "title": ("AgentSpec", "em", "fluxo"),
        "subtitle": ("Especifique antes de codar, no tamanho certo da demanda.",
                     ("O caminho certo ", "para cada tamanho", " de demanda.")),
        "panels": [
            {"name": "Escolha", "full": "discovery antes do código",
             "note": "só explorar? conversa direta, sem gates",
             "rows": [
                 {"label": "ENTRADA", "nodes": [("user", "Demanda\nambígua"),
                                                ("search", "Pré-refinamento\nopcional"),
                                                ("scale", "Strategy Selector\nrecomenda")]},
                 {"label": "CAMINHOS", "nodes": [("bolt", "TaskCard\n1 task"),
                                                 ("layers", "miniSpec\n1 a 3 histórias"),
                                                 ("book", "SDD\nfeature complexa")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(
            hlink((0, 0, 0), (0, 0, 1), INK, window=(0, 20)),
            hlink((0, 0, 1), (0, 0, 2), INK, window=(20, 20)),
            *CHOICE_LINKS),
        "pills": spec_pills(
            (395, _CY0, "se a ideia está vaga", INK),
            (715, _CHOICE_BUS, "você escolhe 1 caminho · OU", INK)),
        "junctions": CHOICE_JUNCTIONS + EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("Explorar ou pequena?", INK, YELLOW,
             ["Conversa direta: sem artefato/gates",
              "TaskCard: 1 task, 1 a 3 arquivos"]),
            ("Média ou complexa?", MAGENTA, MAGENTA,
             ["miniSpec: 1 a 3 histórias",
              "SDD: decisão arquitetural nova"]),
        ],
        "footer": "Dúvidas sobre o framework? Pergunte ao /agent-spec-guide",
    },
    "fluxograma-taskcard.gif": {
        "kicker": "* CAMINHO LEVE DO AGENTSPEC",
        "title": ("TaskCard", "em", "1 task"),
        "subtitle": ("Uma entrega atômica, com escopo fechado e aceite objetivo.",
                     ("1 task por vez, ", "sem cerimônia", " a mais.")),
        "panels": [
            {"name": "Geração", "full": "taskcard-generate",
             "note": "11 seções, testes delegados",
             "rows": [
                 {"label": "ENTRADA", "nodes": [("user", "Pedido\npontual"),
                                                ("docplus", "Gerar\nTaskCard"),
                                                ("doc", "task-01-\nslug.md")]},
                 {"label": "CONTEÚDO", "nodes": [("spark", "QA Test\nGenerator"),
                                                 ("list", "Seção 10\nde testes"),
                                                 ("shield", "Critérios\nde aceite")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(*taskcard_links()),
        "pills": spec_pills(*TASKCARD_PILLS),
        "junctions": EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("Use TaskCard quando", INK, YELLOW,
             ["Escopo fechado em 1 a 3 arquivos",
              "CRUD Fast-Path: só Gate 1 (QA)"]),
            ("Suba de caminho quando", MAGENTA, MAGENTA,
             ["Várias histórias: miniSpec",
              "Decisão arquitetural nova: SDD"]),
        ],
        "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
    },
    "fluxograma-minispec.gif": {
        "kicker": "* CAMINHO INTERMEDIÁRIO DO AGENTSPEC",
        "title": ("miniSpec", "em", "1 a 3 US"),
        "subtitle": ("Feature média com rastreabilidade, sem o peso do SDD.",
                     ("Intent, Scope e Tasks ", "na medida certa", " da feature.")),
        "panels": [
            {"name": "Especificação", "full": "intent, scope e tasks",
             "note": "aprovação humana entre etapas",
             "rows": [
                 {"label": "ETAPAS", "nodes": [("book", "Intent\no quê e por quê"),
                                               ("layers", "Scope\no como · variante"),
                                               ("list", "Tasks\ntestes §5 do QA")]},
                 {"label": "ARTEFATOS", "nodes": [("doc", "intent.md"),
                                                  ("doc", "scope.md"),
                                                  ("docplus", "task_plan.md\n+ tasks/Tn.md")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(*approval_links()),
        "pills": spec_pills(*APPROVAL_PILLS),
        "junctions": EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("Use miniSpec quando", INK, YELLOW,
             ["1 a 3 histórias de usuário",
              "Módulo existente, sem ADR nova"]),
            ("Suba de caminho quando", MAGENTA, MAGENTA,
             ["4+ histórias ou multi-persona",
              "Greenfield ou risco alto: SDD"]),
        ],
        "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
    },
    "fluxograma-sdd.gif": {
        "kicker": "* CAMINHO COMPLETO DO AGENTSPEC",
        "title": ("SDD", "com", "PRD"),
        "subtitle": ("Feature complexa alinhada antes de qualquer código.",
                     ("Produto, arquitetura e testes ", "rastreados", " até a task.")),
        "panels": [
            {"name": "Especificação", "full": "prd, tech spec e task plan",
             "note": "aprovação humana entre etapas",
             "rows": [
                 {"label": "ETAPAS", "nodes": [("book", "PRD\no quê e por quê"),
                                               ("layers", "Tech Spec\no como + ADR"),
                                               ("list", "Task Plan\nfases e tasks")]},
                 {"label": "ARTEFATOS", "nodes": [("doc", "prd.md"),
                                                  ("doc", "tech_spec.md"),
                                                  ("docplus", "task_plan.md\n+ tasks/Tn.md")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(*approval_links()),
        "pills": spec_pills(*APPROVAL_PILLS),
        "junctions": EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("Use SDD quando", INK, YELLOW,
             ["4+ histórias ou multi-persona",
              "ADR nova ou greenfield"]),
            ("Desça de caminho quando", MAGENTA, MAGENTA,
             ["1 a 3 histórias: miniSpec",
              "Task isolada e fechada: TaskCard"]),
        ],
        "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
    },
    # GIFs de detalhe: mesma morfologia dos resumos, conteúdo do pipeline
    # completo de cada arquivo em doc/frameworks/.
    "fluxograma-taskcard-detalhe.gif": {
        "kicker": "* PIPELINE COMPLETO DO TASKCARD",
        "title": ("TaskCard", "em", "detalhe"),
        "subtitle": ("Entrada direta ou discovery opcional que recomenda.",
                     ("Perguntas, 11 seções e ", "aceite objetivo", " antes do código.")),
        "panels": [
            {"name": "Geração", "full": "perguntas e template completo",
             "note": "pode decompor em N TaskCards",
             "rows": [
                 {"label": "ENTRADA", "nodes": [("user", "Pedido\ndireto"),
                                                ("docplus", "Gerar com\nperguntas"),
                                                ("doc", "task-01-slug.md\n11 seções")]},
                 {"label": "CONTEÚDO", "nodes": [("spark", "QA Test\nGenerator"),
                                                 ("list", "Seção 10\nde testes"),
                                                 ("shield", "Critérios\nde aceite")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(*taskcard_links()),
        "pills": spec_pills(*TASKCARD_PILLS),
        "junctions": EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("Standard", INK, YELLOW,
             ["11 seções, Gate 1 + Gate 2",
              "N TaskCards + task_plan se exigir"]),
            ("CRUD Fast-Path", MAGENTA, MAGENTA,
             ["Template enxuto, só Gate 1 (QA)",
              "Conclusão: git add, sem commit"]),
        ],
        "footer": "Reprovou 3 vezes? Bloqueia e escala para você decidir",
    },
    "fluxograma-minispec-detalhe.gif": {
        "kicker": "* PIPELINE COMPLETO DO MINISPEC",
        "title": ("miniSpec", "em", "detalhe"),
        "subtitle": ("Cada etapa aprovada antes de a próxima começar.",
                     ("Fases e dependências ", "respeitadas", " na execução.")),
        "panels": [
            {"name": "Especificação", "full": "scope na variante da stack",
             "note": "aprovação humana entre etapas",
             "rows": [
                 {"label": "ETAPAS", "nodes": [("book", "Intent\naprovado"),
                                               ("layers", "Scope\naprovado"),
                                               ("list", "Tasks\ntestes §5 do QA")]},
                 {"label": "ARTEFATOS", "nodes": [("doc", "intent.md"),
                                                  ("doc", "scope.md"),
                                                  ("docplus", "task_plan.md\n+ tasks/Tn.md")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(*approval_links()),
        "pills": spec_pills(*APPROVAL_PILLS),
        "junctions": EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("Execução por fases", INK, YELLOW,
             ["Dependências respeitadas",
              "Lote paralelo só quando seguro"]),
            ("Cleanup opcional", MAGENTA, MAGENTA,
             ["Débitos baixos no run-report",
              "v{N+1}-debits com gates só QA"]),
        ],
        "footer": "Reprovou 3 vezes? Bloqueia e escala para você decidir",
    },
    "fluxograma-sdd-detalhe.gif": {
        "kicker": "* PIPELINE COMPLETO DO SDD",
        "title": ("SDD", "em", "detalhe"),
        "subtitle": ("Produto e arquitetura aprovados antes das tasks.",
                     ("Rastreabilidade ", "da história", " até o teste.")),
        "panels": [
            {"name": "Especificação", "full": "variante e estratégia de testes",
             "note": "aprovação humana entre etapas",
             "rows": [
                 {"label": "ETAPAS", "nodes": [("book", "PRD\naprovado"),
                                               ("layers", "Tech Spec\ncandidatos a ADR"),
                                               ("list", "Task Plan\nUS até a task")]},
                 {"label": "ARTEFATOS", "nodes": [("doc", "prd.md"),
                                                  ("doc", "tech_spec.md"),
                                                  ("docplus", "task_plan.md\n+ tasks/Tn.md")]},
             ]},
            EXEC_PANEL,
        ],
        "links": spec_links(*approval_links()),
        "pills": spec_pills(*APPROVAL_PILLS),
        "junctions": EXEC_JUNCTIONS,
        "rotated": EXEC_ROTATED,
        "cards": [
            ("ADR sem automatismo", INK, YELLOW,
             ["Candidatos detectados na Tech Spec",
              "ADR criada se há decisão nova"]),
            ("Execução e cleanup", MAGENTA, MAGENTA,
             ["Gate 2 confere conformidade ADR",
              "Cleanup via pipeline miniSpec"]),
        ],
        "footer": "Reprovou 3 vezes? Bloqueia e escala para você decidir",
    },
}

# Imagens da tabela do README: morfologia idêntica entre os 3 cartões
# (mesma faixa de título, selo do caminho em posição fixa, mesmas 3 fases
# com mesmos ícones e cores), texto grande para a coluna da tabela.
CARD_PHASES = [
    ("doc", "1 · Especificar", INK),
    ("chip", "2 · Executar por task", INK),
    ("shield", "3 · Validar nos 2 gates", MAGENTA),
]
CARDS = {
    "caminho-taskcard.png": {
        "kicker": "* CAMINHO LEVE", "name": "TaskCard", "badge": "bolt",
        "scope": "1 task pontual",
        "descs": ["1 TaskCard, 11 seções, Seção 10 do QA",
                  "executor com contexto mínimo da task",
                  "QA executa a suíte + Staff Review"],
        "artifacts": ["task-01-slug.md · 11 seções",
                      "Seção 10 de testes delegada ao QA"],
        "when": ["Quando usar: bug, ajuste ou CRUD",
                 "repetido, em 1 a 3 arquivos."],
    },
    "caminho-minispec.png": {
        "kicker": "* CAMINHO INTERMEDIÁRIO", "name": "miniSpec",
        "badge": "layers", "scope": "1 a 3 histórias de usuário",
        "descs": ["Intent, Scope e Tasks aprovados",
                  "uma task atômica por vez, por fases",
                  "QA executa a suíte + Staff Review"],
        "artifacts": ["intent.md · scope.md",
                      "task_plan.md · tasks/Tn.md"],
        "when": ["Quando usar: feature média em",
                 "módulo existente, sem ADR nova."],
    },
    "caminho-sdd.png": {
        "kicker": "* CAMINHO COMPLETO", "name": "SDD", "badge": "book",
        "scope": "feature complexa",
        "descs": ["PRD, Tech Spec e Task Plan aprovados",
                  "fases e tasks rastreáveis até o teste",
                  "QA executa a suíte + Staff Review"],
        "artifacts": ["prd.md · tech_spec.md",
                      "task_plan.md · tasks/Tn.md · ADRs"],
        "when": ["Quando usar: 4+ histórias ou",
                 "greenfield, com decisão nova."],
    },
}


def render_card(spec, filename):
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img)
    words = ["contexto", "agentes", "arquitetura", "testes", "software",
             "qualidade", "especificação", "processo", "produto", "código"]
    for i, y in enumerate(range(14, H, 36)):
        text(d, (-14, y), words[i % len(words)], F("sans", 17), fill=FAINT)
        text(d, (W - 42, y + 8), words[(i + 5) % len(words)], F("sans", 17), fill=FAINT)
    text(d, (W / 2, 52), spec["kicker"], F("sans_b", 26), fill=GRAY, anchor="ma")
    # faixa de título idêntica nos 3; fonte ajustada para preencher
    torn_strip(d, 240, 104, 840, 252, YELLOW, seed=3, amp=7)
    size = 132
    while size > 84 and text_w(d, spec["name"], F("serif_b", size)) > 500:
        size -= 4
    text(d, (W / 2, 182 - size * 0.45), spec["name"], F("serif_b", size),
         anchor="ma")
    # selo do caminho, posição fixa sobre o canto da faixa
    d.ellipse(box(840 - 42, 104 - 42, 840 + 42, 104 + 42), fill=WHITE,
              outline=MAGENTA, width=4 * S)
    icon(d, spec["badge"], 840, 104, MAGENTA)
    text(d, (W / 2, 282), spec["scope"], F("serif_i", 46), fill=GRAY, anchor="ma")
    d.rectangle(box(W / 2 - 130, 348, W / 2 + 130, 356), fill=MAGENTA)

    d.rounded_rectangle(box(76, 388, W - 76, 916), radius=26 * S, fill=PANEL,
                        outline=BORDER, width=2 * S)
    for gx in range(116, W - 100, 44):
        for gy in range(422, 900, 44):
            d.ellipse(box(gx - 2, gy - 2, gx + 2, gy + 2), fill=DOTS)
    ys = [482, 652, 822]
    for i, ((kind, title, color), desc) in enumerate(zip(CARD_PHASES,
                                                         spec["descs"])):
        cy = ys[i]
        if i < 2:
            link_color = INK if i == 0 else MAGENTA_SOFT
            dashed(d, [(190, cy + 52), (190, ys[i + 1] - 62)], link_color, 0)
            arrowheads(d, [conn([(190, cy + 52), (190, ys[i + 1] - 52)],
                                link_color)])
        d.ellipse(box(190 - 48, cy - 48, 190 + 48, cy + 48), fill=WHITE,
                  outline=color, width=4 * S)
        icon(d, kind, 190, cy, color)
        text(d, (286, cy - 44), title, F("sans_b", 46))
        text(d, (286, cy + 16), desc, F("sans", 33), fill=GRAY)

    d.rounded_rectangle(box(76, 948, W - 76, 1236), radius=20 * S, fill=WHITE,
                        outline=BORDER, width=2 * S)
    d.rectangle(box(104, 948, W - 104, 958), fill=MAGENTA)
    text(d, (116, 976), "Artefatos", F("serif_bi", 36), fill=MAGENTA)
    text(d, (116, 1026), spec["artifacts"][0], F("sans_b", 36))
    text(d, (116, 1072), spec["artifacts"][1], F("sans_b", 36))
    text(d, (116, 1128), spec["when"][0], F("sans", 34))
    text(d, (116, 1172), spec["when"][1], F("sans", 34))
    text(d, (W / 2, 1262), "Dúvidas? Pergunte ao /agent-spec-guide",
         F("serif_i", 28), fill=GRAY, anchor="ma")
    path = os.path.join(OUT, filename)
    img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
    print(filename, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    for filename, spec in DIAGRAMS.items():
        render_gif(spec, filename)
    for filename, spec in CARDS.items():
        render_card(spec, filename)
