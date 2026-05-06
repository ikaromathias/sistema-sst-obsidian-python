from collections import Counter, defaultdict


# ==========================================================
# SEPARAÇÃO POR ENTIDADE
# ==========================================================

def separar_por_entidade(registros_finais):
    """
    Separa os registros finais por entidade.
    """
    return {
        "empresas": [r for r in registros_finais if r["entidade"] == "empresas"],
        "documentos": [r for r in registros_finais if r["entidade"] == "documentos"],
        "inspecoes": [r for r in registros_finais if r["entidade"] == "inspecoes"],
        "riscos": [r for r in registros_finais if r["entidade"] == "riscos"],
        "acoes_corretivas": [r for r in registros_finais if r["entidade"] == "acoes_corretivas"],
        "normas": [r for r in registros_finais if r["entidade"] == "normas"],
    }


# ==========================================================
# INDICADORES GERAIS
# ==========================================================

def gerar_indicadores_gerais(registros_finais):
    """
    Gera indicadores gerais do sistema.
    """
    entidades = separar_por_entidade(registros_finais)

    documentos_vencidos = [
        d for d in entidades["documentos"]
        if d.get("documento_vencido") is True
    ]

    acoes_atrasadas = [
        a for a in entidades["acoes_corretivas"]
        if a.get("acao_atrasada") is True
    ]

    riscos_criticos = [
        r for r in entidades["riscos"]
        if r.get("risco_critico") is True
    ]

    return {
        "total_empresas": len(entidades["empresas"]),
        "total_documentos": len(entidades["documentos"]),
        "total_inspecoes": len(entidades["inspecoes"]),
        "total_riscos": len(entidades["riscos"]),
        "total_acoes_corretivas": len(entidades["acoes_corretivas"]),
        "total_normas": len(entidades["normas"]),
        "documentos_vencidos": len(documentos_vencidos),
        "acoes_atrasadas": len(acoes_atrasadas),
        "riscos_criticos": len(riscos_criticos),
    }


# ==========================================================
# RANKINGS
# ==========================================================

def ranking_empresas_por_risco(registros_finais):
    """
    Soma o nivel_risco por empresa e gera ranking decrescente.
    """
    entidades = separar_por_entidade(registros_finais)
    acumulado = defaultdict(int)

    for risco in entidades["riscos"]:
        empresa_id = risco.get("empresa_id") or risco.get("empresa")
        nivel = risco.get("nivel_risco") or 0

        if empresa_id and isinstance(nivel, (int, float)):
            acumulado[empresa_id] += nivel

    ranking = [
        {"empresa": empresa, "risco_total": risco_total}
        for empresa, risco_total in acumulado.items()
    ]

    ranking.sort(key=lambda x: x["risco_total"], reverse=True)
    return ranking


def ranking_empresas_por_acoes_pendentes(registros_finais):
    """
    Conta ações não concluídas por empresa.
    """
    entidades = separar_por_entidade(registros_finais)
    contador = Counter()

    for acao in entidades["acoes_corretivas"]:
        if acao.get("status") != "Concluído":
            empresa_id = acao.get("empresa_id") or acao.get("empresa")
            if empresa_id:
                contador[empresa_id] += 1

    ranking = [
        {"empresa": empresa, "acoes_pendentes": quantidade}
        for empresa, quantidade in contador.items()
    ]

    ranking.sort(key=lambda x: x["acoes_pendentes"], reverse=True)
    return ranking


# ==========================================================
# LISTAS PRIORITÁRIAS
# ==========================================================

def listar_documentos_vencidos(registros_finais):
    """
    Retorna lista de documentos vencidos.
    """
    entidades = separar_por_entidade(registros_finais)

    return [
        {
            "id": d.get("id"),
            "empresa": d.get("empresa_id") or d.get("empresa"),
            "tipo": d.get("tipo"),
            "data_validade": d.get("data_validade"),
        }
        for d in entidades["documentos"]
        if d.get("documento_vencido") is True
    ]


def listar_acoes_atrasadas(registros_finais):
    """
    Retorna lista de ações atrasadas.
    """
    entidades = separar_por_entidade(registros_finais)

    return [
        {
            "id": a.get("id"),
            "empresa": a.get("empresa_id") or a.get("empresa"),
            "descricao": a.get("descricao"),
            "responsavel": a.get("responsavel"),
            "prazo": a.get("prazo"),
            "prioridade": a.get("prioridade"),
        }
        for a in entidades["acoes_corretivas"]
        if a.get("acao_atrasada") is True
    ]


def listar_riscos_criticos(registros_finais):
    """
    Retorna lista de riscos críticos.
    """
    entidades = separar_por_entidade(registros_finais)

    return [
        {
            "id": r.get("id"),
            "empresa": r.get("empresa_id") or r.get("empresa"),
            "setor": r.get("setor"),
            "tipo_risco": r.get("tipo_risco"),
            "nivel_risco": r.get("nivel_risco"),
            "criticidade": r.get("criticidade"),
        }
        for r in entidades["riscos"]
        if r.get("risco_critico") is True
    ]


# ==========================================================
# RESUMO EXECUTIVO
# ==========================================================

def gerar_resumo_executivo(registros_finais):
    """
    Gera um resumo executivo em formato de texto.
    """
    indicadores = gerar_indicadores_gerais(registros_finais)
    ranking_risco = ranking_empresas_por_risco(registros_finais)
    ranking_acoes = ranking_empresas_por_acoes_pendentes(registros_finais)

    empresa_maior_risco = ranking_risco[0]["empresa"] if ranking_risco else "N/A"
    empresa_mais_pendencias = ranking_acoes[0]["empresa"] if ranking_acoes else "N/A"

    texto = f"""
RESUMO EXECUTIVO SST

Total de empresas: {indicadores["total_empresas"]}
Total de documentos: {indicadores["total_documentos"]}
Total de inspeções: {indicadores["total_inspecoes"]}
Total de riscos: {indicadores["total_riscos"]}
Total de ações corretivas: {indicadores["total_acoes_corretivas"]}

Documentos vencidos: {indicadores["documentos_vencidos"]}
Ações atrasadas: {indicadores["acoes_atrasadas"]}
Riscos críticos: {indicadores["riscos_criticos"]}

Empresa com maior risco acumulado: {empresa_maior_risco}
Empresa com maior número de ações pendentes: {empresa_mais_pendencias}
""".strip()

    return texto

# ==========================================================
# EXPORTAÇÃO DAS ANÁLISES
# ==========================================================

import os
import json
import pandas as pd

from config import CAMINHO_ANALISES


def exportar_json(dados, nome_arquivo):
    """
    Exporta dados em formato JSON dentro da pasta de análises.
    """
    caminho = os.path.join(CAMINHO_ANALISES, nome_arquivo)

    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

    return caminho


def exportar_csv(lista_dados, nome_arquivo):
    """
    Exporta uma lista de dicionários para CSV dentro da pasta de análises.
    """
    caminho = os.path.join(CAMINHO_ANALISES, nome_arquivo)

    df = pd.DataFrame(lista_dados)
    df.to_csv(caminho, index=False, encoding="utf-8-sig")

    return caminho


def exportar_txt(texto, nome_arquivo):
    """
    Exporta texto simples dentro da pasta de análises.
    """
    caminho = os.path.join(CAMINHO_ANALISES, nome_arquivo)

    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)

    return caminho


def exportar_analises_completas(registros_finais):
    """
    Gera e exporta todos os arquivos de análise:
    - indicadores gerais
    - rankings
    - listas prioritárias
    - resumo executivo
    """
    indicadores = gerar_indicadores_gerais(registros_finais)
    ranking_risco = ranking_empresas_por_risco(registros_finais)
    ranking_acoes = ranking_empresas_por_acoes_pendentes(registros_finais)
    documentos_vencidos = listar_documentos_vencidos(registros_finais)
    acoes_atrasadas = listar_acoes_atrasadas(registros_finais)
    riscos_criticos = listar_riscos_criticos(registros_finais)
    resumo_executivo = gerar_resumo_executivo(registros_finais)

    caminhos = {}

    caminhos["indicadores_gerais"] = exportar_json(
        indicadores,
        "indicadores_gerais.json"
    )

    caminhos["ranking_empresas_por_risco"] = exportar_csv(
        ranking_risco,
        "ranking_empresas_por_risco.csv"
    )

    caminhos["ranking_empresas_por_acoes_pendentes"] = exportar_csv(
        ranking_acoes,
        "ranking_empresas_por_acoes_pendentes.csv"
    )

    caminhos["documentos_vencidos"] = exportar_csv(
        documentos_vencidos,
        "documentos_vencidos.csv"
    )

    caminhos["acoes_atrasadas"] = exportar_csv(
        acoes_atrasadas,
        "acoes_atrasadas.csv"
    )

    caminhos["riscos_criticos"] = exportar_csv(
        riscos_criticos,
        "riscos_criticos.csv"
    )

    caminhos["resumo_executivo"] = exportar_txt(
        resumo_executivo,
        "resumo_executivo.txt"
    )

    return caminhos
