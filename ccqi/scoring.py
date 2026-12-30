"""Regras transparentes de QA. Percentuais de 0 a 100."""
from dataclasses import dataclass
from typing import Mapping

@dataclass(frozen=True)
class Criterion:
    key: str
    name: str
    weight: int
    critical: bool
    guidance: str
    domain: str

RUBRIC = (
    Criterion("security", "Segurança e privacidade", 15, True, "Valida a identidade quando necessário e não expõe informações protegidas.", "Conformidade"),
    Criterion("sop", "Procedimento e solução", 20, True, "Segue o fluxo previsto e evita solução ou concessão indevida.", "Resolução"),
    Criterion("understanding", "Compreensão da demanda", 10, False, "Identifica a necessidade e confirma detalhes relevantes.", "Diagnóstico"),
    Criterion("accuracy", "Precisão da informação", 15, False, "Fornece informações consistentes com a política simulada.", "Resolução"),
    Criterion("empathy", "Comunicação e empatia", 15, False, "Mantém cordialidade, clareza e escuta ativa.", "Comunicação"),
    Criterion("documentation", "Registro e evidências", 10, False, "Registra motivo, decisão e encaminhamento de forma rastreável.", "Processo"),
    Criterion("closure", "Encerramento e próximos passos", 10, False, "Confirma solução ou informa próximos passos e prazos.", "Comunicação"),
    Criterion("escalation", "Escalonamento adequado", 5, False, "Escala dentro da alçada quando aplicável; caso contrário, N/A.", "Processo"),
)
RUBRIC_VERSION = "1.0-simulado"
TARGET_QA = 90.0
LEVELS = {1.0: "Conforme", 0.5: "Parcial", 0.0: "Não conforme", None: "N/A"}

@dataclass(frozen=True)
class Score:
    raw: float
    final: float
    applicable_weight: int
    critical_failure: bool
    failed_critical: tuple[str, ...]

def score(ratings: Mapping[str, float | None]) -> Score:
    """N/A remove peso do denominador. Falha zero crítica zera score final."""
    expected = {c.key for c in RUBRIC}
    if set(ratings) != expected:
        raise ValueError("Todos os critérios devem estar presentes uma vez.")
    applicable = 0
    points = 0.0
    failed = []
    for c in RUBRIC:
        value = ratings[c.key]
        if value not in LEVELS:
            raise ValueError(f"Valoração inválida: {c.key}")
        if c.critical and value == 0.5:
            raise ValueError(f"{c.name}: o critério crítico não admite parcial.")
        if value is None:
            if c.key != "escalation":
                raise ValueError(f"{c.name}: N/A não permitido nesta rubrica.")
            continue
        applicable += c.weight
        points += c.weight * float(value)
        if c.critical and value == 0.0:
            failed.append(c.key)
    if not applicable:
        raise ValueError("Sem critérios aplicáveis.")
    raw = round(100 * points / applicable, 2)
    return Score(raw, 0.0 if failed else raw, applicable, bool(failed), tuple(failed))

def agreement(principal: Mapping[str, float | None], second: Mapping[str, float | None]) -> dict:
    """Acordo exato em itens aplicáveis nos dois lados. N/A divergente separado."""
    pairs = [(principal[c.key], second[c.key]) for c in RUBRIC if principal[c.key] is not None and second[c.key] is not None]
    na_diff = sum((principal[c.key] is None) != (second[c.key] is None) for c in RUBRIC)
    n = len(pairs)
    if not n:
        return {"n": 0, "matches": 0, "agreement": None, "kappa": None, "na_disagreement": na_diff}
    matches = sum(a == b for a,b in pairs)
    observed = matches / n
    vals = (0.0, 0.5, 1.0)
    expected = sum(sum(a == v for a,b in pairs)*sum(b == v for a,b in pairs) for v in vals) / (n*n)
    kappa = (observed - expected) / (1 - expected) if expected < 1 else None
    return {"n": n, "matches": matches, "agreement": round(100*observed,2), "kappa": None if kappa is None else round(kappa,3), "na_disagreement": na_diff}

RECOMMENDATIONS = {
    "security":"Revisar a validação de identidade e os limites de compartilhamento; interromper o fluxo se a validação falhar.",
    "sop":"Consultar o procedimento antes de decidir e encaminhar exceções conforme a alçada.",
    "understanding":"Confirmar a demanda e os detalhes essenciais antes de apresentar a solução.",
    "accuracy":"Conferir a resposta na base de conhecimento e comunicar as condições aplicáveis.",
    "empathy":"Demonstrar escuta ativa, reconhecer a necessidade e utilizar linguagem clara.",
    "documentation":"Registrar motivo, decisão e encaminhamento para assegurar rastreabilidade.",
    "closure":"Confirmar o entendimento e comunicar próximos passos e prazos aplicáveis.",
    "escalation":"Encaminhar à equipe responsável com contexto e evidências suficientes.",
}

def feedback_suggestion(ratings: Mapping[str,float|None], evidence: Mapping[str,str]) -> list[dict]:
    """Rascunho determinístico: cita somente evidências registradas; não infere fatos."""
    score(ratings)
    return [{"criterion":c.name,"critical":c.critical and ratings[c.key]==0,
             "observation":evidence.get(c.key,"").strip(),
             "recommendation":RECOMMENDATIONS[c.key]}
             for c in RUBRIC if ratings[c.key] is not None and ratings[c.key]<1]
