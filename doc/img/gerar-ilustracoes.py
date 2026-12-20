#!/usr/bin/env python3
"""Gera as ilustrações da documentação do AgentSpec.

Padrão visual: editorial limpo em papel (fundo off-white com textura de
jornal nas bordas, título serifado sobre faixas de papel recortado,
marca-texto amarelo, magenta como acento, painéis de papel claro com nós
circulares). Nos GIFs, a composição fica parada e só os conectores
tracejados fluem no sentido das setas, com um ponto "pacote" viajando e
halo pulsante nos nós de resultado.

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
            text(d, (82, y0 + ROW_LABEL_DY[r]), row["label"], F("sans_b", 17),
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
    return img, answers


def connectors(spec):
    """Lista de (pontos, cor) já recortados nas bordas dos nós."""
    out = []

    def link(a, b, via=None):
        ax, ay = node_xy(*a)
        bx, by = node_xy(*b)
        color = INK if a[0] == 0 else MAGENTA_SOFT
        if via == "down":
            pts = [(ax, ay + R_NODE + 4), (ax, by), (bx - R_NODE - 10, by)] \
                if ax != bx else [(ax, ay + R_NODE + 4), (bx, by - R_NODE - 10)]
        elif via == "up":
            pts = [(ax, ay - R_NODE - 4), (ax, by), (bx + R_NODE + 10, by)]
        elif ay == by:
            pts = [(ax + R_NODE + 4, ay), (bx - R_NODE - 10, by)]
        else:
            pts = [(ax, ay + R_NODE + 4), (ax, by), (bx - R_NODE - 10, by)]
        out.append((pts, color))

    for a, b, via in spec["links"]:
        link(a, b, via)
    return out


def dashed(d, pts, color, phase, pattern=19, dash=12):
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
                           fill=color, width=3 * S)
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


def arrowheads(d, conns):
    for pts, color in conns:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.65, -2.65):
            d.line([pt(x1, y1),
                    pt(x1 + 11 * math.cos(ang + da), y1 + 11 * math.sin(ang + da))],
                   fill=color, width=3 * S)


def render_gif(spec, filename):
    static, answers = build_static(spec)
    conns = connectors(spec)
    pal = static.resize((W, H), Image.LANCZOS).quantize(colors=256)
    frames = []
    n = 60
    for fr in range(n):
        img = static.copy()
        d = ImageDraw.Draw(img, "RGBA")
        phase = (fr / n) * 19 * 3
        for pts, color in conns:
            total, segs = dashed(d, pts, color, phase)
            px, py = point_at(segs, total, ((fr % 30) / 30) * total)
            d.ellipse(box(px - 5, py - 5, px + 5, py + 5), fill=color + (255,))
        arrowheads(d, conns)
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
    conns = connectors(spec)
    d = ImageDraw.Draw(static, "RGBA")
    for pts, color in conns:
        dashed(d, pts, color, 0)
    arrowheads(d, conns)
    for cx, cy, fill_c, icon_c in answers:
        node(d, cx, cy, None, fill_c, filled=fill_c, icon_color=icon_c)
    path = os.path.join(OUT, filename)
    static.resize((W, H), Image.LANCZOS).save(path, optimize=True)
    print(filename, os.path.getsize(path) // 1024, "KB")


EXEC_PANEL = {
    "name": "Execução", "full": "mesmo motor nos 3 caminhos",
    "note": "executor + 2 gates",
    "rows": [
        {"label": "EXECUÇÃO", "nodes": [("chip", "Executor\nda stack"),
                                        ("shield", "Gate 1\nQA Validator"),
                                        ("scale", "Gate 2\nStaff Review")]},
        {"label": "RESULTADO", "nodes": [("reset", "Loop de\ncorreção"),
                                         ("list", "Débito baixo\nanotado"),
                                         ("result", "Código\nconfiável")]},
    ],
}
EXEC_LINKS = [((1, 0, 0), (1, 0, 1), None), ((1, 0, 1), (1, 0, 2), None),
              ((1, 0, 2), (1, 1, 2), "down"), ((1, 0, 1), (1, 1, 0), "down"),
              ((1, 1, 0), (1, 1, 1), None), ((1, 1, 1), (1, 1, 2), None)]

DIAGRAMS = {
    "fluxograma-visao-geral.gif": {
        "kicker": "* SPEC-DRIVEN DEVELOPMENT COM IA",
        "title": ("AgentSpec", "em", "fluxo"),
        "subtitle": ("Especifique antes de codar, no tamanho certo da demanda.",
                     ("O caminho certo ", "para cada tamanho", " de demanda.")),
        "panels": [
            {"name": "Escolha", "full": "discovery antes do código",
             "note": "pre-refinement recomenda",
             "rows": [
                 {"label": "ENTRADA", "nodes": [("user", "Demanda\nambígua"),
                                                ("search", "Pré-\nrefinamento"),
                                                ("scale", "Strategy\nSelector")]},
                 {"label": "CAMINHOS", "nodes": [("bolt", "TaskCard\n1 task"),
                                                 ("layers", "miniSpec\n1 a 3 histórias"),
                                                 ("book", "SDD\nfeature complexa")]},
             ]},
            EXEC_PANEL,
        ],
        "links": [((0, 0, 0), (0, 0, 1), None), ((0, 0, 1), (0, 0, 2), None),
                  ((0, 0, 2), (0, 1, 0), "down"), ((0, 0, 2), (0, 1, 1), "down"),
                  ((0, 0, 2), (0, 1, 2), "down"),
] + EXEC_LINKS,
        "cards": [
            ("Pequena e fechada?", INK, YELLOW,
             ["TaskCard: 1 task, 1 artefato", "Bug, ajuste ou CRUD repetido"]),
            ("Média ou complexa?", MAGENTA, MAGENTA,
             ["miniSpec: 1 a 3 histórias", "SDD: decisão arquitetural nova"]),
        ],
        "footer": "Dúvidas sobre o framework? Pergunte ao /agent-spec-guide",
    },
    "fluxograma-taskcard.gif": {
        "kicker": "* CAMINHO LEVE DO AGENTSPEC",
        "title": ("TaskCard", "em", "1 task"),
        "subtitle": ("Uma entrega atômica, com escopo fechado e aceite objetivo.",
                     ("1 task, 1 artefato, ", "sem cerimônia", " a mais.")),
        "panels": [
            {"name": "Geração", "full": "taskcard-generate",
             "note": "11 seções, testes delegados",
             "rows": [
                 {"label": "ENTRADA", "nodes": [("user", "Pedido\npontual"),
                                                ("docplus", "Gerar\nTaskCard"),
                                                ("doc", "task-01-\nslug.md")]},
                 {"label": "TESTES", "nodes": [("spark", "QA Test\nGenerator"),
                                               ("list", "Seção 10\nde testes"),
                                               ("shield", "Critérios\nde aceite")]},
             ]},
            EXEC_PANEL,
        ],
        "links": [((0, 0, 0), (0, 0, 1), None), ((0, 0, 1), (0, 0, 2), None),
                  ((0, 0, 1), (0, 1, 0), "down"), ((0, 1, 0), (0, 1, 1), None),
                  ((0, 1, 1), (0, 1, 2), None),
] + EXEC_LINKS,
        "cards": [
            ("Use TaskCard quando", INK, YELLOW,
             ["Escopo fechado em 1 a 2 arquivos", "Padrão existente, sem ADR nova"]),
            ("Suba de caminho quando", MAGENTA, MAGENTA,
             ["Várias histórias: miniSpec", "Decisão arquitetural nova: SDD"]),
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
             "note": "aprovação entre etapas",
             "rows": [
                 {"label": "ETAPAS", "nodes": [("book", "Intent\no quê e por quê"),
                                               ("layers", "Scope\no como"),
                                               ("list", "Tasks\natômicas")]},
                 {"label": "ARTEFATOS", "nodes": [("doc", "intent.md"),
                                                  ("doc", "scope.md"),
                                                  ("docplus", "task_plan.md\n+ tasks/Tn.md")]},
             ]},
            EXEC_PANEL,
        ],
        "links": [((0, 0, 0), (0, 0, 1), None), ((0, 0, 1), (0, 0, 2), None),
                  ((0, 0, 0), (0, 1, 0), "down"), ((0, 0, 1), (0, 1, 1), "down"),
                  ((0, 0, 2), (0, 1, 2), "down"),
] + EXEC_LINKS,
        "cards": [
            ("Use miniSpec quando", INK, YELLOW,
             ["1 a 3 histórias de usuário", "Módulo existente, sem ADR nova"]),
            ("Suba de caminho quando", MAGENTA, MAGENTA,
             ["4+ histórias ou multi-persona", "Greenfield ou risco arquitetural: SDD"]),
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
             "note": "aprovação entre etapas",
             "rows": [
                 {"label": "ETAPAS", "nodes": [("book", "PRD\no quê e por quê"),
                                               ("layers", "Tech Spec\no como"),
                                               ("list", "Task Plan\nfases e tasks")]},
                 {"label": "ARTEFATOS", "nodes": [("doc", "prd.md"),
                                                  ("doc", "tech_spec.md"),
                                                  ("docplus", "task_plan.md\n+ tasks/Tn.md")]},
             ]},
            {"name": "Execução", "full": "mesmo motor nos 3 caminhos",
             "note": "executor + 2 gates + ADR",
             "rows": [
                 {"label": "EXECUÇÃO", "nodes": [("chip", "Executor\nda stack"),
                                                 ("shield", "Gate 1\nQA Validator"),
                                                 ("scale", "Gate 2\nStaff Review")]},
                 {"label": "RESULTADO", "nodes": [("book", "ADR quando\nhá decisão"),
                                                  ("reset", "Loop de\ncorreção"),
                                                  ("result", "Código\nconfiável")]},
             ]},
        ],
        "links": [((0, 0, 0), (0, 0, 1), None), ((0, 0, 1), (0, 0, 2), None),
                  ((0, 0, 0), (0, 1, 0), "down"), ((0, 0, 1), (0, 1, 1), "down"),
                  ((0, 0, 2), (0, 1, 2), "down"),
] + EXEC_LINKS,
        "cards": [
            ("Use SDD quando", INK, YELLOW,
             ["4+ histórias ou multi-persona", "Decisão arquitetural nova ou greenfield"]),
            ("Desça de caminho quando", MAGENTA, MAGENTA,
             ["1 a 3 histórias: miniSpec", "Task isolada e fechada: TaskCard"]),
        ],
        "footer": "Dúvidas sobre este caminho? Pergunte ao /agent-spec-guide",
    },
}

# Imagens da tabela do README: mesma família visual, texto grande para
# continuar legível no tamanho reduzido da coluna da tabela.
CARDS = {
    "caminho-taskcard.png": {
        "kicker": "* CAMINHO LEVE", "name": "TaskCard", "scope": "1 task pontual",
        "steps": [("docplus", "Gerar a TaskCard", "11 seções, aceite objetivo"),
                  ("chip", "Executor implementa", "contexto mínimo da task"),
                  ("shield", "Gate 1 + Gate 2", "QA e revisão arquitetural")],
        "artifacts": "task-01-slug.md",
        "when": "Bug, ajuste ou CRUD repetido,",
        "when2": "em 1 a 2 arquivos.",
    },
    "caminho-minispec.png": {
        "kicker": "* CAMINHO INTERMEDIÁRIO", "name": "miniSpec",
        "scope": "1 a 3 histórias de usuário",
        "steps": [("book", "Intent + Scope", "o quê, por quê e o como"),
                  ("list", "Tasks atômicas", "plano com testes por task"),
                  ("shield", "Executor + 2 gates", "QA e revisão por task")],
        "artifacts": "intent.md · scope.md · tasks/",
        "when": "Feature média em módulo",
        "when2": "existente, sem ADR nova.",
    },
    "caminho-sdd.png": {
        "kicker": "* CAMINHO COMPLETO", "name": "SDD",
        "scope": "feature complexa",
        "steps": [("book", "PRD + Tech Spec", "produto e arquitetura alinhados"),
                  ("list", "Task Plan em fases", "rastreabilidade até o teste"),
                  ("shield", "Executor + 2 gates", "QA, Staff Review e ADRs")],
        "artifacts": "prd.md · tech_spec.md · tasks/",
        "when": "4+ histórias, multi-persona,",
        "when2": "greenfield ou decisão nova.",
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
    f_name = F("serif_b", 128)
    wn = text_w(d, spec["name"], f_name)
    x = (W - wn) / 2
    torn_strip(d, x - 24, 104, x + wn + 24, 252, YELLOW, seed=3, amp=7)
    text(d, (x, 108), spec["name"], f_name)
    text(d, (W / 2, 282), spec["scope"], F("serif_i", 46), fill=GRAY, anchor="ma")
    d.rectangle(box(W / 2 - 130, 348, W / 2 + 130, 356), fill=MAGENTA)

    d.rounded_rectangle(box(76, 404, W - 76, 968), radius=26 * S, fill=PANEL,
                        outline=BORDER, width=2 * S)
    for gx in range(116, W - 100, 44):
        for gy in range(438, 950, 44):
            d.ellipse(box(gx - 2, gy - 2, gx + 2, gy + 2), fill=DOTS)
    ys = [512, 686, 860]
    for i, (kind, title, desc) in enumerate(spec["steps"]):
        cy = ys[i]
        if i < 2:
            dashed(d, [(190, cy + 52), (190, ys[i + 1] - 62)], MAGENTA_SOFT, 0)
            arrowheads(d, [([(190, cy + 52), (190, ys[i + 1] - 52)], MAGENTA_SOFT)])
        color = INK if i < 2 else MAGENTA
        d.ellipse(box(190 - 48, cy - 48, 190 + 48, cy + 48), fill=WHITE,
                  outline=color, width=4 * S)
        icon(d, kind, 190, cy, color)
        text(d, (286, cy - 44), title, F("sans_b", 46))
        text(d, (286, cy + 16), desc, F("sans", 33), fill=GRAY)

    d.rounded_rectangle(box(76, 1008, W - 76, 1246), radius=20 * S, fill=WHITE,
                        outline=BORDER, width=2 * S)
    d.rectangle(box(104, 1008, W - 104, 1018), fill=MAGENTA)
    text(d, (116, 1042), "Artefatos", F("serif_bi", 36), fill=MAGENTA)
    text(d, (116, 1096), spec["artifacts"], F("sans_b", 36))
    text(d, (116, 1158), "Quando usar: " + spec["when"], F("sans", 34))
    text(d, (116, 1204), spec["when2"], F("sans", 34))
    text(d, (W / 2, 1282), "Dúvidas? Pergunte ao /agent-spec-guide",
         F("serif_i", 28), fill=GRAY, anchor="ma")
    path = os.path.join(OUT, filename)
    img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
    print(filename, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    for filename, spec in DIAGRAMS.items():
        render_gif(spec, filename)
    for filename, spec in CARDS.items():
        render_card(spec, filename)
