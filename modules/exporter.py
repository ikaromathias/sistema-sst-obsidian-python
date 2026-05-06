import os
import json
import datetime
import pandas as pd

from config import CAMINHO_CSV, CAMINHO_EXCEL, CAMINHO_JSON, CAMINHO_LOGS

# ==========================================================
# PREPARAÇÃO DE DADOS PARA TABELAS
# ==========================================================

def preparar_valor_para_tabela(valor):
    """
    Converte valores para formato amigável para CSV e Excel.
    
    Regras:
    - listas viram texto separado por '; '
    - None vira string vazia
    - demais valores permanecem como estão
    """
    if isinstance(valor, list):
        return "; ".join(str(v) for v in valor)

    if valor is None:
        return ""

    return valor


def preparar_registro_para_tabela(registro):
    """
    Prepara um registro completo para exportação tabular.
    """
    registro_preparado = {}

    for chave, valor in registro.items():
        registro_preparado[chave] = preparar_valor_para_tabela(valor)

    return registro_preparado


def criar_dataframe(registros):
    """
    Converte uma lista de registros em DataFrame pandas.
    """
    registros_preparados = [preparar_registro_para_tabela(r) for r in registros]
    return pd.DataFrame(registros_preparados)


# ==========================================================
# EXPORTAÇÃO CSV
# ==========================================================

def exportar_csv(df, caminho_arquivo):
    """
    Exporta um DataFrame para CSV com codificação UTF-8 com BOM.
    """
    df.to_csv(caminho_arquivo, index=False, encoding="utf-8-sig")


# ==========================================================
# PREPARAÇÃO PARA JSON
# ==========================================================

def preparar_registro_para_json(registro):
    """
    Prepara um registro para serialização em JSON.
    Converte datas para string ISO quando necessário.
    """
    novo = {}

    for chave, valor in registro.items():
        if isinstance(valor, datetime.date):
            novo[chave] = valor.isoformat()
        else:
            novo[chave] = valor

    return novo


# ==========================================================
# ORGANIZAÇÃO DOS REGISTROS POR ENTIDADE
# ==========================================================

def separar_registros_por_entidade(registros_finais):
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


def criar_dataframes_exportacao(registros_por_entidade, lista_erros, lista_alertas):
    """
    Cria todos os DataFrames necessários para exportação.
    """
    return {
        "empresas": criar_dataframe(registros_por_entidade["empresas"]),
        "documentos": criar_dataframe(registros_por_entidade["documentos"]),
        "inspecoes": criar_dataframe(registros_por_entidade["inspecoes"]),
        "riscos": criar_dataframe(registros_por_entidade["riscos"]),
        "acoes_corretivas": criar_dataframe(registros_por_entidade["acoes_corretivas"]),
        "normas": criar_dataframe(registros_por_entidade["normas"]),
        "log_erros": pd.DataFrame(lista_erros),
        "log_alertas": pd.DataFrame(lista_alertas),
    }


# ==========================================================
# EXPORTAÇÃO EXCEL
# ==========================================================

def exportar_excel_consolidado(dataframes):
    """
    Exporta todos os DataFrames para um único arquivo Excel com várias abas.
    """
    caminho_excel = os.path.join(CAMINHO_EXCEL, "sst_base_consolidada.xlsx")

    with pd.ExcelWriter(caminho_excel, engine="openpyxl") as writer:
        dataframes["empresas"].to_excel(writer, sheet_name="empresas", index=False)
        dataframes["documentos"].to_excel(writer, sheet_name="documentos", index=False)
        dataframes["inspecoes"].to_excel(writer, sheet_name="inspecoes", index=False)
        dataframes["riscos"].to_excel(writer, sheet_name="riscos", index=False)
        dataframes["acoes_corretivas"].to_excel(writer, sheet_name="acoes_corretivas", index=False)
        dataframes["normas"].to_excel(writer, sheet_name="normas", index=False)
        dataframes["log_erros"].to_excel(writer, sheet_name="log_erros", index=False)
        dataframes["log_alertas"].to_excel(writer, sheet_name="log_alertas", index=False)

    return caminho_excel


# ==========================================================
# EXPORTAÇÃO JSON
# ==========================================================

def exportar_json_consolidado(registros_por_entidade, lista_erros, lista_alertas):
    """
    Gera e salva o JSON consolidado da base.
    """
    json_consolidado = {
        "metadata": {
            "generated_at": datetime.datetime.now().isoformat(),
            "source": "vault_obsidian",
            "total_registros": sum(len(lista) for lista in registros_por_entidade.values()),
            "total_erros": len(lista_erros),
            "total_alertas": len(lista_alertas),
        },
        "empresas": [preparar_registro_para_json(r) for r in registros_por_entidade["empresas"]],
        "documentos": [preparar_registro_para_json(r) for r in registros_por_entidade["documentos"]],
        "inspecoes": [preparar_registro_para_json(r) for r in registros_por_entidade["inspecoes"]],
        "riscos": [preparar_registro_para_json(r) for r in registros_por_entidade["riscos"]],
        "acoes_corretivas": [preparar_registro_para_json(r) for r in registros_por_entidade["acoes_corretivas"]],
        "normas": [preparar_registro_para_json(r) for r in registros_por_entidade["normas"]],
        "logs": {
            "erros": lista_erros,
            "alertas": lista_alertas,
        },
    }

    caminho_json = os.path.join(CAMINHO_JSON, "sst_database.json")

    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump(json_consolidado, f, ensure_ascii=False, indent=2)

    return caminho_json


# ==========================================================
# EXPORTAÇÃO DE RESUMO TXT
# ==========================================================

def exportar_resumo_execucao(registros_por_entidade, lista_erros, lista_alertas):
    """
    Gera e salva um resumo textual da execução.
    """
    resumo_txt = f"""
RESUMO DA EXECUÇÃO - AUTOMAÇÃO SST

Data/hora: {datetime.datetime.now().isoformat()}

Total de registros processados: {sum(len(lista) for lista in registros_por_entidade.values())}
Total de erros: {len(lista_erros)}
Total de alertas: {len(lista_alertas)}

Quantidade por entidade:
- Empresas: {len(registros_por_entidade["empresas"])}
- Documentos: {len(registros_por_entidade["documentos"])}
- Inspeções: {len(registros_por_entidade["inspecoes"])}
- Riscos: {len(registros_por_entidade["riscos"])}
- Ações corretivas: {len(registros_por_entidade["acoes_corretivas"])}
- Normas: {len(registros_por_entidade["normas"])}
"""

    caminho_resumo = os.path.join(CAMINHO_LOGS, "resumo_execucao.txt")

    with open(caminho_resumo, "w", encoding="utf-8") as f:
        f.write(resumo_txt)

    return caminho_resumo


# ==========================================================
# EXECUÇÃO PRINCIPAL DA EXPORTAÇÃO
# ==========================================================

def executar_exportacao_completa(registros_finais, lista_erros, lista_alertas, caminho_output=None):
    """
    Executa toda a exportação do pipeline:
    - CSV por entidade
    - Excel consolidado
    - JSON consolidado
    - logs
    - resumo textual
    """
    registros_por_entidade = separar_registros_por_entidade(registros_finais)
    dataframes = criar_dataframes_exportacao(registros_por_entidade, lista_erros, lista_alertas)

    # CSV por entidade
    exportar_csv(dataframes["empresas"], os.path.join(CAMINHO_CSV, "empresas.csv"))
    exportar_csv(dataframes["documentos"], os.path.join(CAMINHO_CSV, "documentos.csv"))
    exportar_csv(dataframes["inspecoes"], os.path.join(CAMINHO_CSV, "inspecoes.csv"))
    exportar_csv(dataframes["riscos"], os.path.join(CAMINHO_CSV, "riscos.csv"))
    exportar_csv(dataframes["acoes_corretivas"], os.path.join(CAMINHO_CSV, "acoes_corretivas.csv"))
    exportar_csv(dataframes["normas"], os.path.join(CAMINHO_CSV, "normas.csv"))
    exportar_csv(dataframes["log_erros"], os.path.join(CAMINHO_LOGS, "log_erros.csv"))
    exportar_csv(dataframes["log_alertas"], os.path.join(CAMINHO_LOGS, "log_alertas.csv"))

    caminho_excel = exportar_excel_consolidado(dataframes)
    caminho_json = exportar_json_consolidado(registros_por_entidade, lista_erros, lista_alertas)
    caminho_resumo = exportar_resumo_execucao(registros_por_entidade, lista_erros, lista_alertas)

    return {
        "csv": CAMINHO_CSV,
        "excel": caminho_excel,
        "json": caminho_json,
        "logs": CAMINHO_LOGS,
        "resumo": caminho_resumo,
    }
