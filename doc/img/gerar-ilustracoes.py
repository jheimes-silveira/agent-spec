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
nunca pelas alternativas ao mesmo tempo. Gera 10 GIFs (visão geral, resumo de cada caminho e detalhe em
2 partes encadeadas por caminho: geração e execução) e os 3 cartões
da tabela do README.

Uso:  python3 doc/img/gerar-ilustracoes.py
Requer Pillow e fontes Noto Serif / Noto Sans (ou equivalentes nos
caminhos de FONT_CANDIDATES abaixo).
"""
import math
import os
import sys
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
        for gx in range(px + 40, px + pw - 24, 44):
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
    n = spec.get("frames", 60)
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


# ------------------------------------------------------------------
# Fluxogramas v2 (auditoria de fidelidade 2026-12-21)
#
# Layout flexível por cursor vertical: cabeçalho compacto, painéis
# empilhados com etapas numeradas e listas curtas, faixa de artefatos,
# selos de estado (opcional / você aprova / só QA / bloqueia), cartões
# de decisão e rodapé. Altura por GIF (1620 resumos/visão geral;
# detalhes divididos em parte 1 geração + parte 2 execução).
# Conteúdo fiel às skills/agents/rules; divergências do doc/ não são
# desenhadas (ver auditoria em proactivity/agent-spec-auditoria-fluxo).
# Animação em fases no ciclo de 60 quadros: especificação, execução
# aprovando e reprovação+loop não coexistem como sequência; ramifi-
# cações alternativas (OU) viajam uma de cada vez.
# ------------------------------------------------------------------

DARKGRAY = (64, 62, 58)
_FONT_CACHE = {}


def F2(kind, size):
    key = (kind, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = F(kind, size)
    return _FONT_CACHE[key]


def _fit(d, s, font, max_w, ctx):
    w = text_w(d, s, font)
    if w > max_w:
        print(f"  AVISO largura {w:.0f}>{max_w} em {ctx}: {s!r}")
    return w


def _seal(d, x, y, s, color):
    """Selo pequeno (opcional / você aprova / só QA...). Devolve largura."""
    f = F2("sans_b", 17)
    w = text_w(d, s, f) + 22
    d.rounded_rectangle(box(x, y - 14, x + w, y + 14), radius=14 * S,
                        fill=WHITE, outline=color, width=2 * S)
    text(d, (x + w / 2, y - 11), s, f, fill=color, anchor="ma")
    return w


def _badge(d, cx, cy, n, color):
    d.ellipse(box(cx - 17, cy - 17, cx + 17, cy + 17),
              fill=YELLOW if color == INK else MAGENTA, outline=color,
              width=2 * S)
    text(d, (cx, cy - 13), str(n), F2("sans_b", 20),
         fill=INK if color == INK else WHITE, anchor="ma")


def build_flow_static(spec):
    h = spec["h"]
    img = Image.new("RGB", (W * S, h * S), PAPER)
    d = ImageDraw.Draw(img)
    words = ["contexto", "agentes", "arquitetura", "testes", "software",
             "qualidade", "especificação", "processo", "produto", "código",
             "revisão", "gates"]
    for i, y in enumerate(range(14, h, 36)):
        text(d, (-14, y), words[i % len(words)], F2("sans", 17), fill=FAINT)
        text(d, (W - 42, y + 8), words[(i + 5) % len(words)],
             F2("sans", 17), fill=FAINT)

    # cabeçalho compacto: chapéu (+ selo de parte), título, 1 subtítulo
    text(d, (W / 2, 30), spec["kicker"], F2("sans_b", 21), fill=GRAY,
         anchor="ma")
    if spec.get("part"):
        _seal(d, W - 56 - text_w(d, spec["part"], F2("sans_b", 17)) - 22,
              42, spec["part"], MAGENTA)
    a, mid, b = spec["title"]
    tsize = 88
    while tsize > 64 and (text_w(d, a, F2("serif_b", tsize)) +
                          text_w(d, mid, F2("serif_i", int(tsize * .59))) +
                          text_w(d, b, F2("serif_b", tsize)) + 48) > W - 112:
        tsize -= 4
    f_title = F2("serif_b", tsize)
    f_mid = F2("serif_i", int(tsize * .59))
    wa, wm, wb = (text_w(d, a, f_title), text_w(d, mid, f_mid),
                  text_w(d, b, f_title))
    gap = 24
    x = (W - (wa + wm + wb + 2 * gap)) / 2
    torn_strip(d, x - 18, 68, x + wa + 18, 172, YELLOW, seed=3)
    text(d, (x, 72), a, f_title)
    x += wa + gap
    text(d, (x, 102), mid, f_mid)
    x += wm + gap
    torn_strip(d, x - 18, 68, x + wb + 18, 172, WHITE, seed=11)
    text(d, (x, 72), b, F2("serif_bi", tsize))
    d.rectangle(box(x - 4, 168, x + wb + 4, 176), fill=MAGENTA)

    pre, hl, post = spec["subtitle"]
    f_sub, f_sub_b = F2("sans", 28), F2("sans_b", 28)
    total = text_w(d, pre, f_sub) + text_w(d, hl, f_sub_b) + \
        text_w(d, post, f_sub)
    _fit(d, pre + hl + post, f_sub, W - 112, "subtítulo")
    x = (W - total) / 2
    torn_strip(d, x + text_w(d, pre, f_sub) - 5, 196,
               x + text_w(d, pre, f_sub) + text_w(d, hl, f_sub_b) + 5,
               232, YELLOW, seed=5, amp=3)
    text(d, (x, 198), pre, f_sub, fill=GRAY)
    text(d, (x + text_w(d, pre, f_sub), 198), hl, f_sub_b)
    text(d, (x + text_w(d, pre, f_sub) + text_w(d, hl, f_sub_b), 198),
         post, f_sub, fill=GRAY)

    anchors, answers = {}, []
    y = 258
    for pi, panel in enumerate(spec["panels"]):
        color = panel.get("color", INK if pi % 2 == 0 else MAGENTA)
        px = panel.get("x", 56)
        pw = panel.get("w", W - 112)
        text(d, (px, y), panel["name"], F2("serif_b", 37), fill=color)
        text(d, (px + text_w(d, panel["name"], F2("serif_b", 37)) + 16,
                 y + 9), panel["full"], F2("serif_i", 25), fill=GRAY)
        if panel.get("note"):
            text(d, (px + pw, y + 12), panel["note"], F2("sans_i", 21),
                 fill=GRAY, anchor="ra")
        y0 = y + 52
        d.rounded_rectangle(box(px, y0, px + pw, y0 + panel["h"]),
                            radius=22 * S, fill=PANEL, outline=BORDER,
                            width=2 * S)
        for gx in range(px + 40, px + pw - 24, 44):
            for gy in range(y0 + 30, y0 + panel["h"] - 16, 44):
                d.ellipse(box(gx - 2, gy - 2, gx + 2, gy + 2), fill=DOTS)
        for item in panel["items"]:
            _draw_item(d, item, y0, color, anchors, answers)
        y = y0 + panel["h"] + 24

    # cartões de decisão (2 ou 3 colunas)
    cards = spec["cards"]
    n = len(cards)
    cw = (W - 112 - (n - 1) * 24) / n
    card_h = spec.get("card_h", 168)
    for i, (title, color, bar, lines) in enumerate(cards):
        x0 = 56 + i * (cw + 24)
        d.rounded_rectangle(box(x0, y, x0 + cw, y + card_h),
                            radius=16 * S, fill=WHITE, outline=BORDER,
                            width=2 * S)
        d.rectangle(box(x0 + 24, y, x0 + cw - 24, y + 8), fill=bar)
        text(d, (x0 + 26, y + 18), title, F2("serif_bi", 28), fill=color)
        ly = y + 66
        for ln in lines:
            d.rectangle(box(x0 + 26, ly + 8, x0 + 36, ly + 18), fill=bar)
            _fit(d, ln, F2("sans", 22), cw - 74, f"cartão {title}")
            text(d, (x0 + 48, ly), ln, F2("sans", 22))
            ly += 33
    y += card_h + 22
    text(d, (W / 2, y), spec["footer"], F2("serif_i", 26), fill=GRAY,
         anchor="ma")
    d.rectangle(box(W / 2 - 120, y + 38, W / 2 + 120, y + 44), fill=MAGENTA)
    if y + 60 > h:
        print(f"  AVISO conteúdo termina em {y + 60} > altura {h}")
    return img, answers, anchors


def _draw_item(d, it, y0, panel_color, anchors, answers):
    t = it["t"]
    color = it.get("color", panel_color)
    if t == "step":
        x, y, w = it["x"], y0 + it["y"], it["w"]
        _badge(d, x + 17, y + 15, it["n"], color)
        tx = x + 48
        _fit(d, it["title"], F2("sans_b", 23), w - 48, "step title")
        text(d, (tx, y), it["title"], F2("sans_b", 23))
        if it.get("seal"):
            sw = text_w(d, it["seal"], F2("sans_b", 17)) + 22
            _seal(d, x + w - sw, y + 15, it["seal"], color)
        ly = y + 34
        for ln in it.get("lines", []):
            _fit(d, ln, F2("sans", 20), w - 48, f"step {it['title']}")
            text(d, (tx, ly), ln, F2("sans", 20), fill=DARKGRAY)
            ly += 27
        if it.get("id"):
            anchors[it["id"]] = (x + 17, y + 15)
    elif t == "node":
        cx, cy = it["x"], y0 + it["y"]
        r = it.get("r", 32)
        if it.get("result"):
            answers.append((cx, cy, color,
                            YELLOW if color == INK else WHITE, r))
        else:
            d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=WHITE,
                      outline=color, width=3 * S)
            icon(d, it["icon"], cx, cy, color)
        lab_y = cy - r - 54 if it.get("label_above") else cy + r + 8
        text(d, (cx, lab_y), it["label"], F2("sans_b", 22), anchor="ma",
             spacing=2)
        ly = lab_y + 30 * (it["label"].count("\n") + 1)
        for ln in it.get("sub", []):
            text(d, (cx, ly), ln, F2("sans", 19), fill=DARKGRAY,
                 anchor="ma")
            ly += 25
        if it.get("seal"):
            sw = text_w(d, it["seal"], F2("sans_b", 17)) + 22
            _seal(d, cx - sw / 2, cy - r - 18, it["seal"], color)
        if it.get("id"):
            anchors[it["id"]] = (cx, cy)
    elif t == "list":
        x, y, w = it["x"], y0 + it["y"], it["w"]
        if it.get("title"):
            text(d, (x, y), it["title"], F2("sans_b", 22), fill=color)
            y += 34
        for ln in it["lines"]:
            d.rectangle(box(x, y + 8, x + 10, y + 18), fill=color)
            _fit(d, ln, F2("sans", 20), w - 24, "list")
            text(d, (x + 22, y), ln, F2("sans", 20), fill=DARKGRAY)
            y += 28
        if it.get("id"):
            anchors[it["id"]] = (x, y0 + it["y"])
    elif t == "chips":
        x, y = it["x"], y0 + it["y"]
        if it.get("title"):
            text(d, (x, y), it["title"], F2("sans_b", 19), fill=color)
            y += 32
        cx = x
        for name, note in it["items"]:
            f = F2("sans_b", 19)
            w = max(text_w(d, name, f),
                    text_w(d, note, F2("sans", 17)) if note else 0) + 28
            if cx + w > W - 80:
                cx = x
                y += 72
            d.rounded_rectangle(box(cx, y, cx + w, y + 60), radius=12 * S,
                                fill=WHITE, outline=BORDER, width=2 * S)
            text(d, (cx + w / 2, y + 7), name, f, anchor="ma")
            if note:
                text(d, (cx + w / 2, y + 33), note, F2("sans", 17),
                     fill=GRAY, anchor="ma")
            cx += w + 16
        if it.get("id"):
            anchors[it["id"]] = (x, y0 + it["y"])
    elif t == "barrier":
        x, y, hh = it["x"], y0 + it["y"], it["h"]
        for yy in range(y, y + hh, 26):
            d.line(box(x, yy, x, min(yy + 15, y + hh)), fill=MAGENTA,
                   width=5 * S)
        _seal(d, x - (text_w(d, it["label"], F2("sans_b", 17)) + 22) / 2,
              y - 6, it["label"], MAGENTA)
        if it.get("id"):
            anchors[it["id"]] = (x, y + hh // 2)
    elif t == "lanelabel":
        text(d, (it["x"], y0 + it["y"]), it["s"], F2("sans_b", 20),
             fill=color, anchor="ma")
        if it.get("sub"):
            text(d, (it["x"], y0 + it["y"] + 27), it["sub"],
                 F2("sans", 17), fill=GRAY, anchor="ma")
    elif t == "note":
        text(d, (it["x"], y0 + it["y"]), it["s"],
             F2("sans_i", it.get("size", 20)), fill=GRAY,
             anchor=it.get("anchor", "la"))


def _resolve(anchors, pts):
    out = []
    for p in pts:
        if isinstance(p[0], str):
            ax, ay = anchors[p[0]]
            out.append((ax + p[1], ay + p[2]))
        else:
            out.append(p)
    return out


def render_flow_gif(spec, filename):
    static, answers, anchors = build_flow_static(spec)
    conns = []
    for link in spec.get("links", []):
        c = dict(link)
        c["pts"] = _resolve(anchors, link["pts"])
        conns.append(c)
    pills = [(x, y, s, col) for x, y, s, col in spec.get("pills", [])]
    junctions = [_resolve(anchors, [j[:1] + j[1:3] if isinstance(j[0], str)
                                    else j[:2]])[0] + (j[-1],)
                 for j in spec.get("junctions", [])]
    h = spec["h"]
    pal = static.resize((W, h), Image.LANCZOS).quantize(colors=256)
    frames = []
    n = spec.get("frames", 60)
    for fr in range(n):
        img = static.copy()
        d = ImageDraw.Draw(img, "RGBA")
        phase = (fr / n) * 19 * 3
        for c in conns:
            draw_connector(d, c, phase, frame=fr)
        arrowheads(d, conns)
        draw_annotations(d, {"pills": pills, "junctions": junctions})
        t = (fr % 30) / 30
        for cx, cy, fill_c, icon_c, r in answers:
            rr = r + 5 + t * 18
            d.ellipse(box(cx - rr, cy - rr, cx + rr, cy + rr),
                      outline=fill_c + (int(190 * (1 - t)),), width=3 * S)
            d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=fill_c)
            icon(d, "answer", cx, cy - 1, icon_c)
            answer_check(d, cx, cy - 3, fill_c)
        frames.append(img.resize((W, h), Image.LANCZOS)
                      .quantize(palette=pal, dither=Image.NONE))
    path = os.path.join(OUT, filename)
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=50, loop=0, optimize=True, disposal=1)
    print(filename, f"{W}x{h}", os.path.getsize(path) // 1024, "KB")


def L(pts, color=INK, window=None, arrow=True, packet=True, style="dash"):
    return {"pts": pts, "color": color, "window": window, "arrow": arrow,
            "packet": packet, "style": style}


# ---- blocos reutilizáveis de conteúdo (fidelidade: ver auditoria) ----

def step(n, title, lines, x, y, w, seal=None, sid=None):
    return {"t": "step", "n": n, "title": title, "lines": lines,
            "x": x, "y": y, "w": w, "seal": seal, "id": sid}


def nd(icon_, label, x, y, sub=None, sid=None, result=False, seal=None,
       color=None):
    it = {"t": "node", "icon": icon_, "label": label, "x": x, "y": y,
          "sub": sub or [], "id": sid, "result": result, "seal": seal}
    if color:
        it["color"] = color
    return it


def exec_panel(prefix, orch_title, orch_lines, gate2_note=None,
               extra_items=None, h=420):
    """Painel de execução fiel: orquestração + gates sequenciais +
    desfechos. Varia por caminho nas linhas de orquestração."""
    items = [
        step(1, orch_title, orch_lines, 84, 18, 912, sid=f"{prefix}-orch"),
        nd("chip", "Executor", 190, 196,
           ["agente seu ou Default", "task + ADRs + testes"],
           sid=f"{prefix}-exec", color=MAGENTA),
        nd("shield", "Gate 1 · QA", 450, 196,
           ["critérios e escopo", "executa a suíte"],
           sid=f"{prefix}-g1", color=MAGENTA),
        nd("scale", "Gate 2 · Staff", 710, 196,
           ["arquitetura e ADRs", gate2_note or "segurança profunda"],
           sid=f"{prefix}-g2", color=MAGENTA),
        nd("doc", "git add", 920, 196,
           ["sem commit", "status + relatório"],
           sid=f"{prefix}-done", result=True, color=MAGENTA),
        nd("reset", "Loop de\ncorreção", 190, 330 - 58, [], sid=f"{prefix}-loop",
           color=MAGENTA),
    ]
    # fileira de desfechos mais baixa fica em painel próprio nos detalhes;
    # aqui loop/débito/bloqueio entram como lista sob os gates
    items = items[:-1] + [
        {"t": "list", "x": 84, "y": 356, "w": 440, "color": MAGENTA,
         "lines": ["reprovou: loop até 3 tentativas",
                   "só baixo: débito anotado no run-report"]},
        {"t": "list", "x": 556, "y": 356, "w": 440, "color": MAGENTA,
         "lines": ["3 reprovações: Bloqueado, escala para você",
                   "gates da task podem ser [qa] ou none"]},
    ] + (extra_items or [])
    links = [
        L([(f"{prefix}-exec", 36, 0), (f"{prefix}-g1", -42, 0)],
          MAGENTA_SOFT, window=(20, 10)),
        L([(f"{prefix}-g1", 36, 0), (f"{prefix}-g2", -42, 0)],
          MAGENTA_SOFT, window=(30, 10)),
        L([(f"{prefix}-g2", 36, 0), (f"{prefix}-done", -42, 0)],
          MAGENTA_SOFT, window=(40, 10)),
        # reprovação dos dois gates desce para a lista de desfechos
        L([(f"{prefix}-g2", 0, 36), (f"{prefix}-g2", 0, 134),
           (f"{prefix}-exec", -84, 164), (f"{prefix}-exec", -84, 0),
           (f"{prefix}-exec", -42, 0)], MAGENTA_SOFT, window=(46, 14)),
    ]
    return {"name": "Execução", "full": "orquestrador delega, gates validam",
            "note": "por task · loop até 3 tentativas", "color": MAGENTA,
            "h": h, "items": items}, links


FLOW_GIFS = {}

# ============================ VISÃO GERAL ============================
FLOW_GIFS["fluxograma-visao-geral.gif"] = {
    "kicker": "* SPEC-DRIVEN DEVELOPMENT COM IA",
    "title": ("AgentSpec", "em", "fluxo"),
    "subtitle": ("Da conversa direta ao caminho certo, ",
                 "com gates por task", "."),
    "h": 2120,
    "panels": [
        # Entrada: a conversa direta é o ponto de partida e também um
        # desfecho legítimo; só vira refinamento se crescer/vaga/indeciso.
        {"name": "Comece conversando", "full": "direto com a IA",
         "note": "sem comando, sem artefato", "color": INK, "h": 272,
         "items": [
             nd("answer", "Conversa\ndireta", 180, 88,
                ["aprender, explorar, debug", "decisão curta"],
                sid="ov-conv"),
             step(1, "Resolveu na conversa",
                  ["sem artefato, sem gates",
                   "a qualidade é sua"], 400, 18, 596,
                  seal="fim legítimo"),
             step(2, "Cresceu, vaga ou indeciso",
                  ["vai gerar código commitado ou rastreio",
                   "invoca o refinamento c/ o aprendido"],
                  400, 140, 596, seal="transição", sid="ov-grow"),
         ]},
        # Refinamento: conversa guiada você + IA; mede a complexidade
        # emergente e recomenda o caminho mais leve, sem iniciar sozinho.
        {"name": "Refinamento guiado",
         "full": "você + IA no discovery",
         "color": INK, "h": 400,
         "items": [
             step(1, "Ancoragem no projeto",
                  ["lê CLAUDE.md, README e rules",
                   "varre specs e PRDs existentes"], 84, 18, 440),
             step(2, "Esqueleto de rumos",
                  ["3 a 5 ramos ortogonais",
                   "pausa: você valida os ramos"], 556, 18, 440,
                  seal="você valida"),
             step(3, "Tree of Thought",
                  ["IA propõe 2 a 3 direções por ramo",
                   "exemplo concreto, e pergunta"], 84, 128, 440),
             step(4, "Convergência juntos",
                  ["escolhido, podado ou adiado",
                   "fato × hipótese × dúvida"], 556, 128, 440),
             step(5, "Mede a complexidade, recomenda o mais leve",
                  ["amplitude · personas · novidade · decisão transversal",
                   "salva pre-refinement.md e mostra o comando exato"],
                  84, 238, 912, seal="você decide"),
             {"t": "note", "x": 540, "y": 362,
              "s": "explica por que não o vizinho · não inicia sozinho · override respeitado",
              "anchor": "ma"},
         ]},
        # Escolha: barramento OU só entre os 3 caminhos de framework.
        {"name": "Escolha", "full": "1 dos 3 caminhos · OU",
         "note": "override registrado", "color": INK, "h": 284,
         "items": [
             nd("bolt", "TaskCard", 235, 128,
                ["1 task pontual", "11 seções, aceite",
                 "CRUD: Fast-Path"], sid="ov-tc"),
             nd("layers", "miniSpec", 555, 128,
                ["2 a 3 rumos", "intent, scope, tasks",
                 "sem decisão nova"], sid="ov-ms"),
             nd("book", "SDD", 875, 128,
                ["4+ rumos/greenfield", "PRD, tech spec, tasks",
                 "decisão nova"], sid="ov-sdd"),
         ]},
        {"name": "Especificação e execução",
         "full": "aprovação onde o caminho pede", "color": MAGENTA,
         "h": 368,
         "items": [
             step(1, "Especificar primeiro",
                  ["artefatos e testes delegados ao QA",
                   "miniSpec/SDD aprovam; TaskCard direto"],
                  84, 18, 440, seal="por caminho"),
             step(2, "Executar por task",
                  ["orquestrador delega ao executor da stack",
                   "fases, deps e lote só seguro"],
                  556, 18, 440),
             nd("shield", "Gate 1 · QA", 300, 196,
                ["critérios, escopo", "executa a suíte"], sid="ov-g1",
                color=MAGENTA),
             nd("scale", "Gate 2 · Staff", 580, 196,
                ["arquitetura, ADRs", "segurança profunda"], sid="ov-g2",
                color=MAGENTA),
             nd("doc", "git add", 860, 196,
                ["sem commit", "status + relatório"], sid="ov-done",
                result=True, color=MAGENTA),
             {"t": "note", "x": 540, "y": 330,
              "s": "reprovou: loop até 3 tentativas · só baixo vira débito · bloqueou: escala para você",
              "anchor": "ma"},
         ]},
    ],
    # Geometria absoluta (painéis: 310-582, 658-1058, 1134-1418,
    # 1494-1862). Pacote em fases: conversa resolve ou transiciona,
    # refinamento recomenda, barramento OU uma ramificação por vez,
    # gates aprovando no fim do ciclo.
    "links": [
        # conversa -> resolveu aqui (desfecho sem gates)
        L([(180, 358), (180, 343), (392, 343)], INK, window=(0, 8)),
        # conversa -> cresceu/vaga/indeciso (transição)
        L([(216, 420), (310, 420), (310, 465), (392, 465)], INK,
          window=(8, 10)),
        # transição -> refinamento guiado
        L([(845, 586), (845, 650)], INK, window=(18, 8)),
        # refinamento -> escolha (recomendação, usuário decide)
        L([(555, 1062), (555, 1126)], INK, window=(26, 8)),
        # barramento OU para os 3 caminhos, uma ramificação por vez
        L([(555, 1138), (555, 1174), (235, 1174), (235, 1222)], INK,
          window=(34, 6)),
        L([(555, 1138), (555, 1174), (555, 1222)], INK, window=(40, 6)),
        L([(555, 1138), (555, 1174), (875, 1174), (875, 1222)], INK,
          window=(46, 6)),
        L([("ov-g1", 36, 0), ("ov-g2", -42, 0)], MAGENTA_SOFT,
          window=(52, 5)),
        L([("ov-g2", 36, 0), ("ov-done", -42, 0)], MAGENTA_SOFT,
          window=(57, 5)),
    ],
    "junctions": [(555, 1174, INK)],
    "pills": [
        (845, 618, "/agent-spec-pre-refinement", INK),
        (555, 1174, "você escolhe 1 · OU", INK),
    ],
    "cards": [
        ("Sem refinamento quando", INK, YELLOW,
         ["ideia cristalina: direto no caminho",
          "spike óbvio: fica na conversa"]),
        ("Decisão transversal nova?", MAGENTA, MAGENTA,
         ["ADR recomendada antes",
          "recomendação sugere, não bloqueia"]),
    ],
    "card_h": 150,
    "footer": "Dúvidas sobre o framework? Pergunte ao /agent-spec-guide",
}


# ============================ RESUMOS ============================
# Topologias distintas por caminho (uso real, ver auditoria §9):
# TaskCard = trilha única estreita de 1 card; miniSpec = aprovações em
# sequência + raias de tasks sem barreira; SDD = pipeline produto +
# arquitetura + barreira visual entre QAs e Tech Reviews.

def _lane(prefix, y, label, off=0, barrier_x=None, win=20):
    """Raia de uma task: executor -> QA -> Staff -> git add.
    off desloca a raia (miniSpec: ritmos diferentes, sem barreira)."""
    xs = [300 + off, 510 + off, 720 + off, 920]
    if barrier_x:
        xs = [250, 470, 750, 940]
    items = [
        {"t": "lanelabel", "x": 150, "y": y - 24, "s": label},
        nd("chip", "", xs[0], y, [], sid=f"{prefix}-e", color=MAGENTA, ),
        nd("shield", "", xs[1], y, [], sid=f"{prefix}-q", color=MAGENTA),
        nd("scale", "", xs[2], y, [], sid=f"{prefix}-s", color=MAGENTA),
        nd("doc", "", xs[3], y, [], sid=f"{prefix}-d", result=True,
           color=MAGENTA),
    ]
    for it in items[1:]:
        it["r"] = 27
    links = [
        L([(f"{prefix}-e", 30, 0), (f"{prefix}-q", -34, 0)],
          MAGENTA_SOFT, window=(win, 8)),
        L([(f"{prefix}-q", 30, 0), (f"{prefix}-s", -34, 0)],
          MAGENTA_SOFT, window=(win + 12, 8)),
        L([(f"{prefix}-s", 30, 0), (f"{prefix}-d", -34, 0)],
          MAGENTA_SOFT, window=(win + 24, 8)),
    ]
    return items, links


def _lane_heads(y, barrier=False):
    xs = [250, 470, 750, 940] if barrier else [300, 510, 720, 920]
    labels = ["Executor", "Gate 1 · QA", "Gate 2 · Staff", "git add"]
    subs = ["agente seu", "executa a suíte", "arquitetura/ADRs",
            "sem commit"]
    items = []
    for x, lab, sub in zip(xs, labels, subs):
        items.append({"t": "lanelabel", "x": x, "y": y, "s": lab,
                      "sub": sub})
    return items


def _outcomes(y, left, right):
    return [
        {"t": "list", "x": 84, "y": y, "w": 440, "color": MAGENTA,
         "lines": left},
        {"t": "list", "x": 556, "y": y, "w": 440, "color": MAGENTA,
         "lines": right},
    ]


# ---- Resumo TaskCard: trilha única estreita, 1 card do início ao fim
FLOW_GIFS["fluxograma-taskcard.gif"] = {
    "kicker": "* CAMINHO LEVE DO AGENTSPEC",
    "title": ("TaskCard", "em", "1 task"),
    "subtitle": ("Um card só, do pedido ao git add, ",
                 "sem aprovação prévia", "."),
    "h": 1720,
    "panels": [
        {"name": "Trilha do card", "full": "discovery opcional", "color": INK,
         "x": 230, "w": 620, "h": 560,
         "items": [
             step(1, "Frente e modo",
                  ["web, mobile ou backend, perguntado",
                   "Standard ou CRUD Fast-Path"], 280, 16, 520),
             step(2, "Análise do projeto",
                  ["regras, codebase, reuso",
                   "inventário de ADRs aplicáveis"], 280, 116, 520),
             step(3, "Perguntas, 1 a 1",
                  ["só as lacunas do pedido",
                   "anti-agregação: quebrar se grande?"],
                  280, 216, 520, seal="você responde"),
             step(4, "Heurística model/risk/gates",
                  ["na §1; você pode editar",
                   "dúvida nos gates: os dois rodam"], 280, 316, 520),
             step(5, "11 seções + §10 do QA",
                  ["aceite §9, guardrails, checklist",
                   "testes delegados ao QA Generator"],
                  280, 416, 520, seal="sem aprovação"),
             {"t": "note", "x": 540, "y": 522,
              "s": "artefato: tasks/task-01-slug.md · task_plan só se 2+ cards",
              "anchor": "ma"},
         ]},
        {"name": "Execução do card", "full": "1 por vez, nunca paraleliza",
         "color": MAGENTA, "x": 230, "w": 620, "h": 500,
         "items": [
             step(1, "Executor + aceite §9",
                  ["agente seu ou Default",
                   "aceite conferido antes dos gates"],
                  280, 16, 520, sid="tc-exec"),
             step(2, "Gate 1 · QA",
                  ["critérios, escopo, robustez",
                   "executa a suíte de testes"], 280, 116, 520,
                  sid="tc-g1"),
             step(3, "Gate 2 · Staff Review",
                  ["arquitetura, padrões, ADRs",
                   "só se o QA aprovar"], 280, 216, 520, sid="tc-g2"),
             step(4, "git add, sem commit",
                  ["status + relatório atualizados",
                   "próxima card = nova invocação"], 280, 316, 520,
                  sid="tc-done"),
             {"t": "note", "x": 540, "y": 424,
              "s": "reprovou: loop até 3 tentativas · só baixo vira débito",
              "anchor": "ma"},
             {"t": "note", "x": 540, "y": 456,
              "s": "3 reprovações: Bloqueado, escala para você",
              "anchor": "ma"},
         ]},
    ],
    "links": [
        L([("tc-exec", 0, 60), ("tc-g1", 0, -6)], MAGENTA_SOFT,
          window=(16, 8)),
        L([("tc-g1", 0, 60), ("tc-g2", 0, -6)], MAGENTA_SOFT,
          window=(26, 8)),
        L([("tc-g2", 0, 60), ("tc-done", 0, -6)], MAGENTA_SOFT,
          window=(36, 8)),
        # Fast-Path: desvio lateral que pula o Gate 2
        L([(812, 1088), (880, 1088), (880, 1288), (812, 1288)],
          MAGENTA_SOFT, window=(46, 10)),
    ],
    "pills": [(880, 1188, "Fast-Path: só QA", MAGENTA)],
    "cards": [
        ("Standard", INK, YELLOW,
         ["11 seções completas",
          "decompõe em N cards se exigir"]),
        ("CRUD Fast-Path", MAGENTA, MAGENTA,
         ["2 perguntas, template enxuto",
          "1 card do CRUD, gates só QA"]),
    ],
    "card_h": 150,
    "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
}

# ---- Resumo miniSpec: aprovações em sequência + raias sem barreira
_ms_items, _ms_links = [], []
for i, (lab, off, win) in enumerate(
        [("Task A", 0, 18), ("Task B", 70, 24), ("Task C", -40, 30)]):
    it, lk = _lane(f"ms{i}", 150 + i * 92, lab, off=off, win=win)
    _ms_items += it
    _ms_links += lk
FLOW_GIFS["fluxograma-minispec.gif"] = {
    "kicker": "* CAMINHO INTERMEDIÁRIO DO AGENTSPEC",
    "title": ("miniSpec", "em", "2 a 3 rumos"),
    "subtitle": ("Intent, scope e tasks aprovados ",
                 "etapa a etapa", "."),
    "h": 1680,
    "panels": [
        {"name": "Aprovações", "full": "você aprova cada etapa",
         "note": "salva antes de aprovar", "color": INK, "h": 400,
         "items": [
             nd("doc", "Intent", 200, 120,
                ["o quê e por quê", "5 perguntas, zero técnico"],
                sid="ms-intent", seal="você aprova"),
             nd("layers", "Tech\nalignment", 420, 120,
                ["você invoca", "entre intent e scope"],
                sid="ms-align", seal="opcional"),
             nd("doc", "Scope", 640, 120,
                ["o como, na variante", "incluído, fora, arquivos"],
                sid="ms-scope", seal="você aprova"),
             nd("layers", "Tasks", 880, 120,
                ["atômicas, com fases", "§5 testes por camada"],
                sid="ms-tasks", seal="você aprova"),
             {"t": "note", "x": 540, "y": 268,
              "s": "ADRs: conformidade literal · candidato sinalizado, nunca criado",
              "anchor": "ma"},
             {"t": "chips", "x": 150, "y": 300,
              "items": [("intent.md", ""), ("scope.md", ""),
                        ("task_plan.md", "índice"), ("tasks/Tn.md", ""),
                        ("_run/minispec_state.yaml", "estado")]},
         ]},
        {"name": "Execução em raias", "full": "sem barreira entre tasks",
         "note": "lote paralelo seguro, máx. 4", "color": MAGENTA,
         "h": 500,
         "items": _lane_heads(18) + _ms_items + _outcomes(
             436,
             ["cada task no seu ritmo: Staff após o seu QA",
              "reprovou: loop até 3 tentativas"],
             ["só baixo vira débito no run-report",
              "Bloqueado escala para você"])},
    ],
    "links": [
        L([("ms-intent", 42, 0), ("ms-align", -42, 0)], INK,
          window=(0, 7)),
        L([("ms-align", 42, 0), ("ms-scope", -42, 0)], INK,
          window=(7, 7)),
        L([("ms-scope", 42, 0), ("ms-tasks", -42, 0)], INK,
          window=(14, 7)),
    ] + _ms_links,
    "cards": [
        ("Use miniSpec quando", INK, YELLOW,
         ["incremento em módulo existente",
          "sem decisão transversal nova"]),
        ("Suba para SDD quando", MAGENTA, MAGENTA,
         ["4+ rumos ou multi-persona",
          "greenfield ou ADR nova"]),
    ],
    "card_h": 150,
    "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
}

# ---- Resumo SDD: produto + arquitetura, barreira entre QA e Staff
_sdd_items, _sdd_links = [], []
for i, lab in enumerate(["Task A", "Task B", "Task C"]):
    it, lk = _lane(f"sdd{i}", 150 + i * 92, lab, barrier_x=610,
                   win=18 + i * 3)
    _sdd_items += it
    _sdd_links += lk
FLOW_GIFS["fluxograma-sdd.gif"] = {
    "kicker": "* CAMINHO COMPLETO DO AGENTSPEC",
    "title": ("SDD", "com", "PRD"),
    "subtitle": ("Produto e arquitetura aprovados ",
                 "antes das tasks", "."),
    "h": 1680,
    "panels": [
        {"name": "Produto + arquitetura",
         "full": "prd, tech spec e task plan",
         "note": "salva antes de aprovar", "color": INK, "h": 400,
         "items": [
             step(1, "PRD: o quê e por quê",
                  ["11 perguntas; histórias e critérios",
                   "US sem critério bloqueia salvar"],
                  84, 16, 440, seal="você aprova", sid="sdd-prd"),
             step(2, "Tech alignment opcional",
                  ["perguntado após aprovar o PRD",
                   "soluções com alternativas"], 556, 16, 440,
                  seal="opcional"),
             step(3, "Tech Spec: o como",
                  ["variante web, mobile ou backend",
                   "arquitetura, contratos, arquivos"],
                  84, 126, 440, seal="você aprova", sid="sdd-ts"),
             step(4, "Estratégia de Testes + ADR",
                  ["CTs delegados ao QA Generator",
                   "candidatos a ADR só sinalizados"], 556, 126, 440),
             step(5, "Task Plan em fases validadas",
                  ["§6 redistribui os CTs por task",
                   "você aprova a distribuição"], 84, 236, 912,
                  seal="você aprova", sid="sdd-plan"),
             {"t": "chips", "x": 150, "y": 336,
              "items": [("prd.md", ""), ("tech_spec.md", ""),
                        ("task_plan.md", "índice"), ("tasks/Tn.md", ""),
                        ("_run/sdd_state.yaml", "estado")]},
         ]},
        {"name": "Execução com barreira",
         "full": "todos os QAs antes dos Tech Reviews", "color": MAGENTA,
         "h": 500,
         "items": _lane_heads(18, barrier=True) + _sdd_items + [
             {"t": "barrier", "x": 610, "y": 96, "h": 300,
              "label": "barreira do lote"},
         ] + _outcomes(
             436,
             ["QA do lote inteiro primeiro, Staff depois",
              "reprovou: loop até 3 tentativas"],
             ["só baixo vira débito no run-report",
              "Bloqueado escala para você"])},
    ],
    "links": _sdd_links,
    "cards": [
        ("Use SDD quando", INK, YELLOW,
         ["4+ rumos ou multi-persona",
          "greenfield ou decisão nova"]),
        ("Desça de caminho quando", MAGENTA, MAGENTA,
         ["2 a 3 rumos: miniSpec",
          "task pontual fechada: TaskCard"]),
    ],
    "card_h": 150,
    "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
}


# ============================ DETALHES ============================
# Parte 1 = geração, parte 2 = execução. Nó de ligação repetido:
# "Pronto para executar" fecha a parte 1 e abre a parte 2. Cada caminho
# mantém sua topologia também nos detalhes.

def _link_node(sid, x=900, y=96):
    return nd("docplus", "Pronto para\nexecutar", x, y,
              [], sid=sid, result=True, color=INK)


def _detail_shell(kicker, title, subtitle, part, h, panels, links,
                  cards, footer, pills=None):
    return {"kicker": kicker, "part": part, "title": title,
            "subtitle": subtitle, "h": h, "panels": panels,
            "links": links, "cards": cards, "card_h": 150,
            "footer": footer, "pills": pills or []}


# ---- Detalhe TaskCard parte 1: trilha única com desvio anti-agregação
FLOW_GIFS["fluxograma-taskcard-detalhe-1-geracao.gif"] = _detail_shell(
    "* PIPELINE DO TASKCARD", ("TaskCard", "em", "detalhe"),
    ("Geração de um card, ", "sem aprovação prévia", "."),
    "parte 1 de 2 · geração", 1860,
    [
        {"name": "Entrada", "full": "direto ou via discovery opcional",
         "color": INK, "x": 230, "w": 620, "h": 210,
         "items": [
             step(1, "Pedido direto ou recomendado",
                  ["override registrado na §1",
                   "source: recommended/overridden/no_discovery"],
                  280, 16, 520),
             step(2, "Frente sempre perguntada",
                  ["web, mobile ou backend",
                   "modo: Standard ou CRUD Fast-Path"], 280, 116, 520),
         ]},
        {"name": "Trilha de geração", "full": "um card por vez",
         "color": INK, "x": 230, "w": 620, "h": 700,
         "items": [
             step(1, "Análise obrigatória do projeto",
                  ["regras, codebase, reuso, dependências",
                   "inventário de ADRs vira guardrail"], 280, 16, 520),
             step(2, "Perguntas, 1 a 1",
                  ["só lacunas; nunca inventa resposta",
                   "Fast-Path: 2 perguntas + pattern-exemplo"],
                  280, 116, 520, seal="você responde"),
             step(3, "Gate anti-agregação",
                  ["3+ contratos novos + handler com lógica?",
                   "pergunta: quebrar em base + handler?"],
                  280, 216, 520, seal="você decide", sid="tc1-anti"),
             step(4, "Heurística model/risk/gates",
                  ["auth/security/migrations sobem o rigor",
                   "dúvida nos gates: os dois rodam"], 280, 316, 520),
             step(5, "Salvar e versionar",
                  ["vN+1 ou sobrescrever: você escolhe",
                   "11 seções salvas sem aprovação"],
                  280, 416, 520, seal="sem aprovação"),
             step(6, "Seção 10 delegada ao QA",
                  ["QA Generator: JSON, 7 gates por CT",
                   "exceção: gates none vira N/A"], 280, 516, 520),
             {"t": "note", "x": 540, "y": 630,
              "s": "quebrou em N cards: task_plan obrigatório, sem paralelismo",
              "anchor": "ma"},
         ]},
        {"name": "Artefatos", "full": "o que fica em disco",
         "color": INK, "x": 230, "w": 620, "h": 196,
         "items": [
             {"t": "chips", "x": 270, "y": 18,
              "items": [("tasks/task-01-slug.md", "11 seções"),
                        ("_run/test-cases.json", "CTs")]},
             {"t": "chips", "x": 270, "y": 108,
              "items": [("task_plan.md", "se 2+ cards"),
                        ("sem state yaml", "status na card")]},
             _link_node("tc1-link", x=760, y=96),
         ]},
    ],
    [L([("tc1-link", -120, 0), ("tc1-link", -42, 0)], INK,
       window=(40, 15)),
     # desvio anti-agregação: sai da trilha e volta como N cards
     L([(812, 838), (892, 838), (892, 1038), (812, 1038)], INK,
       window=(20, 12))],
    [("Standard", INK, YELLOW,
      ["11 seções completas", "gates conforme a §1"]),
     ("CRUD Fast-Path", MAGENTA, MAGENTA,
      ["template enxuto, 1 card", "gates só QA"])],
    "Continua no próximo GIF: execução e gates",
    pills=[(892, 938, "quebra em N", INK)])

# ---- Detalhe miniSpec parte 1: escada de aprovações
FLOW_GIFS["fluxograma-minispec-detalhe-1-geracao.gif"] = _detail_shell(
    "* PIPELINE DO MINISPEC", ("miniSpec", "em", "detalhe"),
    ("Intent, scope e tasks ", "aprovados por você", "."),
    "parte 1 de 2 · geração", 1780,
    [
        {"name": "Entrada", "full": "direto ou via discovery opcional",
         "color": INK, "h": 196,
         "items": [
             step(1, "Direto ou via discovery",
                  ["recomendação lida; override registrado",
                   "source: recommended/overridden"], 84, 18, 440),
             step(2, "Glossário de domínio",
                  ["termos do projeto e da feature",
                   "conflito de termo vira pergunta"], 556, 18, 440),
             {"t": "note", "x": 540, "y": 150,
              "s": "arquivo salvo antes de apresentar; aprovação única no resumo",
              "anchor": "ma"},
         ]},
        {"name": "Escada de aprovações", "full": "cada degrau, seu sim", "color": INK,
         "h": 660,
         "items": [
             step(1, "Intent: 5 perguntas",
                  ["contexto, urgência, objetivo, restrições",
                   "zero técnico; state nasce após o sim"],
                  84, 16, 560, seal="você aprova"),
             step(2, "Tech alignment opcional",
                  ["você invoca entre intent e scope",
                   "scope marca completed ou skipped"],
                  300, 126, 560, seal="opcional"),
             step(3, "Scope na variante",
                  ["web, mobile ou backend: perguntado",
                   "incluído, fora, arquivos, aceite"],
                  84, 236, 560, seal="você aprova"),
             step(4, "ADRs e challenge opcional",
                  ["conformidade literal; conflito para",
                   "candidato sinalizado, nunca criado"],
                  300, 346, 560, seal="opcional"),
             step(5, "Tasks + testes §5 do QA",
                  ["decomposição atômica por fases",
                   "§5 consolidada por camada + qa_context"],
                  84, 456, 560, seal="você aprova"),
             {"t": "note", "x": 540, "y": 590,
              "s": "não aprovou scope/tasks: ajusta e repete, sem gravar state",
              "anchor": "ma"},
         ]},
        {"name": "Artefatos e estado", "full": "o que fica em disco",
         "color": INK, "h": 196,
         "items": [
             {"t": "chips", "x": 84, "y": 18, "title": "ARTEFATOS",
              "items": [("intent.md", ""), ("scope.md", ""),
                        ("tech-alignment.md", "opcional")]},
             {"t": "chips", "x": 84, "y": 118,
              "items": [("task_plan.md", "índice"), ("tasks/Tn.md", ""),
                        ("_run/minispec_state.yaml", "estado")]},
             _link_node("ms1-link"),
         ]},
    ],
    [L([("ms1-link", -120, 0), ("ms1-link", -42, 0)], INK,
       window=(40, 15))],
    [("Aprovação assimétrica", INK, YELLOW,
      ["scope/tasks: não = ajustar e repetir",
       "state só depois do seu sim"]),
     ("Variante nomeada", MAGENTA, MAGENTA,
      ["web, mobile ou backend",
       "template próprio por variante"])],
    "Continua no próximo GIF: execução e gates")

# ---- Detalhe SDD parte 1: duas trilhas que convergem
FLOW_GIFS["fluxograma-sdd-detalhe-1-geracao.gif"] = _detail_shell(
    "* PIPELINE DO SDD", ("SDD", "em", "detalhe"),
    ("PRD, tech spec e task plan ", "aprovados por você", "."),
    "parte 1 de 2 · geração", 2180,
    [
        {"name": "Entrada", "full": "direto ou via discovery opcional",
         "color": INK, "h": 196,
         "items": [
             step(1, "Direto ou via discovery",
                  ["recomendação lida; override registrado",
                   "source: recommended/overridden"], 84, 18, 440),
             step(2, "Glossário de domínio",
                  ["termos do projeto e da feature",
                   "conflito de termo vira pergunta"], 556, 18, 440),
             {"t": "note", "x": 540, "y": 150,
              "s": "arquivo salvo antes de apresentar; aprovação única no resumo",
              "anchor": "ma"},
         ]},
        {"name": "Produto", "full": "o quê e por quê",
         "color": INK, "x": 56, "w": 470, "h": 330,
         "items": [
             step(1, "PRD: 11 perguntas",
                  ["histórias, critérios, métricas",
                   "US sem critério bloqueia salvar"],
                  84, 16, 420, seal="você aprova"),
             step(2, "Tech alignment",
                  ["perguntado após aprovar o PRD",
                   "soluções com alternativas"],
                  84, 126, 420, seal="opcional"),
             {"t": "note", "x": 290, "y": 252,
              "s": "rastreabilidade história -> task -> teste",
              "anchor": "ma"},
         ]},
        {"name": "Arquitetura", "full": "o como",
         "color": MAGENTA, "x": 554, "w": 470, "h": 330,
         "items": [
             step(3, "Tech Spec na variante",
                  ["web, mobile ou backend",
                   "6 perguntas técnicas da variante"],
                  582, 16, 420, seal="você aprova"),
             step(4, "Estratégia de Testes + ADR",
                  ["CTs delegados ao QA Generator",
                   "candidatos a ADR só sinalizados"], 582, 126, 420),
             {"t": "note", "x": 790, "y": 252,
              "s": "regras > alignment > descoberta > proposta",
              "anchor": "ma"},
         ]},
        {"name": "Convergência", "full": "task plan em fases",
         "color": INK, "h": 250,
         "items": [
             step(5, "Fases macro validadas",
                  ["você valida antes de destrinchar",
                   "decomposição atômica por fase"],
                  84, 16, 440, seal="você aprova"),
             step(6, "Testes §6 nas tasks",
                  ["CTs redistribuídos sem reinvocar",
                   "você aprova a distribuição"],
                  556, 16, 440, seal="você aprova"),
             {"t": "note", "x": 540, "y": 150,
              "s": "1 CT em no máximo 1 task · challenge opcional antes do plano",
              "anchor": "ma"},
             {"t": "note", "x": 540, "y": 190,
              "s": "artefatos: prd.md · tech_spec.md · task_plan.md · tasks/ · _run/sdd_state.yaml",
              "anchor": "ma"},
         ]},
        {"name": "Pronto", "full": "artefatos em disco",
         "color": INK, "h": 160,
         "items": [_link_node("sdd1-link", x=540, y=80)]},
    ],
    [L([("sdd1-link", -120, 0), ("sdd1-link", -42, 0)], INK,
       window=(40, 15))],
    [("ADR sem automatismo", INK, YELLOW,
      ["5 critérios p/ virar ADR",
       "criação manual, você invoca"]),
     ("Rastreabilidade", MAGENTA, MAGENTA,
      ["história, task e teste",
       "critério órfão não passa"])],
    "Continua no próximo GIF: execução e gates")

# ---- Detalhes parte 2
def _prep_panel(prep):
    return {"name": "Preparação", "full": "continuação da parte 1",
            "color": INK, "h": 300,
            "items": [nd("docplus", "Pronto para\nexecutar", 180, 96,
                         ["veio da parte 1"], sid="link",
                         result=True, color=INK)] + prep}


def _outcomes_panel(closing):
    return {"name": "Desfechos", "full": "débito, bloqueio e conclusão",
            "color": MAGENTA, "h": 300,
            "items": [
                step(1, "Débito baixo anotado",
                     ["§2 do _run/run-report.md",
                      "cleanup manual: debt-resolution"], 84, 18, 440),
                step(2, "Cleanup de débitos",
                     ["você seleciona os débitos",
                      "v{N+1}-debits, gates só QA"],
                     556, 18, 440, seal="você seleciona"),
                step(3, "Bloqueio: 3 tentativas",
                     ["Status: Bloqueado, dependentes param",
                      "escala para você decidir"],
                     84, 128, 440, seal="bloqueia"),
                step(4, "Conclusão", closing, 556, 128, 440),
                {"t": "note", "x": 540, "y": 248,
                 "s": "telemetria em _run/workflow-report.md · relatório = snapshot",
                 "anchor": "ma"},
            ]}


_GATE_LISTS = [
    {"t": "list", "x": 84, "y": 400, "w": 440, "color": MAGENTA,
     "title": "Vereditos",
     "lines": ["QA: aprovado, observações, rejeitado",
               "Gate 2: + PARCIAL · PULADO se QA reprovou",
               "só baixo passa; médio bloqueia"]},
    {"t": "list", "x": 556, "y": 400, "w": 440, "color": MAGENTA,
     "title": "Loop de correção",
     "lines": ["3 tentativas no total, contador único",
               "retry escala p/ opus[xhigh] se grave",
               "code-review puro pula o re-QA"]},
]

# TaskCard parte 2: jornada vertical de 1 card + desvio Fast-Path
FLOW_GIFS["fluxograma-taskcard-detalhe-2-execucao.gif"] = _detail_shell(
    "* PIPELINE DO TASKCARD", ("TaskCard", "em", "detalhe"),
    ("Execução 1 por vez, ", "gates sequenciais", "."),
    "parte 2 de 2 · execução", 2000,
    [
        _prep_panel([
            step(1, "Executor resolvido",
                 ["argumento ou descoberta",
                  "agente seu ou Default"], 330, 18, 330),
            step(2, "Deps da card",
                 ["não concluída: você decide",
                  "prosseguir ou abortar"], 692, 18, 330,
                 seal="você decide"),
            step(3, "Aceite §9 pré-gates",
                 ["conferido contra o sumário",
                  "relançar conta como tentativa"], 330, 140, 330),
            step(4, "Contexto mínimo",
                 ["card, ADRs e testes §10",
                  "base_sha e sumário p/ gates"], 692, 140, 330),
        ]),
        {"name": "Jornada do card", "full": "sem paralelismo, nunca",
         "color": MAGENTA, "x": 230, "w": 620, "h": 640,
         "items": [
             step(1, "Executor implementa",
                  ["task + Iron Rules + ADRs",
                   "implementa os testes do §10"],
                  280, 16, 520, sid="tc2-exec"),
             step(2, "Gate 1 · QA",
                  ["escopo, critérios, robustez",
                   "executa a suíte; veredito por severidade"],
                  280, 116, 520, sid="tc2-g1"),
             step(3, "Gate 2 · Staff Review",
                  ["arquitetura, padrões, ADRs",
                   "segurança profunda; só após QA aprovar"],
                  280, 216, 520, sid="tc2-g2"),
             step(4, "git add, sem commit",
                  ["Status: Concluído na card",
                   "snapshot regenerado a cada card"],
                  280, 316, 520, sid="tc2-done"),
             {"t": "list", "x": 280, "y": 430, "w": 520,
              "color": MAGENTA, "title": "Vereditos e loop",
              "lines": ["só baixo passa; médio bloqueia",
                        "loop até 3 tentativas, contador único",
                        "Bloqueado: escala para você"]},
         ]},
        _outcomes_panel(["git add sem commit, Status Concluído",
                         "snapshot regenerado a cada card"]),
    ],
    [L([("link", 42, 0), ("link", 120, 0)], INK, window=(0, 12)),
     L([("tc2-exec", 0, 60), ("tc2-g1", 0, -6)], MAGENTA_SOFT,
       window=(16, 8)),
     L([("tc2-g1", 0, 60), ("tc2-g2", 0, -6)], MAGENTA_SOFT,
       window=(26, 8)),
     L([("tc2-g2", 0, 60), ("tc2-done", 0, -6)], MAGENTA_SOFT,
       window=(36, 8)),
     L([(812, 852), (892, 852), (892, 1052), (812, 1052)],
       MAGENTA_SOFT, window=(46, 10))],
    [("Gates da card", INK, YELLOW,
      ["[qa, tech_review] é o rigor cheio",
       "[qa] no Fast-Path; none só docs"]),
     ("Sem paralelismo", MAGENTA, MAGENTA,
      ["1 card por run, sempre",
       "próxima card é nova invocação"])],
    "Reprovou 3 vezes? Bloqueia e escala para você decidir",
    pills=[(892, 952, "Fast-Path: só QA", MAGENTA)])

# miniSpec parte 2: raias desencontradas, sem barreira
_ms2_items, _ms2_links = [], []
for i, (lab, off, win) in enumerate(
        [("Task A", 0, 16), ("Task B", 70, 22), ("Task C", -40, 28)]):
    it, lk = _lane(f"ms2{i}", 150 + i * 92, lab, off=off, win=win)
    _ms2_items += it
    _ms2_links += lk
FLOW_GIFS["fluxograma-minispec-detalhe-2-execucao.gif"] = _detail_shell(
    "* PIPELINE DO MINISPEC", ("miniSpec", "em", "detalhe"),
    ("Fases, DAG e lote seguro, ", "gates por task", "."),
    "parte 2 de 2 · execução", 1900,
    [
        _prep_panel([
            step(1, "Executor resolvido",
                 ["argumento ou descoberta",
                  "agente seu ou Default"], 330, 18, 330),
            step(2, "DAG reconciliado",
                 ["task_plan × §1 de cada task",
                  "divergência vira união"], 692, 18, 330),
            step(3, "Lote re-verificado",
                 ["máx. 4, paths disjuntos",
                  "sem prova: sequencial"], 330, 140, 330),
            step(4, "Sem barreira",
                 ["Tech Review após QA aprovar",
                  "stage sequencial por ID"], 692, 140, 330),
        ]),
        {"name": "Raias sem barreira",
         "full": "cada task atravessa no seu ritmo",
         "color": MAGENTA, "h": 560,
         "items": _lane_heads(18) + _ms2_items + _GATE_LISTS},
        _outcomes_panel(["git add sem commit, state atualizado",
                         "fim: critérios, build e testes"]),
    ],
    [L([("link", 42, 0), ("link", 120, 0)], INK, window=(0, 12))]
    + _ms2_links,
    [("Guards do lote", INK, YELLOW,
      ["alta contenção sai do lote",
       "suítes pesadas serializam o QA"]),
     ("Resume", MAGENTA, MAGENTA,
      ["interrompeu? retoma nos gates",
       "ou reexecuta do zero: você escolhe"])],
    "Reprovou 3 vezes? Bloqueia e escala para você decidir")
FLOW_GIFS["fluxograma-minispec-detalhe-2-execucao.gif"]["frames"] = 48

# SDD parte 2: raias alinhadas + barreira explícita
_sdd2_items, _sdd2_links = [], []
for i, lab in enumerate(["Task A", "Task B", "Task C"]):
    it, lk = _lane(f"sdd2{i}", 150 + i * 92, lab, barrier_x=610,
                   win=16 + i * 3)
    _sdd2_items += it
    _sdd2_links += lk
FLOW_GIFS["fluxograma-sdd-detalhe-2-execucao.gif"] = _detail_shell(
    "* PIPELINE DO SDD", ("SDD", "em", "detalhe"),
    ("Fases, DAG e barreira de gates, ", "por task", "."),
    "parte 2 de 2 · execução", 1900,
    [
        _prep_panel([
            step(1, "Executor resolvido",
                 ["argumento ou descoberta",
                  "agente seu ou Default"], 330, 18, 330),
            step(2, "DAG reconciliado",
                 ["task_plan × §1 de cada task",
                  "divergência vira união"], 692, 18, 330),
            step(3, "Lote re-verificado",
                 ["máx. 4, paths disjuntos",
                  "sem prova: sequencial"], 330, 140, 330),
            step(4, "Barreira de gates",
                 ["todos os QAs primeiro",
                  "depois os Tech Reviews"], 692, 140, 330),
        ]),
        {"name": "Raias com barreira",
         "full": "o lote espera na barreira",
         "note": "Staff só após todos os QAs", "color": MAGENTA,
         "h": 560,
         "items": _lane_heads(18, barrier=True) + _sdd2_items + [
             {"t": "barrier", "x": 610, "y": 96, "h": 300,
              "label": "barreira do lote"},
         ] + _GATE_LISTS},
        _outcomes_panel(["git add sem commit, state atualizado",
                         "fim: critérios, build e testes"]),
    ],
    [L([("link", 42, 0), ("link", 120, 0)], INK, window=(0, 12))]
    + _sdd2_links,
    [("Conformidade ADR", INK, YELLOW,
      ["Gate 2 confere ADRs aceitas",
       "contradição direta: no mínimo alto"]),
     ("Resume", MAGENTA, MAGENTA,
      ["interrompeu? retoma nos gates",
       "ou reexecuta do zero: você escolhe"])],
    "Reprovou 3 vezes? Bloqueia e escala para você decidir")



FLOW_GIFS["fluxograma-sdd-detalhe-2-execucao.gif"]["frames"] = 48

# Cartões dos 3 caminhos no README: exibidos lado a lado, cada um com
# ~32% da largura da página (~290px no desktop, ~130px no mobile).
# Por isso: fonte grande, no máximo 3 diferenciais curtos por cartão,
# artefatos em 2 linhas e chamada para a doc. Sem o esqueleto repetido
# especificar/executar/validar; o comum aos três fica na visão geral.
CARDS = {
    "caminho-taskcard.png": {
        "kicker": "* CAMINHO LEVE", "name": "TaskCard", "badge": "bolt",
        "scope": "1 task pontual",
        "blocks": [
            ("bolt", "Salva direto", INK,
             ["sem aprovação prévia",
              "11 seções · §10 de testes do QA"]),
            ("chip", "1 card por vez", INK,
             ["sem paralelismo, nunca"]),
            ("shield", "CRUD Fast-Path", MAGENTA,
             ["nesse modo, gates só QA"]),
        ],
        "artifacts": ["task-01-slug.md",
                      "task_plan.md só se 2+ cards"],
    },
    "caminho-minispec.png": {
        "kicker": "* CAMINHO INTERMEDIÁRIO", "name": "miniSpec",
        "badge": "layers", "scope": "2 a 3 rumos",
        "blocks": [
            ("layers", "Aprova etapa a etapa", INK,
             ["intent, scope e tasks",
              "tech alignment opcional, manual"]),
            ("chip", "Fases sem barreira", INK,
             ["lote paralelo seguro, máx. 4"]),
            ("book", "Sem decisão nova", MAGENTA,
             ["em módulo existente",
              "candidato a ADR só sinalizado"]),
        ],
        "artifacts": ["intent.md · scope.md",
                      "task_plan.md · tasks/"],
    },
    "caminho-sdd.png": {
        "kicker": "* CAMINHO COMPLETO", "name": "SDD", "badge": "book",
        "scope": "4+ rumos ou greenfield",
        "blocks": [
            ("book", "Produto + arquitetura", INK,
             ["PRD e Tech Spec aprovados",
              "estratégia de testes delegada"]),
            ("shield", "Barreira de gates", INK,
             ["todos os QAs primeiro",
              "depois os Tech Reviews"]),
            ("scale", "ADR se decisão nova", MAGENTA,
             ["criação manual, você invoca"]),
        ],
        "artifacts": ["prd.md · tech_spec.md",
                      "task_plan.md · tasks/"],
    },
}

CARD_H = 1320


def render_card(spec, filename):
    img = Image.new("RGB", (W * S, CARD_H * S), PAPER)
    d = ImageDraw.Draw(img)
    words = ["contexto", "agentes", "arquitetura", "testes", "software",
             "qualidade", "especificação", "processo", "produto", "código"]
    for i, y in enumerate(range(14, CARD_H, 36)):
        text(d, (-14, y), words[i % len(words)], F("sans", 17), fill=FAINT)
        text(d, (W - 42, y + 8), words[(i + 5) % len(words)], F("sans", 17), fill=FAINT)
    text(d, (W / 2, 44), spec["kicker"], F("sans_b", 30), fill=GRAY, anchor="ma")
    # faixa de título idêntica nos 3; fonte ajustada para preencher
    torn_strip(d, 220, 96, 860, 262, YELLOW, seed=3, amp=7)
    size = 150
    while size > 96 and text_w(d, spec["name"], F("serif_b", size)) > 560:
        size -= 4
    text(d, (W / 2, 186 - size * 0.45), spec["name"], F("serif_b", size),
         anchor="ma")
    # selo do caminho, posição fixa sobre o canto da faixa
    d.ellipse(box(860 - 46, 96 - 46, 860 + 46, 96 + 46), fill=WHITE,
              outline=MAGENTA, width=4 * S)
    icon(d, spec["badge"], 860, 96, MAGENTA)
    _fit(d, spec["scope"], F("serif_bi", 62), W - 140, "card scope")
    text(d, (W / 2, 284), spec["scope"], F("serif_bi", 62), fill=INK, anchor="ma")
    d.rectangle(box(W / 2 - 140, 368, W / 2 + 140, 377), fill=MAGENTA)

    d.rounded_rectangle(box(64, 404, W - 64, 966), radius=28 * S, fill=PANEL,
                        outline=BORDER, width=2 * S)
    for gx in range(104, W - 90, 44):
        for gy in range(436, 950, 44):
            d.ellipse(box(gx - 2, gy - 2, gx + 2, gy + 2), fill=DOTS)
    ys = [496, 670, 844]
    for i, (kind, title, color, lines) in enumerate(spec["blocks"]):
        cy = ys[i]
        d.ellipse(box(182 - 56, cy - 56, 182 + 56, cy + 56), fill=WHITE,
                  outline=color, width=4 * S)
        icon(d, kind, 182, cy, color)
        _fit(d, title, F("sans_b", 58), W - 64 - 282, "card block title")
        text(d, (282, cy - 62), title, F("sans_b", 58))
        ly = cy + 8
        for ln in lines:
            _fit(d, ln, F("sans", 40), W - 64 - 282, "card block line")
            text(d, (282, ly), ln, F("sans", 40), fill=GRAY)
            ly += 48

    d.rounded_rectangle(box(64, 990, W - 64, 1182), radius=22 * S, fill=WHITE,
                        outline=BORDER, width=2 * S)
    d.rectangle(box(92, 990, W - 92, 1000), fill=MAGENTA)
    text(d, (104, 1016), "Artefatos", F("serif_bi", 40), fill=MAGENTA)
    _fit(d, spec["artifacts"][0], F("sans_b", 46), W - 64 - 104, "card artifacts")
    text(d, (104, 1066), spec["artifacts"][0], F("sans_b", 46))
    _fit(d, spec["artifacts"][1], F("sans_b", 40), W - 64 - 104, "card artifacts")
    text(d, (104, 1126), spec["artifacts"][1], F("sans_b", 40), fill=GRAY)

    # chamada de ação: o cartão inteiro é o link para a doc no README
    d.rounded_rectangle(box(W / 2 - 350, 1204, W / 2 + 350, 1282),
                        radius=39 * S, fill=MAGENTA)
    text(d, (W / 2, 1222), "Toque para a doc completa",
         F("sans_b", 42), fill=WHITE, anchor="ma")
    path = os.path.join(OUT, filename)
    img.resize((W, CARD_H), Image.LANCZOS).save(path, optimize=True)
    print(filename, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    only = sys.argv[1:]
    for filename, spec in FLOW_GIFS.items():
        if not only or filename in only:
            render_flow_gif(spec, filename)
    for filename, spec in CARDS.items():
        if not only or filename in only:
            render_card(spec, filename)
