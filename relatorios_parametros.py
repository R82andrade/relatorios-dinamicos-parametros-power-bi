"""Projeto B DIO Power BI Analyst - Relatorios Dinamicos com Parametros.

Reutiliza a base Financial Sample e a identidade visual do relatorio
anterior (dio-sql-powerbi) e gera as previas das duas visoes dinamicas
com parametros de campos (field parameters) do Power BI:

  Visao 1 - parametro por CATEGORIAS: Segmento / Produto / Pais
            (exemplos gerados: por segmento e por pais)
  Visao 2 - parametro por VALORES (metricas): Vendas / Lucro /
            Unidades / Margem % (exemplos gerados: vendas e lucro,
            sempre por segmento)
  + pagina de storytelling com as conclusoes.

Os seletores (slicers) sao desenhados nas imagens para mostrar como o
parametro aparece no relatorio; no Power BI eles sao criados em
Modelagem > Novo parametro > Campos (ver README.md e medidas.dax).

Uso:  python3 relatorios_parametros.py
Saida: imagens/*.png em 1792x1008 + resumo numerico no terminal.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

BASE = Path(__file__).resolve().parent
IMG = BASE / "imagens"
IMG.mkdir(exist_ok=True)

# --- identidade visual herdada do relatorio anterior ---
BG = "#eef4f6"
NAVY = "#12344d"
TEAL = "#0f7d86"
TEAL_L = "#3a9aa3"
GOLD = "#d9a84e"
RED = "#c65b54"
BLUE = "#2f5d8a"
PURPLE = "#8b6cc9"
GREY = "#5b7183"
BORDER = "#d7e4ea"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": NAVY,
    "axes.edgecolor": "#c9d6dd",
    "axes.labelcolor": NAVY,
    "xtick.color": GREY,
    "ytick.color": NAVY,
    "figure.facecolor": BG,
    "axes.facecolor": "white",
})

df = pd.read_excel(BASE / "dados" / "Financial Sample.xlsx")
df.columns = [c.strip() for c in df.columns]
df["Date"] = pd.to_datetime(df["Date"])

PAISES = {"United States of America": "Estados Unidos", "Canada": "Canadá",
          "France": "França", "Germany": "Alemanha", "Mexico": "México"}


def mi(v, casas=1):
    return f"{v/1e6:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v, casas=1):
    return f"{v:.{casas}f}%".replace(".", ",")


def agrupar(coluna):
    g = df.groupby(coluna).agg(vendas=("Sales", "sum"), lucro=("Profit", "sum"),
                                unidades=("Units Sold", "sum"))
    g["margem"] = g["lucro"] / g["vendas"] * 100
    return g


total_vendas = df["Sales"].sum()
total_lucro = df["Profit"].sum()
margem_total = total_lucro / total_vendas * 100
total_unidades = df["Units Sold"].sum()
seg = agrupar("Segment")
prod = agrupar("Product")
pais = agrupar("Country")
pais.index = [PAISES.get(p, p) for p in pais.index]
lucro_positivo = seg.loc[seg["lucro"] > 0, "lucro"].sum()
gov_share = seg.loc["Government", "lucro"] / lucro_positivo * 100


# ---------------- componentes visuais ----------------
def nova_pagina(kicker, title, subtitle):
    fig = plt.figure(figsize=(17.92, 10.08), dpi=100)
    fig.text(0.035, 0.955, kicker, fontsize=17, fontweight="bold", color=TEAL)
    fig.text(0.035, 0.905, title, fontsize=34, fontweight="bold", color=NAVY)
    fig.text(0.035, 0.868, subtitle, fontsize=14.5, color=GREY)
    fig.text(0.035, 0.022,
             "Fonte: Financial Sample (amostra do curso, 700 registros, set/2013 a dez/2014). "
             "Valores em US\\$. Prévia gerada a partir dos dados para o relatório Power BI.",
             fontsize=10.5, color=GREY)
    return fig


def card(fig, x, y, w, h):
    ax = fig.add_axes([x, y, w, h])
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.02",
                                facecolor="white", edgecolor=BORDER, linewidth=1.2,
                                transform=ax.transAxes))
    return ax


def slicer(fig, x, y, w, titulo, opcoes, selecionada, nota):
    """Desenha o seletor do parametro de campo como ele aparece no Power BI."""
    h = 0.115 + 0.082 * len(opcoes)
    ax = card(fig, x, y, w, h)
    ax.text(0.08, 0.93, titulo, fontsize=13, fontweight="bold", color=TEAL,
            transform=ax.transAxes, va="top")
    ax.text(0.08, 0.93 - 0.115, "parâmetro de campo", fontsize=11, color=GREY,
            transform=ax.transAxes, va="top")
    passo = 0.72 / len(opcoes)
    for i, op in enumerate(opcoes):
        cy = 0.64 - i * passo
        sel = op == selecionada
        if sel:
            ax.add_patch(FancyBboxPatch((0.04, cy - passo * 0.42), 0.92, passo * 0.84,
                                        boxstyle="round,pad=0,rounding_size=0.03",
                                        facecolor="#e3f0f1", edgecolor=TEAL, linewidth=1.4,
                                        transform=ax.transAxes))
        ax.plot([0.13], [cy], marker="o", markersize=21, linestyle="none",
                markerfacecolor=TEAL if sel else "white", markeredgecolor=TEAL,
                markeredgewidth=1.6, transform=ax.transAxes, clip_on=False)
        if sel:
            ax.plot([0.13], [cy], marker="o", markersize=8, linestyle="none",
                    markerfacecolor="white", markeredgecolor="white",
                    transform=ax.transAxes, clip_on=False)
        ax.text(0.22, cy, op, fontsize=15.5, va="center",
                fontweight="bold" if sel else "normal",
                color=NAVY if sel else GREY, transform=ax.transAxes)
    fig.text(x + 0.012, y - 0.035, nota, fontsize=11, color=GREY, va="top")
    return y + h


def style(ax, xlabel=None):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#e3edf1", linewidth=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=13)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=12, color=GREY)


def barras(fig, rect, dados, coluna, titulo, cor, rotulo, xlabel):
    """Barras horizontais ordenadas; negativo em vermelho."""
    d = dados.sort_values(coluna)
    ax = fig.add_axes(rect)
    valores = d[coluna] / 1e6 if coluna in ("vendas", "lucro") else d[coluna]
    cores = [RED if v < 0 else cor for v in d[coluna]]
    bars = ax.barh(d.index, valores, color=cores, height=0.62)
    vmax = valores.max()
    vmin = min(valores.min(), 0)
    for bar, v in zip(bars, d[coluna]):
        xv = v / 1e6 if coluna in ("vendas", "lucro") else v
        ax.text(xv + vmax * 0.015 if xv >= 0 else vmax * 0.015,
                bar.get_y() + bar.get_height() / 2, rotulo(v),
                va="center", ha="left", fontsize=13, fontweight="bold", color=NAVY)
    if vmin < 0:
        ax.axvline(0, color=NAVY, linewidth=1)
    ax.set_xlim(vmin * 3.4 if vmin < 0 else 0, vmax * 1.24)
    ax.set_title(titulo, fontsize=17, fontweight="bold", color=NAVY, loc="left", pad=12)
    style(ax, xlabel)
    return ax


def insight(fig, x, y, w, h, titulo, texto, fonte=12.8):
    ax = card(fig, x, y, w, h)
    ax.add_patch(plt.Rectangle((0, 0), 9 / (w * 1792), 1, facecolor=GOLD,
                               edgecolor=GOLD, transform=ax.transAxes))
    ax.text(0.06, 0.86, titulo, fontsize=14, fontweight="bold", color=TEAL,
            transform=ax.transAxes, va="top")
    ax.text(0.06, 0.68, texto, fontsize=fonte, color=NAVY, transform=ax.transAxes,
            va="top", linespacing=1.55)


# ---------------- Visao 1: parametro por categorias ----------------
def pagina_categorias(dados, selecionada, arquivo, leitura):
    fig = nova_pagina(
        "RELATÓRIOS DINÂMICOS   /   PARÂMETROS DE CAMPOS",
        f"Visão 1 — Categorias: análise por {selecionada.lower()}",
        "Um único visual, três recortes: troque o parâmetro e o gráfico muda de "
        "segmento para produto ou país, sem duplicar páginas.")
    slicer(fig, 0.035, 0.50, 0.205, "ANALISAR POR",
           ["Segmento", "Produto", "País"], selecionada,
           "No Power BI: Modelagem ›\nNovo parâmetro › Campos.\n"
           "O campo escolhido entra\nno eixo do visual.")
    insight(fig, 0.035, 0.10, 0.205, 0.30, "COMO FUNCIONA",
            "O parâmetro guarda os\ncampos Segment, Product\ne Country. O slicer troca\n"
            "o campo do eixo e os\nrótulos acompanham.\n\nMedidas: Total Sales\ne Total Profit.")
    barras(fig, [0.345, 0.545, 0.62, 0.255], dados, "vendas",
           f"Vendas por {selecionada.lower()} (US\\$ milhões)", TEAL,
           lambda v: f"{mi(v)} mi", "US\\$ milhões")
    barras(fig, [0.345, 0.155, 0.62, 0.255], dados, "lucro",
           f"Lucro por {selecionada.lower()} (US\\$ milhões)", GOLD,
           lambda v: f"{mi(v)} mi", "US\\$ milhões")
    fig.text(0.345, 0.095, leitura, fontsize=13.5, color=NAVY, va="top",
             fontweight="bold")
    fig.savefig(IMG / arquivo, facecolor=BG)
    plt.close(fig)


pagina_categorias(
    seg, "Segmento", "01_visao_categorias_segmento.png",
    "Leitura: Government lidera vendas e lucro; Enterprise vende US\\$ 19,6 mi\ne perde US\\$ 0,61 mi.")
pagina_categorias(
    pais, "País", "02_visao_categorias_pais.png",
    "Leitura: trocando só o parâmetro, os países vendem parecido\n(US\\$ 20,9–25,0 mi) e nenhum fecha no vermelho.")

# ---------------- Visao 2: parametro por valores ----------------
def pagina_valores(coluna, selecionada, arquivo, cor, rotulo, xlabel, leitura):
    fig = nova_pagina(
        "RELATÓRIOS DINÂMICOS   /   PARÂMETROS DE CAMPOS",
        f"Visão 2 — Valores: {selecionada.lower()} por segmento",
        "O mesmo gráfico, quatro métricas: o parâmetro troca a medida exibida "
        "(vendas, lucro, unidades ou margem) sem refazer o visual.")
    slicer(fig, 0.035, 0.42, 0.205, "MÉTRICA",
           ["Vendas", "Lucro", "Unidades", "Margem %"], selecionada,
           "No Power BI: Modelagem ›\nNovo parâmetro › Campos\n(com as 4 medidas).")
    insight(fig, 0.035, 0.085, 0.205, 0.24, "ATENÇÃO AO FORMATO",
            "Vendas e lucro são US\\$,\nunidades são quantidade\ne margem é %. A medida\n"
            "de margem usa formato\npercentual próprio.")
    barras(fig, [0.345, 0.30, 0.62, 0.50], seg, coluna,
           f"{selecionada} por segmento", cor, rotulo, xlabel)
    insight(fig, 0.345, 0.095, 0.62, 0.135, "LEITURA", leitura)
    fig.savefig(IMG / arquivo, facecolor=BG)
    plt.close(fig)


pagina_valores(
    "vendas", "Vendas", "03_visao_valores_vendas.png", TEAL,
    lambda v: f"US\\$ {mi(v)} mi", "US\\$ milhões",
    "Government (US\\$ 52,5 mi, 44,2% do total) e Small Business (US\\$ 42,4 mi) concentram 80% das vendas.\n"
    "Enterprise é o terceiro em vendas — o problema dele só aparece ao trocar a métrica para Lucro.")
pagina_valores(
    "lucro", "Lucro", "04_visao_valores_lucro.png", GOLD,
    lambda v: f"US\\$ {mi(v)} mi", "US\\$ milhões",
    "Government gera US\\$ 11,4 mi — 65% de todo o lucro positivo. Enterprise, 3º em vendas, fecha com\n"
    "prejuízo de US\\$ 0,61 mi. Channel Partners vende pouco (US\\$ 1,8 mi), mas lucra US\\$ 1,32 mi (margem de 73,1%).")

# ---------------- Storytelling ----------------
fig = nova_pagina(
    "RELATÓRIOS DINÂMICOS   /   STORYTELLING",
    "O que os parâmetros revelam",
    "A mesma página conta histórias diferentes conforme o recorte escolhido — "
    "é isso que o parâmetro de campo entrega ao leitor do relatório.")
kpis = [("VENDAS", f"US\\$ {mi(total_vendas)} mi"),
        ("LUCRO", f"US\\$ {mi(total_lucro)} mi"),
        ("MARGEM", pct(margem_total)),
        ("UNIDADES", f"{total_unidades/1e6:.3f} mi".replace(".", ",")),
        ("REGISTROS", f"{len(df)}")]
for i, (label, value) in enumerate(kpis):
    ax = card(fig, 0.035 + i * 0.19, 0.745, 0.172, 0.095)
    ax.text(0.07, 0.68, label, fontsize=12.5, fontweight="bold", color=TEAL,
            transform=ax.transAxes)
    ax.text(0.07, 0.18, value, fontsize=24, fontweight="bold", color=NAVY,
            transform=ax.transAxes)

conclusoes = [
    ("1 · Por segmento, o lucro tem dono",
     "Government concentra US\\$ 52,5 mi de vendas e US\\$ 11,4 mi de lucro\n"
     "(65% do lucro positivo, margem de 21,7%). A empresa depende de\n"
     "um segmento só — risco e oportunidade ao mesmo tempo."),
    ("2 · Vender muito não é lucrar",
     "Trocando a métrica de Vendas para Lucro, Enterprise sai do 3º lugar\n"
     "em vendas (US\\$ 19,6 mi) para o prejuízo de US\\$ 0,61 mi (margem de\n"
     "−3,1%). É o recorte que pede ação: preço, desconto e custo."),
    ("3 · Pequeno e muito rentável",
     "Channel Partners (US\\$ 1,8 mi de vendas, margem de 73,1%) e\n"
     "Midmarket (US\\$ 2,4 mi, margem de 27,7%) mostram que os menores\n"
     "segmentos são os mais eficientes por real vendido."),
    ("4 · Por país, equilíbrio; por produto, Paseo",
     "Os 5 países vendem entre US\\$ 20,9 mi e US\\$ 25,0 mi, com margens\n"
     "de 12,0% (EUA) a 15,7% (Alemanha). Entre produtos, Paseo lidera\n"
     "com US\\$ 33,0 mi; a melhor margem é do Amarilla (15,9%)."),
]
for i, (titulo, texto) in enumerate(conclusoes):
    x = 0.035 + (i % 2) * 0.475
    y = 0.475 - (i // 2) * 0.245
    insight(fig, x, y, 0.455, 0.215, titulo.upper(), texto, fonte=14.5)
insight(fig, 0.035, 0.085, 0.93, 0.125, "CONCLUSÃO",
        "Com dois parâmetros de campos, o relatório anterior ganha infinitos recortes sem ganhar páginas: quem lê escolhe a categoria\n"
        "e a métrica, e a história muda na hora — do domínio do Government ao alerta do Enterprise.", fonte=14.5)
fig.savefig(IMG / "05_storytelling.png", facecolor=BG)
plt.close(fig)

# ---------------- conferencia numerica ----------------
print(f"registros={len(df)} vendas=US$ {total_vendas:,.2f} lucro=US$ {total_lucro:,.2f} "
      f"margem={margem_total:.2f}% unidades={total_unidades:,.0f}")
print(f"Government: {gov_share:.1f}% do lucro positivo | "
      f"Enterprise lucro=US$ {seg.loc['Enterprise', 'lucro']:,.2f}")
for nome, g in [("SEGMENTO", seg), ("PRODUTO", prod), ("PAIS", pais)]:
    print(f"\n{nome}")
    print(g.sort_values("vendas", ascending=False).round(2).to_string())
print("\nImagens geradas em", IMG)
