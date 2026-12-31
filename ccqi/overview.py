"""Resumo executivo com os denominadores da seleção atual."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .analytics import kpis
from .scoring import TARGET_QA

TEAL = "#00736e"
RUST = "#a44618"


def percent(value):
    return "—" if pd.isna(value) else f"{value:.2f}%".replace(".", ",")


def balance(value):
    if pd.isna(value):
        return "Sem monitorias", "neutral"
    diff = round(value - TARGET_QA, 2)
    if not diff:
        return "Na meta", "good"
    direction = "acima" if diff > 0 else "abaixo"
    return f"{abs(diff):.2f} p.p. {direction}".replace(".", ",", 1), "good" if diff > 0 else "low"


def cards(frame, audits):
    k = kpis(frame)
    delta, tone = balance(k["qa"])
    n, total = k["audited"], k["interactions"]
    passed = int((audits.final_score >= TARGET_QA).sum())
    critical = int(audits.critical_failure.sum())
    values = [
        ("QA médio", percent(k["qa"]), delta, tone),
        ("Falhas críticas", percent(k["critical_rate"]), f"{critical} de {n} monitorias", "low" if critical else "neutral"),
        ("Aprovação", percent(k["pass_rate"]), f"{passed} de {n} monitorias", "neutral"),
        ("Cobertura", percent(k["coverage"]), f"{n} de {total} interações", "neutral"),
    ]
    body = "".join(
        f'<div class="cc-card {color}"><span>{label}</span><strong>{value}</strong><small>{note}</small></div>'
        for label, value, note, color in values
    )
    st.markdown(f'<div class="cc-grid">{body}</div>', unsafe_allow_html=True)
    return k


def render(frame, audits, chart):
    k = cards(frame, audits)
    if not audits.empty:
        left, right = st.columns([1.4, 1])
        with left:
            st.subheader("Evolução diária do QA")
            daily = audits.groupby("date").final_score.agg(["mean", "size"])
            fig = go.Figure(go.Scatter(
                x=daily.index, y=daily["mean"], mode="lines+markers",
                line=dict(color=TEAL, width=2.5), marker=dict(size=6),
                customdata=daily["size"],
                hovertemplate="%{x|%d/%m} · %{y:.2f}%<br>Monitorias: %{customdata}<extra></extra>",
            ))
            fig.add_hline(y=TARGET_QA, line_color=RUST, line_dash="dash", line_width=2)
            fig.update_xaxes(type="date", tickformat="%d/%m", nticks=5)
            if len(daily) == 1:
                fig.update_xaxes(tickvals=list(daily.index), tickmode="array")
            fig.update_yaxes(range=[0, 105], ticksuffix="%", dtick=25)
            chart(fig, 242)
            st.caption(f"Linha tracejada · meta de {TARGET_QA:.0f}%. Apenas dias com monitoria.")
        with right:
            st.subheader("QA por canal")
            groups = audits.groupby("channel").final_score.agg(["mean", "size"]).sort_values("mean")
            bars = go.Figure(go.Bar(
                y=groups.index, x=groups["mean"], orientation="h",
                marker_color=[TEAL if v >= TARGET_QA else RUST for v in groups["mean"]],
                customdata=groups["size"], text=[percent(v) for v in groups["mean"]],
                textposition="auto", insidetextanchor="middle", insidetextfont_color="white",
                hovertemplate="%{y} · %{text}<br>Monitorias: %{customdata}<extra></extra>",
            ))
            bars.update_xaxes(range=[0, 100], ticksuffix="%", dtick=25)
            bars.update_yaxes(autorange="reversed", automargin=True)
            bars.update_layout(bargap=.4)
            chart(bars, 242)
            below = groups[groups["mean"] < TARGET_QA]
            if below.empty:
                st.caption("Todos os canais com monitorias atingiram a meta.")
            else:
                st.caption("Abaixo da meta · " + " · ".join(f"{c} ({r['size']:.0f} monitorias)" for c, r in below.iterrows()))
        st.subheader("Desempenho por equipe")
        team = pd.DataFrame([{"Equipe": name, **kpis(group)} for name, group in frame.groupby("team")])
        team = team.sort_values("qa", na_position="last")
        team["Saldo (p.p.)"] = team.qa - TARGET_QA
        fields = {"Equipe":"Equipe", "qa":"QA %", "Saldo (p.p.)":"Saldo (p.p.)", "critical_rate":"Críticas %",
                  "audited":"Monitorias", "interactions":"Interações", "coverage":"Cobertura %",
                  "pass_rate":"Aprovação %", "csat":"CSAT %", "sla":"SLA %", "fcr":"FCR %"}
        st.dataframe(team[list(fields)].rename(columns=fields).round(2), hide_index=True, width="stretch")
        st.caption("Equipes em ordem crescente de QA. O saldo compara a média com a meta em pontos percentuais. A segunda leitura não altera a nota principal.")
    elif not frame.empty:
        st.info("Nenhuma monitoria neste recorte. Acesse Monitoria para avaliar um atendimento.")
    if not frame.empty:
        st.subheader("Experiência e atendimento")
        for col, (label, key, help_text) in zip(st.columns(3), [
            ("CSAT", "csat", f"Notas 4 ou 5 entre {k['csat_n']} respostas."),
            ("SLA", "sla", "Interações dentro do prazo."),
            ("FCR", "fcr", "Resolução no primeiro contato."),
        ]):
            col.metric(label, percent(k[key]), help=help_text)
