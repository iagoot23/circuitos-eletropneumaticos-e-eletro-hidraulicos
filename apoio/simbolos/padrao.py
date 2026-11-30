"""Padrão de desenho da UC (Iago, 2026-11-30): símbolos conforme o manual do painel Festo (pneumática e parte
elétrica) e o TP601 da Festo (hidráulica). Referências em material/simbologia/ (repositório privado).

Uso nos geradores:
    sys.path.insert(0, str(<raiz do repo> / "apoio" / "simbolos"))
    import padrao as p
    d = p.d                      # primitivas (ln, pl, rect, txt, arrow, codigo, svg, ...)
    d.IMG = <pasta de saída>     # onde d.svg() grava os PNG

Os nomes abaixo substituem os símbolos antigos do guia de nomenclatura (valvula_52, fonte, contato, ...).
"""
import importlib.util
import math
import sys
from pathlib import Path

_NOM = Path(__file__).resolve().parent.parent / "nomenclatura" / "desenha.py"
if "nomenclatura_desenha" in sys.modules:
    d = sys.modules["nomenclatura_desenha"]
else:
    _spec = importlib.util.spec_from_file_location("nomenclatura_desenha", _NOM)
    d = importlib.util.module_from_spec(_spec)
    sys.modules["nomenclatura_desenha"] = d
    _spec.loader.exec_module(d)

C, CINZA = d.C, d.CINZA


def tracejado(svg, dash="6 4"):
    return svg.replace('stroke-width="2"', f'stroke-width="2" stroke-dasharray="{dash}"', 1)


# =============================================================== parte elétrica (painel Festo)
def contato(x, ya, tipo, cod, t1, t2, atuador=None):
    """Contato vertical entre ya e ya+44 (tipo 'na' ou 'nf'; atuador None, 'botao' ou 'rolete').
    NA: lâmina articulada no borne de baixo, inclinada para a esquerda. NF: batente no borne de cima, sempre à
    direita, lâmina articulada no borne de baixo apoiada nele. Números de borne o mais perto possível do símbolo
    (NA: logo à direita do condutor; NF: logo depois da ponta da lâmina). Atuador perto do contato (traço curto)."""
    yb = ya + 44
    if tipo == "na":
        s = d.pl([(x, yb), (x - 20, ya + 6)], 3)
        ym, xa, xn = ya + 24, x - 10, x + 8
    else:
        s = d.ln(x, ya, x + 20, ya, 3) + d.pl([(x, yb), (x + 26, ya - 6)], 3)
        ym, xa, xn = ya + 22, x + 13, x + 32
    if atuador:
        xb = x - 34
        s += d.ln(xa, ym, xb, ym, 2, "5 3")
        if atuador == "botao":
            s += d.pl([(xb + 8, ym - 11), (xb, ym - 11), (xb, ym + 11), (xb + 8, ym + 11)], 2.5)
        else:
            s += f'<circle cx="{xb - 8}" cy="{ym}" r="8" fill="#fff" stroke="{C}" stroke-width="2.5"/>'
    xl = {None: x - 30, "botao": x - 44, "rolete": x - 58}[atuador]
    s += d.txt(xl, ya + 30, cod, 19, "end", True)
    s += d.txt(xn, ya + 4, t1, 14, "start", cor=CINZA) + d.txt(xn, yb + 4, t2, 14, "start", cor=CINZA)
    return s, ya, yb


def contato_nf(x, ya, cod, t1, t2, atuador=None):
    return contato(x, ya, "nf", cod, t1, t2, atuador)


bobina = d.bobina


def lampada(x, ya, cod):
    """Lâmpada de sinalização (distribuidor elétrico do painel): círculo com X, bornes X1/X2. Ocupa ya..ya+40."""
    yc, r = ya + 20, 20
    s = f'<circle cx="{x}" cy="{yc}" r="{r}" fill="#fff" stroke="{C}" stroke-width="3"/>'
    k = r * 0.7
    s += d.ln(x - k, yc - k, x + k, yc + k, 2.5) + d.ln(x - k, yc + k, x + k, yc - k, 2.5)
    s += d.txt(x - 30, yc + 7, cod, 19, "end", True)
    s += d.txt(x + 26, ya - 2, "X1", 14, "start", cor=CINZA) + d.txt(x + 26, ya + 54, "X2", 14, "start", cor=CINZA)
    return s, ya, ya + 40


def trilhos(top, bot, x_fim, numeros, x0=110):
    b = d.ln(x0, top, x_fim, top) + d.ln(x0, bot, x_fim, bot)
    b += d.txt(x0 - 10, top + 7, "+24 V", 18, "end", True) + d.txt(x0 - 10, bot + 7, "0 V", 18, "end", True)
    for i, x in enumerate(numeros, 1):
        b += d.txt(x, top - 20, str(i), 18, cor=CINZA)
    return b


# =============================================================== atuadores
def cilindro_da(x0, y0, rot=None, W=300, curso=120):
    """Cilindro de dupla ação recuado. Devolve (svg, x_porta_traseira, x_porta_dianteira, y_portas, x_ponta)."""
    cs, pt, pd, yp, ponta, _ = d.cilindro_da(x0, y0, W=W, curso=curso)
    if rot:
        cs += d.codigo(x0, y0 - 14, rot, False, "start")
    return cs, pt, pd, yp, ponta


def cilindro_sa(x0, y0, rot=None, W=300, H=70):
    """Cilindro de simples ação, retorno por mola (mola na câmara da haste). Devolve (svg, x_porta, y_porta, ponta)."""
    s = d.rect(x0, y0, W, H)
    xp = x0 + 34
    pts = [(xp + 8, y0 + H / 2)] + [(xp + 20 + i * 26, y0 + 8 if i % 2 == 0 else y0 + H - 8) for i in range(10)] \
        + [(x0 + W - 4, y0 + H / 2)]
    s += d.pl(pts, 2)
    s += f'<rect x="{xp - 5}" y="{y0 + 3}" width="10" height="{H - 6}" fill="{C}"/>'
    ponta = x0 + W + 50
    s += f'<rect x="{xp}" y="{y0 + H / 2 - 6}" width="{ponta - xp}" height="12" fill="#fff" stroke="{C}" stroke-width="3"/>'
    s += f'<rect x="{x0 + W - 2}" y="{y0 + 3}" width="4" height="{H - 6}" fill="{C}"/>'
    pt = x0 + 22
    s += d.ln(pt, y0 + H, pt, y0 + H + 22)
    if rot:
        s += d.codigo(x0, y0 - 14, rot, False, "start")
    return s, pt, y0 + H + 22, ponta


marca = d.marca
codigo = d.codigo
escape = d.escape


# =============================================================== válvulas pneumáticas (painel Festo)
def acionamento_52(x, T, s, lado):
    """Servocomando das eletroválvulas do painel (solenoide + piloto), na face x da válvula de altura s: caixa do
    piloto encostada na válvula (19–81 % da altura) com chevron aberto apontando para a válvula; caixa do
    solenoide (com diagonal) do lado de fora, na metade de baixo; acionamento manual = dois traços saindo da caixa
    do piloto, acima do solenoide, fechados por uma barra mais alta."""
    sg = -1 if lado == "e" else 1
    wp, ws = 0.37 * s, 0.5 * s
    yt, yb, ym = T + 0.19 * s, T + 0.81 * s, T + 0.5 * s
    xp = x + sg * wp
    g = d.rect(min(x, xp), yt, wp, yb - yt)
    g += d.pl([(xp, yt), (xp - sg * 0.18 * s, ym), (xp, yb)], 2.5)
    xs = xp + sg * ws
    g += d.rect(min(xp, xs), ym, ws, yb - ym)
    g += d.ln(xs - sg * 0.07 * s, yb, xp + sg * 0.07 * s, ym, 2.5)
    xo = xp + sg * 0.27 * s
    g += d.ln(xp, T + 0.23 * s, xo, T + 0.23 * s, 2.5) + d.ln(xp, T + 0.38 * s, xo, T + 0.38 * s, 2.5)
    g += d.ln(xo, T + 0.19 * s, xo, T + 0.43 * s, 2.5)
    return g


def mola_valvula(x, T, s, lado="d"):
    """Mola de retorno na metade de baixo da face (como no manual do painel)."""
    yc = T + 0.62 * s
    if lado == "d":
        return d.mola(x, yc)
    pts = [(x, yc)] + [(x - 7 - i * 8, yc - 12 if i % 2 == 0 else yc + 12) for i in range(5)] + [(x - 48, yc)]
    return d.pl(pts, 2.5)


def valvula_52(L, T, s=110, duplo=False, rot=None, cod=None):
    """Eletroválvula 5/2 do painel Festo (manual pp. 52–53): vias 4 e 2 em cima, 5, 1 e 3 embaixo, 4 sobre 5 e
    2 sobre 3. Quadrado direito (desenhado): 4→5 reto, 1→2 inclinado, 3 bloqueada. Quadrado esquerdo (rot[0]):
    1→4 inclinado, 2→3 reto, 5 bloqueada. duplo=True: tipo memória (dois solenoides); senão, retorno por mola.
    rot = rótulos dos solenoides (padrão 1Y1/1Y2); cod = código da válvula (ex. '1V1'), acima, à direita.
    Devolve (svg, vias, y_base)."""
    R, B = L + s, T + s
    a, m, c = 0.23 * s, 0.46 * s, 0.74 * s
    k = s / 120
    g = d.rect(L, T, s, s) + d.rect(R, T, s, s)
    g += d.arrow(R + a, T, R + a, B) + d.arrow(R + m, B, R + c, T) + d.bloqueio(R + c, B, k)
    g += d.arrow(L + m, B, L + a, T) + d.arrow(L + c, T, L + c, B) + d.bloqueio(L + a, B, k)
    g += acionamento_52(L, T, s, "e")
    g += acionamento_52(R + s, T, s, "d") if duplo else mola_valvula(R + s, T, s)
    rot = rot or ("1Y1", "1Y2")
    if rot[0]:
        g += d.txt(L - 0.87 * s - 8, T + 0.78 * s, rot[0], 17, "end", True)
    if duplo and rot[1]:
        g += d.txt(R + s + 0.87 * s + 8, T + 0.78 * s, rot[1], 17, "start", True)
    if cod:
        g += d.txt(R + s + 6, T - 10, cod, 18, "start", True)
    v = {"4": R + a, "2": R + c, "5": R + a, "1": R + m, "3": R + c}
    for p in ("4", "2"):
        g += d.ln(v[p], T, v[p], T - 18) + d.txt(v[p] + 8, T - 4, p, 15, "start")
    g += d.txt(v["5"] - 8, B + 15, "5", 15, "end") + d.txt(v["1"] + 6, B + 15, "1", 15, "start") \
        + d.txt(v["3"] + 8, B + 15, "3", 15, "start")
    return g, v, B


def valvula_32(L, T, s=110, atuador="botao", cod=None):
    """Válvula 3/2 NF com retorno por mola, como no manual do painel (pp. 13 e 18): via 2 em cima, 1 e 3 embaixo,
    2 sobre 1. Quadrado direito (repouso): 2→3 inclinado, 1 bloqueada. Quadrado esquerdo (acionado): 1→2 reto,
    3 bloqueada. atuador 'botao' (botão pulsador) ou 'rolete'. Devolve (svg, vias, y_base)."""
    R, B = L + s, T + s
    a, c = 0.35 * s, 0.75 * s
    k = s / 120
    g = d.rect(L, T, s, s) + d.rect(R, T, s, s)
    g += d.arrow(R + a, T, R + c, B) + d.bloqueio(R + a, B, k)
    g += d.arrow(L + a, B, L + a, T) + d.bloqueio(L + c, B, k)
    yc = T + s / 2
    if atuador == "botao":
        g += d.ln(L, yc - 10, L - 26, yc - 10, 2.5) + d.ln(L, yc + 10, L - 26, yc + 10, 2.5) \
            + d.ln(L - 26, yc - 20, L - 26, yc + 20, 3)
    else:
        g += d.ln(L, yc, L - 22, yc, 2.5) + f'<circle cx="{L - 34}" cy="{yc}" r="12" fill="#fff" stroke="{C}" stroke-width="2.5"/>' \
            + d.dot(L - 34, yc, 3)
    g += mola_valvula(R + s, T, s)
    if cod:
        g += d.txt(R + s + 6, T - 10, cod, 18, "start", True)
    v = {"2": R + a, "1": R + a, "3": R + c}
    g += d.ln(v["2"], T, v["2"], T - 18) + d.txt(v["2"] + 8, T - 4, "2", 15, "start")
    g += d.txt(v["1"] - 8, B + 15, "1", 15, "end") + d.txt(v["3"] + 8, B + 15, "3", 15, "start")
    return g, v, B


def reguladora_fluxo(x, y, rot=None, lado_rot="e"):
    """Válvula reguladora de fluxo unidirecional como no manual do painel (p. 32), na vertical: contorno cheio,
    estrangulamento ajustável (dois arcos + seta inclinada) na linha principal e, no ramal à direita, a retenção
    (esfera + assento em V) com fluxo livre de baixo para cima. A linha entra em (x, y) e sai em (x, y+90)."""
    s = d.rect(x - 22, y + 4, 74, 82, sw=2.5)
    s += d.ln(x, y, x, y + 28) + d.ln(x, y + 62, x, y + 90)
    s += f'<path d="M{x - 9} {y + 28} Q{x + 2} {y + 45} {x - 9} {y + 62}" fill="none" stroke="{C}" stroke-width="2.5"/>'
    s += f'<path d="M{x + 9} {y + 28} Q{x - 2} {y + 45} {x + 9} {y + 62}" fill="none" stroke="{C}" stroke-width="2.5"/>'
    s += d.arrow(x - 16, y + 66, x + 16, y + 24, 2.2, 9)
    xb = x + 32
    s += d.ln(x, y + 14, xb, y + 14, 2.5) + d.ln(x, y + 76, xb, y + 76, 2.5)
    s += d.ln(xb, y + 14, xb, y + 36, 2.5) + d.ln(xb, y + 58, xb, y + 76, 2.5)
    s += d.pl([(xb - 10, y + 44), (xb, y + 58), (xb + 10, y + 44)], 2.5)
    s += f'<circle cx="{xb}" cy="{y + 40}" r="6" fill="#fff" stroke="{C}" stroke-width="2.5"/>'
    s += d.dot(x, y + 14, 4) + d.dot(x, y + 76, 4)
    if rot:
        s += (d.codigo(x - 30, y + 52, rot, False, "end", 17) if lado_rot == "e"
              else d.codigo(x + 60, y + 52, rot, False, "start", 17))
    return s


# =============================================================== alimentação pneumática
def unidade_conservacao(x0, y, cod="0Z2", caixa=False):
    """Unidade de conservação do painel (130 22 461, manual p. 7): filtro com dreno manual, regulador de pressão
    com alívio e manômetro, válvula de fechamento 3/2 (botão com trava, mola), contorno cheio; sem lubrificador.
    Fluxo da esquerda para a direita na altura y; entrada em x0, saída em x0+360."""
    def losango(cx, h=32):
        return d.pl([(cx - h, y), (cx, y - h), (cx + h, y), (cx, y + h), (cx - h, y)], 3, "#fff")
    s = d.ln(x0, y, x0 + 262, y) + d.ln(x0 + 332, y, x0 + 360, y)
    cf = x0 + 60
    s += losango(cf) + d.ln(cf, y - 32, cf, y + 12, 2, "5 4") + d.ln(cf - 20, y + 12, cf + 20, y + 12, 2.5)
    s += d.ln(cf, y + 32, cf, y + 92, 2.5)
    rx, ry = x0 + 120, y - 45
    s += d.rect(rx, ry, 60, 60, fill="#fff")
    s += d.arrow(rx + 30, y, rx + 7, y, 2.5, 9) + d.arrow(rx + 30, y, rx + 53, y, 2.5, 9)
    s += d.pl([(rx + 30, ry)] + [(rx + 30 + (12 if i % 2 == 0 else -12), ry - 5 - i * 6) for i in range(5)]
              + [(rx + 30, ry - 36)], 2.5)
    s += d.arrow(rx + 8, ry - 8, rx + 54, ry - 30, 2, 8)
    s += f'<polygon points="{rx},{ry + 8} {rx},{ry + 24} {rx - 13},{ry + 16}" fill="#fff" stroke="{C}" stroke-width="2.5"/>'
    s += tracejado(d.pl([(rx + 60, y), (rx + 76, y + 16), (rx + 76, y + 40), (rx + 30, y + 40), (rx + 30, y + 15)], 2))
    gx = x0 + 222
    s += d.dot(gx, y, 4.5) + d.ln(gx, y, gx, y - 34, 2.5)
    s += f'<circle cx="{gx}" cy="{y - 50}" r="16" fill="#fff" stroke="{C}" stroke-width="2.5"/>' + d.arrow(gx + 8, y - 42, gx - 9, y - 59, 2, 7)
    vx, q = x0 + 262, 70
    tl, tu = y - 14, y - 14 - q
    s += d.rect(vx, tu, q, q, fill="#fff") + d.rect(vx, tl, q, q, fill="#fff")
    s += d.ln(vx, y, vx + 14, y, 2.5) + d.ln(vx + 14, y - 9, vx + 14, y + 9, 2.5)
    s += d.arrow(vx + q, y, vx + 12, y + 40, 2.5, 10)
    s += f'<polygon points="{vx},{y + 32} {vx},{y + 48} {vx - 13},{y + 40}" fill="#fff" stroke="{C}" stroke-width="2.5"/>'
    s += d.arrow(vx + 5, tu + 14, vx + q - 3, tu + 14, 2.5, 10)
    s += d.ln(vx, tu + 54, vx + 14, tu + 54, 2.5) + d.ln(vx + 14, tu + 45, vx + 14, tu + 63, 2.5)
    bx = vx + q / 2
    s += d.ln(bx - 8, tu, bx - 8, tu - 18, 2.5) + d.ln(bx + 8, tu, bx + 8, tu - 18, 2.5) + d.ln(bx - 18, tu - 18, bx + 18, tu - 18, 3)
    s += d.pl([(bx + 8, tu - 4), (bx + 16, tu - 8), (bx + 8, tu - 12)], 2)
    s += d.pl([(bx, tl + q)] + [(bx + (10 if i % 2 == 0 else -10), tl + q + 5 + i * 6) for i in range(4)] + [(bx, tl + q + 28)], 2.5)
    s += d.rect(x0 + 14, y - 112, 336, 204, sw=2.5)
    s += d.codigo(x0 + (21 if caixa else 14), y - 120, cod, caixa, "start", 18)
    return s


def fonte_seta(x, y, cod="0Z1", caixa=False):
    """Fonte de ar comprimido: triângulo vazado apontando para a entrada (ponta em x), sem círculo."""
    return (f'<polygon points="{x - 26},{y - 14} {x - 26},{y + 14} {x},{y}" fill="#fff" stroke="{C}" stroke-width="2.5"/>'
            + d.codigo(x - 18, y - (30 if caixa else 24), cod, caixa, "middle", 18))


def alimentacao(x1, B, dy=185, cods=("0Z1", "0Z2"), caixa=False):
    """Fonte 0Z1 → unidade de conservação 0Z2 → via 1 (x1) da válvula cuja base está em B. A unidade fica à
    esquerda da via 1, dy abaixo da base; ocupa de x1-390 a x1 e de B+dy-120 a B+dy+92."""
    y = B + dy
    x0 = x1 - 360
    return fonte_seta(x0, y, cods[0], caixa) + unidade_conservacao(x0, y, cods[1], caixa) + d.ln(x1, y, x1, B)


# =============================================================== hidráulica (TP601 da Festo)
def seta_cheia(x1, y1, x2, y2, w=3):
    return d.arrow(x1, y1, x2, y2, w, 14)


def bloqueio_h(x, y, para_cima=True):
    y2 = y - 22 if para_cima else y + 22
    return d.ln(x, y, x, y2, 3) + d.ln(x - 10, y2, x + 10, y2, 3)


def tanque(x, y):
    return d.pl([(x - 22, y), (x - 22, y + 22), (x + 22, y + 22), (x + 22, y)], 3) + d.ln(x, y - 10, x, y + 14, 3)


def bomba(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="26" fill="#fff" stroke="{C}" stroke-width="3"/>'
            f'<polygon points="{x},{y - 26} {x - 11},{y - 8} {x + 11},{y - 8}" fill="{C}"/>')


def motor_eletrico(x, y):
    return f'<circle cx="{x}" cy="{y}" r="22" fill="#fff" stroke="{C}" stroke-width="3"/>' + d.txt(x, y + 8, "M", 20, bold=True)


def acionamento_43(x, T, s, lado):
    """Cada ponta da 4/3 do TP601 (167083): mola horizontal no alto, acionamento manual (retângulo encostado na
    face com a face externa mais alta) no meio, solenoide (caixa com diagonal) embaixo."""
    w = 40
    sg = -1 if lado == "e" else 1
    B = T + s
    x0 = x - w if lado == "e" else x
    g = d.rect(x0, B - 32, w, 30) + d.ln(x0 + 6, B - 4, x0 + w - 6, B - 30, 2.5)
    xe = x + sg * 26
    g += d.ln(x, B - 64, xe, B - 64, 2.5) + d.ln(x, B - 47, xe, B - 47, 2.5) + d.ln(xe, B - 69, xe, B - 42, 2.5)
    pts = [(x, T + 6)] + [(x + sg * (5 + i * 7), T + 4 if i % 2 == 0 else T + 34) for i in range(6)] + [(x + sg * 46, T + 34)]
    g += d.pl(pts, 2.5)
    return g


def valvula_43(L, T, s=110, rot=("1Y1", "1Y2"), centro="tandem", cod=None):
    """4/3 de duplo solenoide centrada por molas, como no TP601 (167083): esquerdo (rot[0]) cruzado P→B/A→T;
    direito (rot[1]) paralelo, setas como no TP601 (esquerda para baixo, direita para cima; 1Y2 = P→A);
    centro 'tandem' (P→T, A e B bloqueadas) ou 'fechado'. Devolve (svg, vias {A,B,P,T}, y_base)."""
    M, R = L + s, L + 2 * s
    B = T + s
    g = d.rect(L, T, s, s) + d.rect(M, T, s, s) + d.rect(R, T, s, s)
    xa, xb = 0.3 * s, 0.7 * s
    g += seta_cheia(L + xa, B, L + xb, T) + seta_cheia(L + xa, T, L + xb, B)
    g += seta_cheia(R + xa, T, R + xa, B) + seta_cheia(R + xb, B, R + xb, T)
    if centro == "tandem":
        yc = T + 0.55 * s
        g += d.pl([(M + xa, B), (M + xa, yc), (M + xb, yc), (M + xb, B)], 3)
    else:
        g += bloqueio_h(M + xa, B, True) + bloqueio_h(M + xb, B, True)
    g += bloqueio_h(M + xa, T, False) + bloqueio_h(M + xb, T, False)
    g += acionamento_43(L, T, s, "e") + acionamento_43(R + s, T, s, "d")
    g += d.txt(L - 48, B - 10, rot[0], 18, "end", True) + d.txt(R + s + 48, B - 10, rot[1], 18, "start", True)
    if cod:
        g += d.txt(R + s + 8, T - 10, cod, 18, "start", True)
    v = {"A": M + xa, "B": M + xb, "P": M + xa, "T": M + xb}
    for p in ("A", "B"):
        g += d.ln(v[p], T, v[p], T - 20) + d.txt(v[p] - 8, T - 6, p, 16, "end")
    for p in ("P", "T"):
        g += d.ln(v[p], B, v[p], B + 20) + d.txt(v[p] - 8, B + 18, p, 16, "end")
    return g, v, B


def limitadora_v(xc, yt):
    """Limitadora de pressão do TP601 (152848): P em cima, T embaixo ao tanque; seta para baixo deslocada; mola
    ajustável à direita; piloto tracejado saindo de P a 45°, para a esquerda, entrando no lado esquerdo."""
    x0, yb = xc - 30, yt + 60
    s = d.rect(x0, yt, 60, 60, fill="#fff") + d.arrow(xc - 13, yt + 8, xc - 13, yb - 8, 2.5, 10)
    ym = yt + 30
    s += d.pl([(xc + 30, ym)] + [(xc + 35 + i * 6, ym - 11 if i % 2 == 0 else ym + 11) for i in range(5)] + [(xc + 66, ym)], 2.5)
    s += d.arrow(xc + 32, ym + 18, xc + 68, ym - 20, 2, 8)
    s += tracejado(d.pl([(xc, yt - 2), (xc - 26, yt - 28), (xc - 52, yt - 28), (xc - 52, yt + 32), (x0, yt + 32)], 2))
    return s


def unidade_h(xp, yp, xt, dreno=None, cod="0Z1"):
    """Unidade hidráulica (power pack) do TP601 (152962), contorno traço-ponto: limitadora à esquerda com o
    manômetro (ponteiro entre 10 e 11 h) acima da derivação, bomba no centro com o motor elétrico à direita
    (acoplamento: barra, vão, barra), linha T à direita com a conexão D (dreno) e reservatório embaixo. P sai em
    (xp, yp); a via T da válvula (xt) desvia para a linha T. dreno=(x, y) liga D a esse ponto (tracejado)."""
    yj, yr, yb, yk = yp + 90, yp + 130, yp + 175, yp + 252
    xr, xT = xp - 120, xp + 160
    s = d.ln(xp, yp, xp, yb - 26, 3) + bomba(xp, yb) + d.ln(xp, yb + 26, xp, yk + 14, 3)
    s += d.dot(xp, yj) + d.dot(xr, yj) + d.pl([(xp, yj), (xr, yj), (xr, yr)], 3) + limitadora_v(xr, yr)
    s += d.ln(xr, yr + 60, xr, yk + 14, 3) + d.ln(xr, yj, xr, yj - 34, 2.5)
    s += f'<circle cx="{xr}" cy="{yj - 50}" r="16" fill="#fff" stroke="{C}" stroke-width="2.5"/>' + d.arrow(xr + 7, yj - 43, xr - 10, yj - 60, 2, 7)
    xm, xa, xb = xp + 76, xp + 38, xp + 46
    s += d.ln(xp + 26, yb - 5, xa, yb - 5, 2) + d.ln(xp + 26, yb + 5, xa, yb + 5, 2) \
        + d.ln(xb, yb - 5, xm - 22, yb - 5, 2) + d.ln(xb, yb + 5, xm - 22, yb + 5, 2) \
        + d.ln(xa, yb - 12, xa, yb + 12, 2) + d.ln(xb, yb - 12, xb, yb + 12, 2) + motor_eletrico(xm, yb)
    s += d.pl([(xt, yp - 30), (xt, yp - 14), (xT, yp - 14), (xT, yk + 14)], 3)
    yts = yp + 60
    s += d.dot(xT, yts) + d.ln(xT, yts, xT + 80, yts, 2.5) + d.txt(xT + 67, yts - 12, "D", 15, "middle")
    if dreno is None:
        s += d.ln(xT + 80, yts - 10, xT + 80, yts + 10, 2.5)
    else:
        xd = xT + 130
        s += tracejado(d.pl([(xT + 80, yts), (xd, yts), (xd, dreno[1]), (dreno[0], dreno[1])], 2), "8 5")
    s += d.pl([(xr - 30, yk), (xr - 30, yk + 24), (xT + 26, yk + 24), (xT + 26, yk)], 3)
    s += d.rect(xr - 70, yp + 10, xT + 50 - (xr - 70), yk + 44 - (yp + 10), sw=2, dash="12 4 2 4")
    s += d.codigo(xr - 70, yp + 2, cod, False, "start", 18)
    return s


def motor_hidraulico(xc, yc, r=36):
    """Motor hidráulico, dois sentidos: vias à esquerda e à direita com triângulos cheios apontando para dentro,
    eixo em retângulo para cima. Devolve (svg, (x, y) via esquerda, (x, y) via direita)."""
    s = f'<circle cx="{xc}" cy="{yc}" r="{r}" fill="#fff" stroke="{C}" stroke-width="3"/>'
    xl, xr = xc - r, xc + r
    s += f'<polygon points="{xl + 2},{yc - 12} {xl + 2},{yc + 12} {xl + 22},{yc}" fill="{C}"/>'
    s += f'<polygon points="{xr - 2},{yc - 12} {xr - 2},{yc + 12} {xr - 22},{yc}" fill="{C}"/>'
    s += f'<rect x="{xc - 8}" y="{yc - r - 39}" width="16" height="40" fill="#fff" stroke="{C}" stroke-width="2.5"/>'
    return s, (xl, yc), (xr, yc)


def dreno_motor(xc, yc, r=36):
    """Dreno na carcaça do motor (45°, em cima à direita). Devolve (svg, x, y) do ponto de saída."""
    xa, ya = xc + r * math.cos(math.radians(-45)), yc + r * math.sin(math.radians(-45))
    xb, yb = xa + 18, ya - 18
    return tracejado(d.ln(xa, ya, xb, yb, 2)), xb, yb
