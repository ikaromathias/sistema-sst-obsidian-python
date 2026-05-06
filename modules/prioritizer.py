import os
import json
import pandas as pd

from config import CAMINHO_OUTPUT


# ==========================================================
# REGRAS DE SCORE
# ==========================================================

def classificar_nivel_prioridade(score):
    """
    Classifica o nível de prioridade com base no score.
    """
    if score >= 90:
        return "Crítica"
    elif score >= 70:
        return "Alta"
    elif score >= 40:
        return "Média"
    else:
        return "Baixa"


def score_por_prioridade_texto(prioridade):
    """
    Converte prioridade textual em pontuação.
    """
    mapa = {
        "Crítica": 40,
        "Alta": 30,
        "Média": 20,
        "Baixa": 10,
    }

    return mapa.get(prioridade, 0)


# ==========================================================
# PRIORIZAÇÃO POR TIPO DE REGISTRO
# ==========================================================

def priorizar_documento(registro):
    """
    Gera item de prioridade para documento vencido.
    """
    if registro.get("entidade") != "documentos":
        return None

    if registro.get("documento_vencido") is not True:
        return None

    score = 80
    motivo = "Documento vencido."

    return {
        "tipo": "documento",
        "id": registro.get("id"),
        "empresa": registro.get("empresa_id") or registro.get("empresa"),
        "descricao": registro.get("tipo"),
        "score_prioridade": score,
        "nivel_prioridade": classificar_nivel_prioridade(score),
        "motivo": motivo,
    }


def priorizar_risco(registro):
    """
    Gera item de prioridade para risco relevante.
    """
    if registro.get("entidade") != "riscos":
        return None

    nivel_risco = registro.get("nivel_risco") or 0
    criticidade = registro.get("criticidade")

    if nivel_risco < 10 and criticidade != "Crítico":
        return None

    score = 0
    motivos = []

    if criticidade == "Crítico":
        score += 60
        motivos.append("Risco crítico")

    if isinstance(nivel_risco, (int, float)):
        score += min(nivel_risco * 2, 40)
        motivos.append(f"Nível de risco {nivel_risco}")

    return {
        "tipo": "risco",
        "id": registro.get("id"),
        "empresa": registro.get("empresa_id") or registro.get("empresa"),
        "descricao": registro.get("agente") or registro.get("tipo_risco"),
        "score_prioridade": score,
        "nivel_prioridade": classificar_nivel_prioridade(score),
        "motivo": " + ".join(motivos),
    }


def priorizar_acao(registro):
    """
    Gera item de prioridade para ação corretiva pendente ou atrasada.
    """
    if registro.get("entidade") != "acoes_corretivas":
        return None

    if registro.get("status") == "Concluído":
        return None

    score = 30
    motivos = ["Ação corretiva pendente"]

    if registro.get("acao_atrasada") is True:
        score += 40
        motivos.append("Ação atrasada")

    prioridade = registro.get("prioridade")
    pontos_prioridade = score_por_prioridade_texto(prioridade)
    if pontos_prioridade:
        score += pontos_prioridade
        motivos.append(f"Prioridade declarada: {prioridade}")

    return {
        "tipo": "acao_corretiva",
        "id": registro.get("id"),
        "empresa": registro.get("empresa_id") or registro.get("empresa"),
        "descricao": registro.get("descricao"),
        "score_prioridade": score,
        "nivel_prioridade": classificar_nivel_prioridade(score),
        "motivo": " + ".join(motivos),
    }


# ==========================================================
# GERAÇÃO DA LISTA PRIORIZADA
# ==========================================================

def gerar_lista_prioridades(registros_finais):
    """
    Gera lista consolidada de prioridades SST.
    """
    prioridades = []

    for registro in registros_finais:
        item = None

        if registro.get("entidade") == "documentos":
            item = priorizar_documento(registro)

        elif registro.get("entidade") == "riscos":
            item = priorizar_risco(registro)

        elif registro.get("entidade") == "acoes_corretivas":
            item = priorizar_acao(registro)

        if item:
            prioridades.append(item)

    prioridades.sort(key=lambda x: x["score_prioridade"], reverse=True)

    return prioridades


# ==========================================================
# EXPORTAÇÃO
# ==========================================================

def exportar_prioridades(registros_finais):
    """
    Exporta a lista priorizada em CSV e JSON.
    """
    caminho_prioridades = os.path.join(CAMINHO_OUTPUT, "prioridades")
    os.makedirs(caminho_prioridades, exist_ok=True)

    prioridades = gerar_lista_prioridades(registros_finais)

    caminho_csv = os.path.join(caminho_prioridades, "prioridades_sst.csv")
    caminho_json = os.path.join(caminho_prioridades, "prioridades_sst.json")

    df = pd.DataFrame(prioridades)
    df.to_csv(caminho_csv, index=False, encoding="utf-8-sig")

    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump(prioridades, f, ensure_ascii=False, indent=2)

    return {
        "csv": caminho_csv,
        "json": caminho_json,
        "total_prioridades": len(prioridades),
    }
