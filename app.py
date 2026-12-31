"""Contact Center Quality Intelligence — demonstração original de portfólio."""
import os
from pathlib import Path
from datetime import date, timedelta
import streamlit as st
import pandas as pd
from ccqi.overview import render as overview
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from ccqi import __version__
from ccqi.db import Database
from ccqi.consensus_ui import render as consensus_panel
from ccqi import improvement as imp
from ccqi.seed import seed, CASES
from ccqi.scenarios import policy
from ccqi.scoring import RUBRIC, RUBRIC_VERSION, TARGET_QA, LEVELS, score, agreement, feedback_suggestion
from ccqi.analytics import kpis, pareto, sample_interactions, calibration_summary

st.set_page_config(page_title="Contact Center Quality Intelligence",page_icon="📊",layout="wide")
st.markdown("""
<style>
[data-testid="stAppViewContainer"]{background:#f7f9fc;}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #e3e8ef;}
[data-testid="stMetric"]{background:white;border:1px solid #e2e8f0;border-radius:14px;padding:15px 18px;box-shadow:0 2px 6px #172b4d07;}
[data-testid="stMetricLabel"]{font-weight:600;color:#52657a;}
[data-testid="stMetricValue"]{font-weight:750;color:#172b4d;}
[data-testid="stDataFrame"]{border:1px solid #e2e8f0;border-radius:10px;}
[data-testid="stMain"] [data-testid="stMainBlockContainer"] {
    width:100%; max-width:1440px; box-sizing:border-box; margin-inline:auto;
    padding:4rem clamp(1rem,2.4vw,3.5rem) 2rem;
}
@media(max-width: 640px) {
    .cc-banner {padding:16px !important;}
    .cc-banner h1 {font-size:1.55rem !important;}
}
h1,h2,h3{letter-spacing:-.025em;color:#192e45;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2{color:#192e45;}
.cc-banner{background:#102b40;color:#fff;padding:15px 22px;border-radius:12px;margin-bottom:0;box-shadow:0 5px 16px #122b4015;}
.cc-banner small{color:#bee8e4;font-weight:600;letter-spacing:.07em;}
.cc-banner h1{color:#fff;margin:4px 0 6px;padding:0;font-size:1.7rem;line-height:1.15;}
.cc-banner p{color:#dbe9ef;margin:0;font-size:.96rem;}
.cc-section{margin-top:8px;font-weight:650;color:#3c536a;}

[data-testid="stMainBlockContainer"]{container-type:inline-size}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:5px 10px;border-radius:7px;width:100%}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#def2ef;color:#005a57}
[data-testid="stMetricValue"]{font-size:clamp(1.3rem,2.3vw,1.9rem)}
[data-testid="stPlotlyChart"]{background:white;border-radius:12px;overflow:hidden}
[data-testid="stMain"] h3{font-size:1.12rem;padding:0.45rem 0 0.55rem}
.cc-grid{margin:14px 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.cc-card{background:white;border:1px solid #dae4eb;border-radius:12px;padding:14px 16px;color:#112f43}
.cc-card span,.cc-card small{display:block;font-size:.9rem;font-weight:600}
.cc-card small{color:#485f71;font-size:.82rem;font-weight:500}
.cc-card strong{line-height:1.45;font-size:clamp(1.45rem,3cqw,2rem);font-variant-numeric:tabular-nums}
.cc-card.low strong,.cc-card.low small{color:#a44618}
.cc-card.good strong,.cc-card.good small{color:#00736e}
@container(max-width:740px){.cc-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.cc-card{padding:10px}}
@container(max-width:300px){.cc-grid{grid-template-columns:1fr}}
</style>
""",unsafe_allow_html=True)
ROOT=Path(__file__).resolve().parent
demo_database = globals().get("DEMO_DATABASE")
db = Database(demo_database or os.getenv("CCQI_DB_PATH", str(ROOT / "data" / "ccqi_v02.sqlite")))
db.initialize()
if not db.has_data():
    with st.spinner("Preparando a operação simulada..."):
        seed(db)
all_data=db.interactions()
all_data["date"]=pd.to_datetime(all_data.occurred_at).dt.date
ratings=db.all_ratings()
RUBRIC_MAP={c.key:c for c in RUBRIC}
CHANNELS=["Telefone","Chat","E-mail"]
PALETTE=["#087D82","#3D6C9C","#DC9755","#9DB5C7"]
NAV=["Visão geral","Monitoria","Calibração","Melhoria contínua","Relatórios","Estudos de caso"]

with st.sidebar:
    st.markdown("### CCQI")
    st.caption(f"Contact Center Quality Intelligence · v{__version__}")
    page=st.radio("Navegação",NAV,label_visibility="collapsed",key="navigation")
    st.divider()
    fixed = page == "Estudos de caso"
    if fixed:
        st.caption("Os estudos usam a base original. Os filtros ficam disponíveis nas demais páginas.")
    st.markdown("**Filtros da operação**")
    min_date,max_date=min(all_data["date"]),max(all_data["date"])
    def reset_filters():
        st.session_state.period = (min_date, max_date)
        st.session_state.channels = CHANNELS.copy()
        st.session_state.teams = sorted(all_data.team.unique())
    period=st.date_input("Período",key="period",disabled=fixed,format="DD/MM/YYYY",value=(min_date,max_date),min_value=min_date,max_value=max_date)
    if isinstance(period,(tuple,list)) and len(period)==2:
        start,end=period
    else:
        start=end=period[0] if isinstance(period,(tuple,list)) and period else min_date
    channels=st.multiselect("Canal",CHANNELS,default=CHANNELS,key="channels",disabled=fixed)
    teams=st.multiselect("Equipes",sorted(all_data.team.unique()),default=sorted(all_data.team.unique()),key="teams",disabled=fixed)
    st.button("Restaurar filtros",on_click=reset_filters,disabled=fixed,width="stretch")
    st.divider()
    st.markdown("**Ambiente de demonstração**")
    if demo_database:
        st.info("Suas alterações ficam nesta sessão. Exporte os resultados antes de recarregar a página.")
    st.caption("Operação fictícia · dados sintéticos · rubrica 1.0")
    st.caption("Não afiliado à Concentrix. Não utilizar dados reais de clientes.")

filtered=all_data[(all_data.date>=start)&(all_data.date<=end)&all_data.channel.isin(channels)&all_data.team.isin(teams)].copy()
ids=filtered.id.tolist()
filtered_audits=filtered[filtered.audit_id.notna()].copy()
if not fixed and page!="Melhoria contínua" and filtered.empty:
    st.warning("Nenhuma interação corresponde aos filtros. Ajuste o período, canais ou equipes.")
def pct(v): return "—" if v is None or pd.isna(v) else f"{v:.1f}%".replace(".",",")
def num(v): return "—" if v is None or pd.isna(v) else f"{v:.1f}".replace(".",",")
def heading(title,sub):
    st.markdown(f'<div class="cc-banner"><small>DADOS SINTÉTICOS · {start:%d/%m/%Y} – {end:%d/%m/%Y}</small><h1>{title}</h1><p>{sub}</p></div>',unsafe_allow_html=True)
def chart(fig,height=320):
    fig.update_layout(height=height,margin=dict(l=54,r=28,t=18,b=40),paper_bgcolor="white",
      plot_bgcolor="white",font=dict(family="Arial",color="#263b50",size=12),
      hoverlabel=dict(bgcolor="white"),legend=dict(orientation="h",y=-.18,x=0),colorway=PALETTE)
    fig.update_xaxes(showgrid=False,automargin=True)
    fig.update_yaxes(automargin=True,gridcolor="#e7edf3",zerolinecolor="#e7edf3")
    fig.update_layout(separators=",.")
    st.plotly_chart(fig,theme=None,width="stretch",config={"displayModeBar":False})
def csv_download(label,df,filename,key,*,on_click="ignore"):
    # Evita fórmulas em campos livres abertos em planilhas.
    def safe(value):
        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + value
        return value
    st.download_button(label,data=df.map(safe).to_csv(index=False).encode("utf-8-sig"),file_name=filename,mime="text/csv",key=key,on_click=on_click)
def details(row):
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Canal",row.channel);c2.metric("Agente",row.agent)
    c3.metric("Equipe",row.team);c4.metric("SLA", "Cumprido" if row.sla_met else "Fora do prazo")
    st.caption(f"{row.id} · {row.occurred_at.replace('T',' ')} · {row.reason} · {row.duration_seconds//60}min {row.duration_seconds%60:02d}s")
    left,right=st.columns([1.5,1])
    with left:
        st.markdown("**Interação simulada**")
        st.text(row.transcript)
    with right:
        st.markdown("**Contexto operacional**")
        st.write(policy(row.reason, row.escalation_needed) if "[Sistema]" in row.record else CASES[row.reason][2])
        st.write("Escalonamento necessário: "+("Sim" if row.escalation_needed else "Não"))
        st.text(row.record)
def scorecard(row,kind,existing=None):
    prefix=f"{kind}-{row.id}"
    st.subheader("Scorecard de avaliação")
    st.caption("Conforme = 100% do peso; parcial = 50%; não conforme = 0. Falha crítica zera a nota final. N/A somente no escalonamento não aplicável.")
    selected={};notes={}
    with st.form(prefix):
        evaluator=st.text_input("Avaliador",value=existing["evaluator"] if existing else ("QA Calibração" if kind=="calibration" else "QA 04"),key=prefix+"-evaluator")
        for c in RUBRIC:
            st.markdown(f"**{c.name} · {c.weight}%**"+(" · Critério crítico" if c.critical else ""))
            st.caption(c.guidance)
            values=[1.,0.] if c.critical else [1.,.5,0.]
            if c.key=="escalation" and not row.escalation_needed:values=[None]
            current=existing["ratings"][c.key] if existing else None
            cols=st.columns([1,1.1])
            with cols[0]:
                if values==[None]:
                    selected[c.key]=None
                    st.caption("N/A · A triagem não exige encaminhamento.")
                else:
                    selected[c.key]=st.radio(c.name,values,index=values.index(current) if current in values else None,format_func=lambda x:LEVELS[x],horizontal=True,key=prefix+c.key,label_visibility="collapsed")
            with cols[1]: notes[c.key]=st.text_input("Evidência (obrigatória em desvios)",value=existing["evidence"].get(c.key,"") if existing else "",placeholder="Trecho ou observação verificável",key=prefix+c.key+"-e")
        feedback=st.text_area("Feedback e próximos passos",value=existing["feedback"] if existing else "",placeholder="Descreva o comportamento observado, impacto e orientação específica.")
        submitted=st.form_submit_button("Salvar avaliação",type="primary",width="stretch")
    if submitted:
        try:
            missing=[c.name for c in RUBRIC if selected[c.key] is None and (c.key!="escalation" or row.escalation_needed)]
            if missing:
                raise ValueError("Avalie os critérios pendentes: "+", ".join(missing)+".")
            result=db.save_audit(row.id,kind,evaluator,selected,notes,feedback)
            st.session_state["notice"]=f"Avaliação salva: {pct(result.final)}. "+("Falha crítica aplicada." if result.critical_failure else "Sem falha crítica.")
            st.rerun()
        except ValueError as e:st.error(str(e))

def critical_alert(a, label):
    failed = [c.name for c in RUBRIC if c.critical and a["ratings"][c.key] == 0]
    if failed:
        st.error(f"{label} · Falha crítica em {', '.join(failed)}. Nota bruta de {pct(a['raw_score'])} reduzida a zero.")

def result_card(a):
    cols=st.columns(3)
    cols[0].metric("QA final",pct(a["final_score"]))
    cols[1].metric("QA antes da penalidade",pct(a["raw_score"]))
    cols[2].metric("Peso aplicável",str(a["applicable_weight"])+"%")
    critical_alert(a, "Avaliação")
    if a["feedback"]:st.info(a["feedback"])
    suggestions=feedback_suggestion(a["ratings"],a["evidence"])
    if suggestions:
        with st.expander("Rascunho de feedback baseado nas evidências"):
            st.caption("Sugestão baseada em regras, não em IA. Confirme a evidência e adapte o feedback antes de utilizar.")
            for item in suggestions:
                st.markdown("**"+item["criterion"]+(" · Falha crítica" if item["critical"] else "")+"**")
                st.write("Observação registrada: "+(item["observation"] or "Sem observação registrada."))
                st.write("Orientação proposta: "+item["recommendation"])

if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))

if fixed:
    from ccqi.studies import render as show_studies
    st.markdown('<div class="cc-banner"><small>DADOS SINTÉTICOS · NOVEMBRO DE 2026</small>'
                '<h1>Estudos de caso</h1><p>Base inicial fixa · Os filtros e as alterações da sessão '
                'não modificam estes estudos.</p></div>', unsafe_allow_html=True)
    show_studies(csv_download)

elif page=="Visão geral":
    heading("Visão geral",f"Meta de QA de {TARGET_QA:.0f}% · Avaliações principais")
    overview(filtered, filtered_audits, chart)

elif page=="Monitoria":
    heading("Monitoria de atendimentos","Selecione a amostra, revise as interações e registre avaliações com evidências.")
    tab1,tab2=st.tabs(["Fila e amostragem","Avaliar interação"])
    with tab1:
        st.subheader("Fila de monitoria")
        st.caption("Amostra aleatória sem reposição. A opção proporcional preserva a composição por canal, usando maior resto.")
        pool=filtered[filtered.audit_status=="Pendente"]
        left,right=st.columns([1,2])
        with left:
            st.metric("Pendentes",len(pool))
            size=st.number_input("Tamanho da amostra",min_value=1,max_value=max(1,len(pool)),value=min(12,max(1,len(pool))),step=1)
            method=st.selectbox("Método",["Proporcional por canal","Aleatória simples"])
            random_seed=st.number_input("Semente reprodutível",value=42,min_value=0,max_value=2**31-1)
            if st.button("Gerar amostra",type="primary",disabled=pool.empty):
                sm=sample_interactions(pool,size,random_seed,method=="Proporcional por canal")
                st.session_state["sample_ids"]=sm.id.tolist()
                st.success(f"{len(sm)} interações selecionadas. Abra a aba Avaliar interação.")
        with right:
            all_sample=st.session_state.get("sample_ids",[])
            sm=filtered[filtered.id.isin(all_sample)]
            if len(sm):
                st.markdown("**Amostra ativa**")
                st.dataframe(sm[["id","channel","agent","reason","audit_status"]].rename(columns={"id":"ID","channel":"Canal","agent":"Agente","reason":"Motivo","audit_status":"Status"}),hide_index=True,width="stretch")
                csv_download("Exportar amostra",sm[["id","channel","agent","team","reason","audit_status"]],"amostra.csv","sample_csv")
            else:
                st.info("Gere a amostra para criar uma fila de casos a revisar.")
        st.markdown("**Interações no recorte**")
        disp=filtered[["id","occurred_at","channel","agent","team","reason","audit_status","final_score"]].rename(columns={"id":"ID","occurred_at":"Data","channel":"Canal","agent":"Agente","team":"Equipe","reason":"Motivo","audit_status":"Status","final_score":"QA %"})
        st.dataframe(disp,hide_index=True,width="stretch",height=280)
    with tab2:
        if not filtered.empty:
            mode=st.radio("Fila",["Pendentes da amostra","Todos os pendentes","Avaliações registradas"],horizontal=True)
            view=filtered[filtered.audit_status==("Avaliado" if mode=="Avaliações registradas" else "Pendente")]
            if mode=="Pendentes da amostra":view=view[view.id.isin(st.session_state.get("sample_ids",[]))]
            if view.empty:
                st.info("Nenhuma interação nessa fila. Escolha outra fila ou gere uma amostra.")
            else:
                sid=st.selectbox("Interação",view.id.tolist(),format_func=lambda x:f"{x} · {view.loc[view.id==x,'channel'].iloc[0]} · {view.loc[view.id==x,'reason'].iloc[0]}",key=f"monitor-{mode}")
                row=view[view.id==sid].iloc[0]
                details(row)
                old=db.get_audit(sid)
                if old:
                    result_card(old)
                    if db.query("SELECT id FROM consensus WHERE interaction_id=? AND current=1", (sid,)).size:
                        st.warning("Salvar novamente a avaliação arquiva o consenso vigente deste atendimento.")
                scorecard(row,"primary",old)

elif page=="Calibração":
    heading("Calibração de avaliações","Compare duas leituras independentes da mesma interação, sem duplicar a nota de produção.")
    summary=calibration_summary(ratings,ids)
    comparable = int(summary.n.sum())
    matches = int(summary.matches.sum())
    by_item = f"{100 * matches / comparable:.2f}%".replace(".", ",") if comparable else "—"
    cols=st.columns(4)
    cols[0].metric("Interações calibradas",len(summary))
    cols[1].metric("Concordância por item",by_item)
    cols[2].metric("Média por atendimento",pct(None if summary.agreement.dropna().empty else summary.agreement.mean()))
    cols[3].metric("Kappa médio", "—" if summary.empty or summary.kappa.dropna().empty else f"{summary.kappa.mean():.2f}")
    if comparable:
        st.caption(f"{matches} de {comparable} itens comparáveis tiveram a mesma avaliação. Divergências: {comparable - matches}.")
    st.caption("A concordância por item segue o Power BI. A média por atendimento dá o mesmo peso a cada par com itens comparáveis. Ambas excluem itens N/A em qualquer leitura. O Kappa médio considera apenas valores definidos.")
    if not filtered_audits.empty:
        resolved = set(db.query("SELECT interaction_id FROM consensus WHERE current=1").interaction_id)
        pending = set(summary.loc[(summary.matches < summary.n) | (summary.na_disagreement > 0), "id"]) - resolved
        st.caption(f"{len(pending)} atendimento(s) com divergências aguardam consenso neste recorte.")
        calibrated=set(summary.id)
        view_mode=st.radio("Situação da calibração",["Todas","Aguardando segunda leitura","Com segunda leitura"],horizontal=True)
        eligible=[x for x in filtered_audits.id if view_mode=="Todas" or (x in calibrated)==(view_mode=="Com segunda leitura")]
        if not eligible:
            st.info("Nenhum caso nessa situação. Selecione outra opção.")
            st.stop()
        sid=st.selectbox("Selecione uma interação avaliada",eligible,format_func=lambda x:f"{x} · {filtered_audits.loc[filtered_audits.id==x,'channel'].iloc[0]}" + (" · Pendente de consenso" if x in pending else " · Consenso registrado" if x in resolved else ""),key="calibration-case")
        row=filtered_audits[filtered_audits.id==sid].iloc[0]
        primary=db.get_audit(sid); second=db.get_audit(sid,"calibration")
        if second:
            st.subheader("Comparação de critérios")
            result=agreement(primary["ratings"],second["ratings"])
            s1,s2,s3,s4=st.columns(4)
            s1.metric("QA principal",pct(primary["final_score"]));s2.metric("QA segunda leitura",pct(second["final_score"]));s3.metric("Concordância",pct(result["agreement"]));s4.metric("Kappa","—" if result["kappa"] is None else f"{result['kappa']:.3f}")
            critical_alert(primary, "Principal")
            critical_alert(second, "Segunda leitura")
            comparison=pd.DataFrame([{"Critério":c.name,"Principal":LEVELS[primary["ratings"][c.key]],"Segunda leitura":LEVELS[second["ratings"][c.key]],"Resultado":"Concordante" if primary["ratings"][c.key]==second["ratings"][c.key] else "Divergente"} for c in RUBRIC])
            st.dataframe(comparison,hide_index=True,width="stretch")
            st.caption(f"{primary['evaluator']} × {second['evaluator']} · {result['na_disagreement']} divergência(s) de aplicabilidade.")
            diffs=[c for c in RUBRIC if primary["ratings"][c.key]!=second["ratings"][c.key]]
            if diffs:
                st.subheader("Pontos para discussão")
                st.caption("Confira a evidência no registro antes de propor um consenso. A divergência não determina qual leitura está correta.")
                for c in diffs:
                    with st.container(border=True):
                        st.markdown(f"**{c.name}** · {c.weight}% do peso"+(" · Crítico" if c.critical else ""))
                        st.write(c.guidance)
                        for col,reading,label in zip(st.columns(2),[primary,second],["Principal","Segunda leitura"]):
                            col.markdown(f"**{label} · {LEVELS[reading['ratings'][c.key]]}**")
                            col.text(reading["evidence"].get(c.key) or "Sem apontamento registrado.")
                review=pd.DataFrame([{"Interação":sid,"Critério":c.name,"Principal":LEVELS[primary["ratings"][c.key]],"Segunda leitura":LEVELS[second["ratings"][c.key]],"Evidência principal":primary["evidence"][c.key],"Evidência segunda leitura":second["evidence"][c.key],"Regra":c.guidance} for c in diffs])
                csv_download(f"Exportar divergências de {sid}",review,f"divergencias_{sid}.csv",f"case-diff-{sid}")
            else:
                st.success("As duas leituras coincidem em todos os critérios.")
            with st.expander("Consultar diálogo e registro operacional"):
                details(row)
            consensus_panel(db, sid, (primary, second), csv_download)
            with st.expander("Revisar interação e segunda leitura"):
                st.caption("Salvar novamente a leitura arquiva o consenso vigente deste atendimento.")
                scorecard(row,"calibration",second)
        else:
            st.info("A nota principal permanece oculta até salvar a segunda leitura.")
            details(row);scorecard(row,"calibration")
    else:
        st.info("É necessário registrar uma monitoria principal no recorte.")
    if not summary.empty:
        st.subheader("Histórico de calibrações")
        summary.insert(1, "Consenso", ["Pendente" if x in pending else "Registrado" if x in resolved else "Sem divergências" for x in summary.id])
        st.dataframe(summary.rename(columns={"id":"Interação","matches":"Itens concordantes","n":"Itens comparáveis","agreement":"Concordância %","kappa":"Kappa","na_disagreement":"N/A divergentes"}),hide_index=True,width="stretch")

elif page=="Melhoria contínua":
    heading("Melhoria contínua","Priorize não conformidades, registre hipóteses de causa e acompanhe ações.")
    df=pareto(ratings,ids)
    from ccqi.plan_ui import triage, render
    default = triage(df, filtered, ratings)
    st.subheader("Pareto de não conformidades")
    st.caption("Contagem de critérios com resultado parcial ou não conforme nas avaliações principais. Um atendimento pode conter mais de um desvio.")
    if df.nonconformities.sum():
        fig=make_subplots(specs=[[{"secondary_y":True}]])
        fig.add_trace(go.Bar(x=df.criterion,y=df.nonconformities,name="Ocorrências",marker_color=["#102b40" if critical else PALETTE[0] for critical in df.critical],hovertemplate="%{x}<br>%{y} ocorrência(s)<extra></extra>"),secondary_y=False)
        fig.add_trace(go.Scatter(x=df.criterion,y=df.cumulative_pct,name="% acumulado",mode="lines+markers",line=dict(color=PALETTE[2],width=3)),secondary_y=True)
        fig.add_hline(y=80,line_dash="dash",line_color="#9AA7B3",secondary_y=True)
        fig.update_yaxes(title_text="Ocorrências",secondary_y=False)
        fig.update_yaxes(range=[0,105],ticksuffix="%",title_text="% acumulado",secondary_y=True)
        fig.update_layout(showlegend=False)
        fig.update_yaxes(tickvals=[0,20,40,60,80,100], secondary_y=True)
        fig.update_xaxes(tickangle=-50, tickmode="array", tickvals=df.criterion,
                         ticktext=[name.split()[0] for name in df.criterion])
        st.caption("Barras em azul-escuro indicam critérios críticos. A linha laranja mostra a participação acumulada e a tracejada marca 80%.")
        chart(fig,390)
    else:st.info("Nenhuma não conformidade neste recorte.")
    df["Crítico"] = df.critical.map({True:"Sim", False:"Não"})
    st.dataframe(df[["criterion","Crítico","applicable","nonconformities","rate","cumulative_pct"]].rename(columns={"criterion":"Critério","applicable":"Aplicáveis","nonconformities":"Desvios","rate":"Taxa de desvio %","cumulative_pct":"Acumulado %"}).round(1),hide_index=True,width="stretch")
    render(db, all_data, ratings, default)

elif page=="Relatórios":
    heading("Relatórios e evidências","Exporte resultados filtrados em formato aberto para análise, apresentação ou auditoria.")
    from ccqi.plan_ui import report as plan_report
    from ccqi.executive import executive_pdf
    action_report = plan_report(db, all_data, ratings)
    st.subheader("Relatório executivo de qualidade")
    st.caption("Os indicadores e desvios seguem os filtros laterais. O PDF inclui todos os planos, com os responsáveis e os períodos próprios de cada ação.")
    if not filtered.empty:
        st.download_button(
            "Baixar relatório executivo (PDF)",
            data=executive_pdf(filtered, ratings, action_report, start, end, channels, teams),
            file_name=f"CCQI_{start:%Y-%m-%d}_{end:%Y-%m-%d}.pdf",
            mime="application/pdf", type="primary", key="executive_pdf", on_click="ignore",
        )
    k=kpis(filtered)
    report=pd.DataFrame([{"Indicador":label,"Valor":value,"Denominador":denom} for label,value,denom in [
        ("Interações",k["interactions"],"Interações no recorte"),("Monitorias",k["audited"],"Avaliações principais"),
        ("QA médio (%)",k["qa"],k["audited"]),("Aprovação (%)",k["pass_rate"],k["audited"]),
        ("Falhas críticas (%)",k["critical_rate"],k["audited"]),("Cobertura (%)",k["coverage"],k["interactions"]),
        ("CSAT (%)",k["csat"],k["csat_n"]),("FCR (%)",k["fcr"],k["interactions"]),
        ("SLA (%)",k["sla"],k["interactions"]),("AHT (min)",k["aht"],k["interactions"])]])
    st.subheader("Consolidado gerencial")
    st.caption(f"Período: {start:%d/%m/%Y} a {end:%d/%m/%Y} · Dados simulados · Meta QA {TARGET_QA:.0f}%")
    report["Denominador"]=report["Denominador"].astype(str)
    display_report=report.copy()
    display_report["Valor"]=[str(int(v)) if i<2 else ("—" if pd.isna(v) else f"{v:.2f}".replace(".",",")) for i,v in enumerate(report.Valor)]
    st.dataframe(display_report,hide_index=True,width="stretch")
    cols=st.columns(2)
    with cols[0]:csv_download("Exportar consolidado de KPIs",report,"ccqi_kpis.csv","csv-kpis")
    with cols[1]:csv_download("Exportar interações e score",filtered.drop(columns=["transcript","record","date"]),"ccqi_interacoes.csv","csv-interactions")
    st.subheader("Evidências por critério")
    detail=ratings[(ratings.kind=="primary")&ratings.interaction_id.isin(ids)].copy()
    detail["criterio"]=detail.criterion.map(lambda k:RUBRIC_MAP[k].name)
    detail["resultado"]=detail.value.map(lambda v:"N/A" if pd.isna(v) else LEVELS[v])
    evidence_view=detail.reindex(columns=["interaction_id","evaluator","criterio","resultado","evidence"]).rename(columns={
        "interaction_id":"Interação","evaluator":"Avaliador","criterio":"Critério","resultado":"Resultado","evidence":"Evidência"})
    st.dataframe(evidence_view,hide_index=True,width="stretch",height=280)
    cols=st.columns(2)
    with cols[0]:csv_download("Exportar evidências",detail,"ccqi_evidencias.csv","csv-evidences")
    with cols[1]:csv_download("Exportar Pareto",pareto(ratings,ids),"ccqi_pareto.csv","csv-pareto")
    st.subheader("Planos e calibrações")
    cols=st.columns(2)
    st.caption("Planos e verificações usam os períodos e filtros de cada plano.")
    csv_download("Exportar histórico de verificações",imp.history(db),"ccqi_verificacoes.csv","csv-history")
    with cols[0]:csv_download("Exportar planos de ação",action_report,"ccqi_acoes.csv","csv-actions")
    with cols[1]:csv_download("Exportar calibrações",calibration_summary(ratings,ids),"ccqi_calibracoes.csv","csv-cal")
    with st.expander("Dicionário de métricas e limitações"):
        st.markdown("""
- **QA bruto:** pesos obtidos divididos pelo peso aplicável. **QA final:** zero quando há falha crítica na rubrica.
- **QA médio:** média aritmética das notas finais principais; não ponderada por canal.
- **Aprovação:** avaliações principais com QA final ≥ 90%. **Falhas críticas:** avaliações zeradas por critério crítico / avaliações principais.
- **Cobertura:** interações com avaliação principal / interações no recorte.
- **CSAT:** avaliações de satisfação de 4 ou 5 / respostas de satisfação válidas. Não é média de estrelas.
- **FCR:** proporção de interações resolvidas no primeiro contato, segundo o flag simulado.
- **SLA:** proporção de interações dentro do prazo simulado. **AHT:** média da duração registrada em minutos.
- **Pareto:** desvio parcial ou total por critério; N/A não entra no denominador.
- **Calibração:** segunda leitura por outro avaliador; não altera o QA médio. Kappa não ajustado por pesos.
- Uma avaliação principal por interação; alterações substituem a versão anterior. Não há trilha de auditoria imutável, autenticação, gravações de áudio nem IA automática.
- Todos os dados, pesos e metas desta demonstração são fictícios; não representam regras operacionais da Concentrix ou de seus clientes.
""")
