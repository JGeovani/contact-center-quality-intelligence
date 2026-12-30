"""Recria o projeto PBIP com a amostra sintética versionada. Execute na raiz do CCQI."""
import base64
import csv
import json
import sys
import uuid
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from ccqi.scoring import RUBRIC, TARGET_QA

BASE = "https://developer.microsoft.com/json-schemas/fabric/"
DEF = "item/report/definition/"
REPORT = "CCQI.Report/definition/"
MODEL = "CCQI.SemanticModel/"
PERCENT = "0.00%"
NUM = "#,0"


def write(path, data, schema=None):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if schema:
        data = {"$schema": BASE + schema + "/schema.json", **data}
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read(name):
    with (ROOT.parent / "data" / f"demo_{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


SHORT = {"security": "Segurança", "sop": "Procedimento", "understanding": "Compreensão",
         "accuracy": "Precisão", "empathy": "Comunicação", "documentation": "Registro",
         "closure": "Encerramento", "escalation": "Escalonamento"}


def source():
    audits = read("audits")
    primary = {r["interaction_id"]: r for r in audits if r["kind"] == "primary"}
    cal = {r["interaction_id"]: r for r in audits if r["kind"] == "calibration"}
    assert len(primary) + len(cal) == len(audits) and cal.keys() <= primary.keys()
    rating = {(r["audit_id"], r["criterion"]): float(r["value"]) if r["value"] else None
              for r in read("ratings")}
    calls, details = [], []
    for row in read("interactions"):
        ident = row["id"]
        a, b = primary.get(ident), cal.get(ident)
        calls.append([ident, row["occurred_at"][:10], row["channel"], row["team"], row["reason"],
                      int(row["sla_met"]), int(row["fcr"]), int(row["duration_seconds"]),
                      int(float(row["csat"])) if row["csat"] else None,
                      float(a["final_score"]) if a else None, int(a["critical_failure"]) if a else None,
                      float(b["final_score"]) if b else None])
        if a:
            for c in RUBRIC:
                v = rating[a["id"], c.key]
                w = rating[b["id"], c.key] if b else None
                details.append([ident, c.key, v, w, int(v < 1) if v is not None else None,
                                int(v == w) if v is not None and w is not None else None])
    return calls, details, [[c.key, c.name, "Sim" if c.critical else "Não", SHORT[c.key]] for c in RUBRIC]


def measure(name, expr, fmt=NUM):
    return dict(name=name, expression=expr, formatString=fmt)


def table(name, spec, rows, measures):
    types = {"s": ("string", "type text"), "i": ("int64", "Int64.Type"),
             "f": ("double", "type number"), "d": ("dateTime", "type date")}
    cols, transforms = [], []
    for field, key in spec:
        datatype, mtype = types[key]
        col = dict(name=field, dataType=datatype, sourceColumn=field, summarizeBy="none")
        if key == "d":
            col["formatString"] = "dd/MM/yyyy"
        cols.append(col)
        transforms.append('{"' + field + '", ' + mtype + '}')
    payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode()
    raw = base64.b64encode(payload).decode()
    code = '" & "'.join(raw[i:i+16000] for i in range(0, len(raw), 16000))
    names = "{" + ", ".join('"' + c[0] + '"' for c in spec) + "}"
    expression = ["let", f'    Binario = Binary.FromText("{code}", BinaryEncoding.Base64),',
                  "    Linhas = Json.Document(Binario),",
                  f"    Dados = Table.FromRows(Linhas, {names}),",
                  '    Tipos = Table.TransformColumnTypes(Dados, {' + ", ".join(transforms) + '}, "en-US")',
                  "in", "    Tipos"]
    return dict(name=name, columns=cols, measures=measures,
                partitions=[dict(name=name, mode="import", source=dict(type="m", expression=expression))])


def model():
    calls, details, criteria = source()
    main = table("Atendimentos", [
        ("ID", "s"), ("Data", "d"), ("Canal", "s"), ("Equipe", "s"), ("Motivo", "s"),
        ("NoPrazo", "i"), ("Resolvido", "i"), ("Segundos", "i"), ("Satisfacao", "i"),
        ("Nota", "f"), ("Critica", "i"), ("SegundaNota", "f")], calls, [
        measure("Interações", "COUNTROWS(Atendimentos)"),
        measure("Monitorias", "COALESCE(COUNT(Atendimentos[Nota]), 0)"),
        measure("Cobertura", "DIVIDE([Monitorias], [Interações])", PERCENT),
        measure("QA médio", "DIVIDE(AVERAGE(Atendimentos[Nota]), 100)", PERCENT),
        measure("Meta QA", f"IF([Monitorias] > 0, {TARGET_QA/100:g})", PERCENT),
        measure("Aprovação", f"DIVIDE(COUNTROWS(FILTER(Atendimentos, Atendimentos[Nota] >= {TARGET_QA:g})) + 0, [Monitorias])", PERCENT),
        measure("Falhas críticas", "DIVIDE(SUM(Atendimentos[Critica]), [Monitorias])", PERCENT),
        measure("CSAT", "DIVIDE(COUNTROWS(FILTER(Atendimentos, Atendimentos[Satisfacao] >= 4)) + 0, COUNT(Atendimentos[Satisfacao]))", PERCENT),
        measure("FCR", "AVERAGE(Atendimentos[Resolvido])", PERCENT),
        measure("SLA", "AVERAGE(Atendimentos[NoPrazo])", PERCENT),
        measure("TMA em min", "DIVIDE(AVERAGE(Atendimentos[Segundos]), 60)", "0.00"),
        measure("Calibrações", "COALESCE(COUNT(Atendimentos[SegundaNota]), 0)"),
        measure("QA dos pares", "DIVIDE(AVERAGEX(FILTER(Atendimentos, NOT ISBLANK(Atendimentos[SegundaNota])), Atendimentos[Nota]), 100)", PERCENT),
        measure("QA da segunda leitura", "DIVIDE(AVERAGE(Atendimentos[SegundaNota]), 100)", PERCENT)])
    main["measures"].extend([
        measure("Saldo QA", "IF([Monitorias] > 0, ROUND(100 * ([QA médio] - [Meta QA]), 2))",
                "+0.00;-0.00;0.00"),
        measure("Diferença dos pares", "IF([Calibrações] > 0, ROUND(100 * ([QA da segunda leitura] - [QA dos pares]), 2))",
                "+0.00;-0.00;0.00"),
        dict(name="Posição da meta", expression=(
            'VAR Saldo = [Saldo QA] RETURN SWITCH(TRUE(), ISBLANK(Saldo), "Sem base", '
            'Saldo = 0, "Na meta", FORMAT(ABS(Saldo), "0.00", "pt-BR") & '
            'IF(Saldo < 0, " p.p. abaixo", " p.p. acima"))')),
        dict(name="Cor da meta", isHidden=True, expression=(
            'SWITCH(TRUE(), ISBLANK([Saldo QA]), "#38556A", [Saldo QA] < 0, "#A23D18", "#006A60")'))
    ])
    items = table("Itens", [("Atendimento", "s"), ("Chave", "s"), ("Principal", "f"),
                            ("Segunda", "f"), ("Desvio", "i"), ("Acordo", "i")], details, [
        measure("Aplicáveis", "COUNT(Itens[Principal])"),
        measure("Desvios", "SUM(Itens[Desvio])"),
        measure("Taxa de desvio", "DIVIDE([Desvios], [Aplicáveis])", PERCENT),
        measure("Comparáveis", "COUNT(Itens[Acordo])"),
        measure("Concordância", "AVERAGE(Itens[Acordo])", PERCENT),
        measure("Divergências", "IF([Comparáveis] > 0, [Comparáveis] - SUM(Itens[Acordo]))")])
    dim = table("Criterios", [("Chave", "s"), ("Critério", "s"), ("Crítico", "s"), ("Rótulo", "s")], criteria, [])
    relations = [dict(name=str(uuid.uuid5(uuid.NAMESPACE_URL, "ccqi/" + col)), fromTable="Itens",
                      fromColumn=col, toTable=dest, toColumn=key, crossFilteringBehavior="oneDirection")
                 for col, dest, key in [("Atendimento", "Atendimentos", "ID"), ("Chave", "Criterios", "Chave")]]
    write(MODEL+"model.bim", dict(name="CCQI", compatibilityLevel=1600,
          model=dict(culture="pt-BR", sourceQueryCulture="pt-BR", defaultPowerBIDataSourceVersion="powerBI_V3",
                     tables=[main, items, dim], relationships=relations,
                     annotations=[dict(name="__PBI_TimeIntelligenceEnabled", value="0")])))



def literal(v):
    if isinstance(v, str):
        v = "'" + v.replace("'", "''") + "'"
    elif isinstance(v, bool):
        v = str(v).lower()
    else:
        v = str(v) + "D"
    return {"expr": {"Literal": {"Value": v}}}


def color(v):
    return {"solid": {"color": literal(v)}}


def props(**kwargs):
    return [{"properties": kwargs}]


def project():
    write("CCQI.pbip", {"version": "1.0", "artifacts": [{"report": {"path": "CCQI.Report"}}],
                        "settings": {"enableAutoRecovery": True}}, "pbip/pbipProperties/1.0.0")
    write(MODEL+"definition.pbism", dict(version="1.0", settings={}), "item/semanticModel/definitionProperties/1.0.0")
    write("CCQI.Report/definition.pbir", dict(version="4.0", datasetReference={
        "byPath": {"path": "../CCQI.SemanticModel"}}), "item/report/definitionProperties/2.0.0")
    write(REPORT+"version.json", dict(version="2.0.0"), DEF+"versionMetadata/1.0.0")
    write(REPORT+"report.json", dict(settings={"locale": "pt-BR"}, themeCollection={"baseTheme": {
        "name": "CY24SU06", "reportVersionAtImport": {"visual": "2.1.0", "page": "2.0.0", "report": "3.3.0"},
        "type": "SharedResources"}}), DEF+"report/3.3.0")
    pages = ["cc010000000000000001", "cc020000000000000002"]
    write(REPORT+"pages/pages.json", dict(pageOrder=pages, activePageName=pages[0]), DEF+"pagesMetadata/1.0.0")
    db = json.loads((ROOT/MODEL/"model.bim").read_text(encoding="utf-8"))
    fields = {f["name"]: (t["name"], kind) for t in db["model"]["tables"]
              for key, kind in [("columns", "Column"), ("measures", "Measure")] for f in t[key]}

    def projection(field):
        table_name, kind = fields[field]
        obj = {"Expression": {"SourceRef": {"Entity": table_name}}, "Property": field}
        return dict(field={kind: obj}, queryRef=f"{table_name}.{field}", nativeQueryRef=field)

    navy, teal = "#102F45", "#006E69"
    for number, page in enumerate(pages):
        directory = REPORT + "pages/" + page + "/"
        title = ["Visão executiva", "Desvios e calibração"][number]
        write(directory+"page.json", dict(name=page, displayName=title, width=1280, height=800,
            displayOption="FitToPage", objects={"background": props(color=color("#F0F5F7"),
            transparency=literal(0))}), DEF+"page/2.0.0")
        sequence = []

        def visual(kind, bounds, caption, roles=None, sort=None, accent=teal, font=24):
            idx = len(sequence)
            name = f"cc{number+1:02d}{idx+1:016d}"
            sequence.append(name)
            x, y, width, height = bounds
            config = {"background": props(show=literal(True), color=color(white), transparency=literal(0))}
            obj = dict(visualType=kind, visualContainerObjects=config)
            if kind == "textbox":
                config["background"] = props(show=literal(True), color=color(navy), transparency=literal(0))
                lines = [(caption, "18pt", "#FFFFFF"), (subtitle, "10pt", "#9FE4DD")]
                obj["objects"] = {"general": props(paragraphs=[{"textRuns": [
                    {"value": line, "textStyle": {"fontSize": sz, "color": col, "fontFamily": "Segoe UI"}}]}
                    for line, sz, col in lines])}
            else:
                state = {key: {"projections": [projection(f) for f in cols]} for key, cols in roles.items()}
                obj["query"] = {"queryState": state}
                if sort:
                    obj["query"]["sortDefinition"] = {"sort": [
                        dict(field=projection(sort[0])["field"], direction=sort[1])]}
                config["title"] = props(show=literal(True), text=literal(caption),
                                        fontColor=color(navy), fontSize=literal(12), bold=literal(True))
                if kind == "slicer":
                    obj["objects"] = {"data": props(mode=literal("Dropdown")),
                                      "header": props(show=literal(False))}
                elif kind == "card":
                    ink = color(accent)
                    if roles["Values"][0] == "Posição da meta":
                        ink = {"solid": {"color": {"expr": projection("Cor da meta")["field"]}}}
                        config["background"] = props(show=literal(True), color=color("#F8FAFC"), transparency=literal(0))
                    obj["objects"] = {"categoryLabels": props(show=literal(False)),
                                      "labels": props(color=ink, fontSize=literal(font),
                                                      labelDisplayUnits=literal(1))}
                elif kind == "tableEx":
                    obj["objects"] = {
                        "grid": props(rowPadding=literal(6 if number else 5), gridVertical=literal(False),
                                      gridHorizontal=literal(True), gridHorizontalColor=color("#D9E5EB")),
                        "columnHeaders": props(fontColor=color(white), backColor=color(navy),
                                               fontSize=literal(10 if number else 11), wordWrap=literal(True)),
                        "values": props(fontSize=literal(10 if number else 11), fontColorPrimary=color(navy),
                                        backColorPrimary=color(white), backColorSecondary=color("#F1F7F8")),
                        "total": props(totals=literal(True), fontColor=color(navy),
                                       backColor=color("#D7EDEA"), fontSize=literal(11))}
                elif kind in ("lineChart", "clusteredBarChart"):
                    obj["objects"] = {
                        "categoryAxis": props(showAxisTitle=literal(False), labelColor=color(navy), fontSize=literal(10)),
                        "valueAxis": props(showAxisTitle=literal(False), labelColor=color("#435D70"),
                                           start=literal(0), **({"end": literal(1)} if not number else {}))}
                    if kind == "lineChart":
                        obj["objects"]["dataPoint"] = [
                            {"selector": {"metadata": projection(field)["queryRef"]},
                             "properties": {"fill": color(ink)}}
                            for field, ink in [("QA médio", teal), ("Meta QA", "#AF501C")]]
                    else:
                        obj["objects"].update(dataPoint=props(defaultColor=color(accent)),
                                              labels=props(show=literal(True), labelDisplayUnits=literal(1),
                                                           fontSize=literal(10)))
            write(directory+"visuals/"+name+"/visual.json", dict(name=name, visual=obj,
                position=dict(x=x, y=y, width=width, height=height, z=idx*1000, tabOrder=idx*1000)),
                DEF+"visualContainer/2.1.0")

        white = "#FFFFFF"
        subtitle = ["Novembro de 2026    /    Dados sintéticos    /    Meta de qualidade de 90%    /    Notas principais",
                    "Novembro de 2026    /    Dados sintéticos    /    Filtre CC-0024 para comparar as duas leituras"][number]
        visual("textbox", (0, 0, 1280, 74), "CCQI    /    " + title)
        for i, col in enumerate(["Canal", "Equipe", "Data" if not number else "ID"]):
            visual("slicer", (20+i*418, 86, 404, 75), col if col != "ID" else "Atendimento", {"Values": [col]})

        def card(x, w, name, caption, ink=navy, size=23):
            visual("card", (x, 174, w, 100), caption, {"Values": [name]}, accent=ink, font=size)

        rust = "#A23D18"
        if not number:
            card(20, 183, "QA médio", "QA médio", teal, 26)
            card(215, 235, "Posição da meta", "Meta de 90%", navy, 16)
            card(462, 186, "Falhas críticas", "Falhas críticas", rust)
            card(660, 192, "Cobertura", "Cobertura", teal)
            card(864, 192, "Monitorias", "Monitorias")
            card(1068, 192, "Interações", "Interações")
            visual("lineChart", (20, 287, 756, 270), "Evolução diária do QA",
                   {"Category": ["Data"], "Y": ["QA médio", "Meta QA"]}, ("Data", "Ascending"))
            visual("clusteredBarChart", (790, 287, 470, 270), "QA por canal  /  Meta de 90%",
                   {"Category": ["Canal"], "Y": ["QA médio"]}, ("QA médio", "Descending"))
            visual("tableEx", (20, 570, 1240, 214), "Desempenho por equipe  /  Saldo QA em pontos percentuais frente à meta",
                   {"Values": ["Equipe", "Interações", "Monitorias", "Cobertura", "QA médio", "Saldo QA",
                               "Aprovação", "Falhas críticas", "CSAT", "FCR", "SLA", "TMA em min"]},
                   ("QA médio", "Ascending"))
        else:
            card(20, 166, "Calibrações", "Pares avaliados")
            card(198, 192, "QA dos pares", "QA principal", teal)
            card(402, 201, "QA da segunda leitura", "QA da 2ª leitura", teal)
            card(615, 231, "Diferença dos pares", "2ª menos 1ª (p.p.)")
            card(858, 193, "Concordância", "Concordância", teal)
            card(1063, 197, "Divergências", "Divergências", rust)
            visual("clusteredBarChart", (20, 287, 500, 497), "Desvios por critério na avaliação principal",
                   {"Category": ["Rótulo"], "Y": ["Desvios"]}, ("Desvios", "Descending"))
            for i, (field, label) in enumerate([("Desvios", "Desvios principais"),
                                              ("Aplicáveis", "Itens aplicáveis"),
                                              ("Comparáveis", "Itens comparáveis")]):
                visual("card", (534+i*246, 287, 234, 90), label, {"Values": [field]}, accent=navy, font=20)
            visual("tableEx", (534, 390, 726, 394), "Taxa de desvio e divergências por critério",
                   {"Values": ["Critério", "Aplicáveis", "Taxa de desvio", "Comparáveis", "Divergências"]},
                   ("Divergências", "Descending"))


def package():
    files = ["CCQI.pbip", "README.md", "conferencia.dax", "validar.dax", MODEL+"model.bim",
             MODEL+"definition.pbism", "CCQI.Report/definition.pbir"]
    files += [p.relative_to(ROOT).as_posix() for p in (ROOT/REPORT).rglob("*.json")]
    with ZipFile(ROOT/"CCQI-PowerBI.zip", "w") as archive:
        for name in sorted(files):
            archive.writestr(ZipInfo(name, (2026, 11, 30, 0, 0, 0)), (ROOT/name).read_bytes(),
                             compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    model()
    project()
    package()
