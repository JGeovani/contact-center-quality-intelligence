"""Relatório A4 em memória, sem transcrições, IDs de atendimento ou notas livres."""
from datetime import date
from io import BytesIO

import pandas as pd
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit

from .analytics import kpis, pareto
from .scoring import RUBRIC, TARGET_QA

NAVY, TEAL, GRAY = "#102E42", "#007976", "#476273"
PAPER, RULE, WHITE, AMBER = "#EFF5F6", "#D6E4E7", "#FFFFFF", "#A04916"
WIDTH, HEIGHT = A4
LEFT, RIGHT = 36, WIDTH - 36
BODY = RIGHT - LEFT
LABELS = {c.key: c.name for c in RUBRIC}


def fmt(x, suffix="%"):
    return "Sem base" if pd.isna(x) else f"{x:.2f}".replace(".", ",") + suffix


def clean(value):
    return " ".join(str(value).split()).encode("cp1252", "replace").decode("cp1252")


class Sheet:
    def __init__(self, canvas):
        self.c = canvas

    def text(self, x, y, value, size=10, color=NAVY, bold=False, right=False, limit=None):
        font = "Helvetica-Bold" if bold else "Helvetica"
        value = clean(value)
        if limit and self.c.stringWidth(value, font, size) > limit:
            value = value[:180]
            while self.c.stringWidth(value + "...", font, size) > limit:
                value = value[:-1]
            value += "..."
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font, size)
        write = self.c.drawRightString if right else self.c.drawString
        write(x, HEIGHT-y, value)

    def box(self, x, y, w, h, color=PAPER):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, HEIGHT-y-h, w, h, fill=1, stroke=0)

    def paragraph(self, x, y, value, width, size=10.5):
        for i, line in enumerate(simpleSplit(clean(value), "Helvetica", size, width)):
            self.text(x, y+i*15, line, size)

    def header(self, title, scope, page, total):
        self.box(0, 0, WIDTH, 105, NAVY)
        self.box(LEFT, 22, 26, 3, "#5BD6C8")
        self.text(71, 27, "CCQI   /   QUALIDADE OPERACIONAL", 9, "#8CE2D6", True)
        self.text(RIGHT, 27, "DADOS SINTÉTICOS", 9, WHITE, True, True)
        self.text(LEFT, 62, title, 24, WHITE, True)
        self.text(LEFT, 87, scope, 10, WHITE, limit=BODY)
        self.box(LEFT, 794, BODY, 1, RULE)
        self.text(LEFT, 814, "Contact Center Quality Intelligence   /   Simulação independente", 9, GRAY)
        self.text(RIGHT, 814, f"{page:02d}   /   {total:02d}", 9, TEAL, True, True)


def overview(s, frame, ranking):
    k = kpis(frame)
    n, m = k["interactions"], k["audited"]
    critical = int(frame.critical_failure.sum())
    diff = None if not m else k["qa"] - TARGET_QA
    if not m:
        headline = "Sem monitorias no período selecionado"
    elif abs(diff) < .005:
        headline = "QA médio alinhado à meta"
    else:
        direction = "acima" if diff > 0 else "abaixo"
        headline = f"QA médio {fmt(abs(diff), ' p.p.')} {direction} da meta"
    s.text(LEFT, 140, headline, 18, NAVY, True)
    s.text(LEFT, 162, f"{n} interações   /   {m} monitorias principais   /   Meta de qualidade de {TARGET_QA:.0f}%", 11, GRAY)
    tiles = [("QA médio", "qa", "Nota final média"), ("Cobertura", "coverage", f"{m} de {n} interações"),
             ("Aprovação", "pass_rate", f"{int((frame.final_score >= TARGET_QA).sum())} de {m} monitorias"),
             ("Falhas críticas", "critical_rate", f"{critical} de {m} monitorias")]
    for i, (label, key, note) in enumerate(tiles):
        x = LEFT + i*133
        s.box(x, 182, 124, 86)
        s.text(x+10, 202, label, 10, GRAY, True)
        s.text(x+10, 231, fmt(k[key]), 19, TEAL if i == 0 else NAVY, True)
        s.text(x+10, 254, note, 9, GRAY)
    s.text(LEFT, 302, "Qualidade por canal", 15, NAVY, True)
    s.text(RIGHT, 302, "A marca vertical indica a meta", 9, GRAY, right=True)
    for i, (channel, group) in enumerate(frame.groupby("channel", sort=True)):
        row = kpis(group)
        y = 333 + i*32
        s.text(LEFT, y, channel, 11, NAVY, True)
        s.box(120, y-10, 260, 11, RULE)
        if row["qa"] is not None:
            s.box(120, y-10, 2.6*row["qa"], 11, TEAL)
        s.box(120+2.6*TARGET_QA, y-14, 1.6, 19, NAVY)
        s.text(457, y, fmt(row["qa"]), 10, NAVY, True, True)
        s.text(RIGHT, y, f'{row["audited"]} monitorias', 9, GRAY, right=True)
    s.text(LEFT, 437, "Experiência e operação", 15, NAVY, True)
    for i, (name, key, note) in enumerate([
        ("Satisfação", "csat", f'{k["csat_n"]} respostas'),
        ("Primeiro contato", "fcr", "Resolução no contato"),
        ("Prazo", "sla", "Dentro do SLA"),
        ("Duração média", "aht", "Por interação")]):
        x = LEFT + i*133
        s.box(x, 452, 124, 1, RULE)
        s.text(x, 471, name, 10, GRAY)
        s.text(x, 495, fmt(k[key], " min" if key == "aht" else "%"), 15, NAVY, True)
        s.text(x, 512, note, 9, GRAY)
    s.text(LEFT, 552, "Prioridades para a liderança", 15, NAVY, True)
    if not m:
        items = ["Selecionar uma amostra de atendimentos do período e registrar as avaliações principais.",
                 "Verificar a cobertura por equipe e canal antes de interpretar a qualidade."]
    else:
        top = ranking.iloc[0]
        items = [f"Revisar as evidências das falhas críticas ({critical} monitorias zeradas) e calibrar os critérios de segurança e procedimento antes de orientar a equipe."
                 if critical else "Manter a revisão dos critérios críticos. Nenhuma avaliação recebeu zero por falha crítica neste recorte."]
        if top.nonconformities:
            items.append(f'Investigar “{top.criterion}” ({top.nonconformities} desvios em {top.applicable} avaliações aplicáveis). Validar a hipótese nos registros e repetir a medição em uma amostra comparável.')
        else:
            items.append("Manter a amostragem por canal. Nenhum desvio foi registrado nas avaliações aplicáveis.")
    for i, item in enumerate(items):
        y = 580+i*56
        s.text(LEFT, y, f"0{i+1}", 11, TEAL, True)
        s.paragraph(LEFT+30, y, item, BODY-34)
    s.box(LEFT, 693, BODY, 82)
    s.text(LEFT+14, 713, "Como interpretar", 10, TEAL, True)
    s.paragraph(LEFT+14, 733, "A média usa apenas a avaliação principal. Uma falha crítica zera a nota final. A aprovação considera notas iguais ou superiores à meta. A satisfação usa respostas 4 ou 5 de 5. Uma base pequena limita a comparação entre canais.", BODY-28, 9.5)


def criteria(s, ranking):
    total = int(ranking.nonconformities.sum())
    s.text(LEFT, 140, f"Desvios por critério   /   {total} ocorrências", 15, NAVY, True)
    s.text(LEFT, 161, "Um atendimento pode ter vários desvios. A taxa exclui itens não aplicáveis.", 10, GRAY)
    s.box(LEFT, 177, BODY, 25, NAVY)
    for x, label in [(46, "Critério"), (314, "Desvios"), (390, "Aplicáveis"), (465, "Taxa"), (548, "Acumulado")]:
        s.text(x, 194, label, 9, WHITE, True, x != 46)
    for i, row in enumerate(ranking.itertuples()):
        y = 219+i*23
        if i % 2 == 0:
            s.box(LEFT, y-16, BODY, 23)
        s.text(46, y, row.criterion, 10)
        s.text(314, y, row.nonconformities, 10, TEAL, True, True)
        s.text(390, y, row.applicable, 10, right=True)
        s.text(465, y, fmt(row.rate), 10, right=True)
        s.text(548, y, fmt(row.cumulative_pct) if total else "—", 10, GRAY, right=True)
    if total:
        highest = ranking.loc[ranking.rate.idxmax()]
        summary = (f'Maior taxa observada em “{highest.criterion}” ({highest.nonconformities} de {highest.applicable}). '
                   "Compare os denominadores antes de priorizar pelo percentual.")
    else:
        summary = "Sem desvios para ordenar. Uma taxa sem base indica ausência de avaliações aplicáveis."
    s.paragraph(LEFT, 412, summary, BODY, 10)


def plan_card(s, y, plan):
    s.box(LEFT, y, BODY, 116, PAPER)
    s.box(LEFT, y, 3, 116, TEAL)
    x = LEFT + 13
    s.text(x, y+19, f'#{plan["id"]}   {plan["title"]}', 11, NAVY, True, limit=380)
    s.text(RIGHT-12, y+19, plan["status"], 9, TEAL, True, True)
    due = date.fromisoformat(plan["due_date"]).strftime("%d/%m/%Y")
    s.text(x, y+38, f'{LABELS[plan["criterion"]]}   /   {plan["owner"]}', 9, GRAY, limit=370)
    s.text(RIGHT-12, y+38, f"Prazo {due}", 9, GRAY, right=True)
    if pd.isna(plan.get("problem")):
        s.text(x, y+60, "Hipótese a validar", 9, TEAL, True)
        s.text(x, y+77, plan["hypothesis"].removeprefix("Hipótese: "), 10, limit=BODY-28)
        s.text(x, y+100, "Completar o 5W2H e definir a meta antes de medir a eficácia.", 10, NAVY, True)
    else:
        s.text(x, y+58, f'Canal · {plan["channel"]}    /    Equipe · {plan["team"]}    /    Meta máxima de desvios · {fmt(plan["target"])}', 9.5)
        s.text(x, y+79, plan["result"], 10, TEAL, True)
        if pd.notna(plan.get("after_n")):
            for i, (label, key) in enumerate([("Antes","before"), ("Depois","after")]):
                start, end = [date.fromisoformat(plan[key+t]).strftime("%d/%m/%Y") for t in ("_start","_end")]
                s.text(x+i*250, y+100, f'{label} {start} a {end} · {fmt(plan[key+"_rate"])} (n={int(plan[key+"_n"])})', 8.8)
        else:
            s.text(x, y+100, plan["method"], 10, limit=BODY-28)


def executive_pdf(frame, ratings, plans, start, end, channels, teams):
    if frame.empty:
        raise ValueError("Selecione um período com interações.")
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1)
    canvas.setTitle("CCQI | Relatório executivo de qualidade")
    canvas.setAuthor("Contact Center Quality Intelligence")
    sheet = Sheet(canvas)
    ranking = pareto(ratings, frame.id)
    records = plans.to_dict("records")
    total = 2 + (max(len(records)-2, 0)+4)//5
    scope = f'{start:%d/%m/%Y} a {end:%d/%m/%Y}    /    {", ".join(channels)}    /    {", ".join(teams)}'
    sheet.header("Relatório executivo de qualidade", scope, 1, total)
    overview(sheet, frame, ranking)
    canvas.showPage()
    sheet.header("Desvios e planos de ação", scope, 2, total)
    criteria(sheet, ranking)
    for page in range(2, total+1):
        if page == 2:
            y, chunk = 472, records[:2]
        else:
            sheet.header("Planos de ação", "Acompanhamento global da operação", page, total)
            offset = 2 + 5*(page-3)
            y, chunk = 137, records[offset:offset+5]
        sheet.text(LEFT, y, "Acompanhamento global", 15, NAVY, True)
        sheet.text(LEFT, y+19, "Os planos usam seus próprios filtros e períodos. A comparação antes e depois não comprova causalidade.", 9.5, GRAY)
        if not chunk:
            sheet.text(LEFT, y+59, "Nenhum plano cadastrado.")
        for i, plan in enumerate(chunk):
            plan_card(sheet, y+32+i*124, plan)
        canvas.showPage()
    canvas.save()
    return buffer.getvalue()
