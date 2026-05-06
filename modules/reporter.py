import os
import datetime

from analysis import (
    gerar_indicadores_gerais,
    ranking_empresas_por_risco,
    ranking_empresas_por_acoes_pendentes,
    listar_documentos_vencidos,
    listar_acoes_atrasadas,
    listar_riscos_criticos,
)

from prioritizer import gerar_lista_prioridades
from config import CAMINHO_OUTPUT


# ==========================================================
# UTILITÁRIO
# ==========================================================

def linha_tabela(valores):
    return "| " + " | ".join(str(v) if v is not None else "" for v in valores) + " |"


# ==========================================================
# DIAGNÓSTICO AUTOMÁTICO
# ==========================================================

def gerar_diagnostico_automatico(indicadores):
    documentos_vencidos = indicadores.get("documentos_vencidos", 0)
    acoes_atrasadas = indicadores.get("acoes_atrasadas", 0)
    riscos_criticos = indicadores.get("riscos_criticos", 0)

    if documentos_vencidos == 0 and acoes_atrasadas == 0 and riscos_criticos == 0:
        nivel = "Baixo"
        texto = "A base não apresenta pendências críticas no momento."
    else:
        nivel = "Alto"
        texto = "Foram identificadas pendências relevantes que exigem ação prioritária."

    recomendacoes = []

    if documentos_vencidos > 0:
        recomendacoes.append("Regularizar documentos vencidos.")
    if acoes_atrasadas > 0:
        recomendacoes.append("Atualizar e concluir ações corretivas atrasadas.")
    if riscos_criticos > 0:
        recomendacoes.append("Tratar imediatamente riscos classificados como críticos.")

    if not recomendacoes:
        recomendacoes.append("Manter rotina preventiva e monitoramento contínuo.")

    return {
        "nivel": nivel,
        "texto": texto,
        "recomendacoes": recomendacoes,
    }


# ==========================================================
# RELATÓRIO PRINCIPAL
# ==========================================================

def gerar_relatorio_gerencial_md(registros_finais):

    indicadores = gerar_indicadores_gerais(registros_finais)
    ranking_risco = ranking_empresas_por_risco(registros_finais)
    ranking_acoes = ranking_empresas_por_acoes_pendentes(registros_finais)
    documentos_vencidos = listar_documentos_vencidos(registros_finais)
    acoes_atrasadas = listar_acoes_atrasadas(registros_finais)
    riscos_criticos = listar_riscos_criticos(registros_finais)
    prioridades = gerar_lista_prioridades(registros_finais)

    diagnostico = gerar_diagnostico_automatico(indicadores)

    data_geracao = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    linhas = []

    # ======================================================
    # CABEÇALHO
    # ======================================================

    linhas.append("# Relatório Gerencial SST")
    linhas.append("")
    linhas.append(f"**Data de geração:** {data_geracao}")
    linhas.append("")
    linhas.append("---")
    linhas.append("")

    # ======================================================
    # 1. RESUMO
    # ======================================================

    linhas.append("## 1. Resumo Executivo")
    linhas.append("")
    linhas.append(f"- Empresas: **{indicadores['total_empresas']}**")
    linhas.append(f"- Documentos vencidos: **{indicadores['documentos_vencidos']}**")
    linhas.append(f"- Ações atrasadas: **{indicadores['acoes_atrasadas']}**")
    linhas.append(f"- Riscos críticos: **{indicadores['riscos_criticos']}**")
    linhas.append("")

    # ======================================================
    # 2. DIAGNÓSTICO
    # ======================================================

    linhas.append("## 2. Diagnóstico")
    linhas.append("")
    linhas.append(f"**Nível de atenção:** {diagnostico['nivel']}")
    linhas.append("")
    linhas.append(diagnostico["texto"])
    linhas.append("")
    linhas.append("### Recomendações")
    linhas.append("")
    for r in diagnostico["recomendacoes"]:
        linhas.append(f"- {r}")
    linhas.append("")

    # ======================================================
    # 3. TOP 3 PRIORIDADES
    # ======================================================

    linhas.append("## 3. TOP 3 Prioridades SST")
    linhas.append("")

    if prioridades:
        linhas.append("| Posição | Nível | Score | Tipo | ID | Empresa | Descrição |")
        linhas.append("|---|---|---|---|---|---|---|")

        for i, item in enumerate(prioridades[:3], start=1):
            linhas.append(linha_tabela([
                i,
                item.get("nivel_prioridade"),
                item.get("score_prioridade"),
                item.get("tipo"),
                item.get("id"),
                item.get("empresa"),
                item.get("descricao"),
            ]))
    else:
        linhas.append("Nenhuma prioridade SST identificada.")

    linhas.append("")

    # ======================================================
    # 4. DOCUMENTOS VENCIDOS
    # ======================================================

    linhas.append("## 4. Documentos Vencidos")
    linhas.append("")
    if documentos_vencidos:
        linhas.append("| ID | Empresa | Tipo | Validade |")
        linhas.append("|---|---|---|---|")
        for d in documentos_vencidos:
            linhas.append(linha_tabela([
                d.get("id"),
                d.get("empresa"),
                d.get("tipo"),
                d.get("data_validade"),
            ]))
    else:
        linhas.append("Nenhum documento vencido.")
    linhas.append("")

    # ======================================================
    # 5. AÇÕES ATRASADAS
    # ======================================================

    linhas.append("## 5. Ações Atrasadas")
    linhas.append("")
    if acoes_atrasadas:
        linhas.append("| ID | Empresa | Prazo | Descrição |")
        linhas.append("|---|---|---|---|")
        for a in acoes_atrasadas:
            linhas.append(linha_tabela([
                a.get("id"),
                a.get("empresa"),
                a.get("prazo"),
                a.get("descricao"),
            ]))
    else:
        linhas.append("Nenhuma ação atrasada.")
    linhas.append("")

    # ======================================================
    # 6. RISCOS CRÍTICOS
    # ======================================================

    linhas.append("## 6. Riscos Críticos")
    linhas.append("")
    if riscos_criticos:
        linhas.append("| ID | Empresa | Tipo | Nível |")
        linhas.append("|---|---|---|---|")
        for r in riscos_criticos:
            linhas.append(linha_tabela([
                r.get("id"),
                r.get("empresa"),
                r.get("tipo_risco"),
                r.get("nivel_risco"),
            ]))
    else:
        linhas.append("Nenhum risco crítico.")
    linhas.append("")

    # ======================================================
    # 7. RANKING RISCO
    # ======================================================

    linhas.append("## 7. Ranking por Risco")
    linhas.append("")
    if ranking_risco:
        linhas.append("| Empresa | Risco Total |")
        linhas.append("|---|---|")
        for r in ranking_risco:
            linhas.append(linha_tabela([
                r.get("empresa"),
                r.get("risco_total"),
            ]))
    else:
        linhas.append("Sem dados.")
    linhas.append("")

    # ======================================================
    # 8. RANKING AÇÕES
    # ======================================================

    linhas.append("## 8. Ranking de Ações Pendentes")
    linhas.append("")
    if ranking_acoes:
        linhas.append("| Empresa | Ações Pendentes |")
        linhas.append("|---|---|")
        for r in ranking_acoes:
            linhas.append(linha_tabela([
                r.get("empresa"),
                r.get("acoes_pendentes"),
            ]))
    else:
        linhas.append("Sem dados.")
    linhas.append("")

    # ======================================================
    # 9. PRIORIDADES SST (⭐ NOVO)
    # ======================================================

    linhas.append("## 9. Prioridades SST")
    linhas.append("")
    if prioridades:
        linhas.append("| Nível | Score | Tipo | ID | Empresa | Descrição | Motivo |")
        linhas.append("|---|---|---|---|---|---|---|")

        for item in prioridades[:10]:
            linhas.append(linha_tabela([
                item.get("nivel_prioridade"),
                item.get("score_prioridade"),
                item.get("tipo"),
                item.get("id"),
                item.get("empresa"),
                item.get("descricao"),
                item.get("motivo"),
            ]))
    else:
        linhas.append("Nenhuma prioridade identificada.")
    linhas.append("")

    # ======================================================
    # 10. CONCLUSÃO
    # ======================================================

    linhas.append("## 10. Conclusão Técnica")
    linhas.append("")
    linhas.append("O relatório foi gerado automaticamente com base nos dados estruturados do sistema SST.")
    linhas.append("A priorização das ações deve seguir os itens classificados como críticos e altos.")

    return "
".join(linhas)


# ==========================================================
# EXPORTAÇÃO
# ==========================================================

def salvar_relatorio_gerencial(registros_finais):

    pasta = os.path.join(CAMINHO_OUTPUT, "relatorios")
    os.makedirs(pasta, exist_ok=True)

    conteudo = gerar_relatorio_gerencial_md(registros_finais)

    caminho = os.path.join(pasta, "relatorio_gerencial_sst.md")

    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)

    return caminho


# ==========================================================
# RELATÓRIOS POR EMPRESA
# ==========================================================

def filtrar_registros_por_empresa(registros_finais, empresa_id):
    return [
        r for r in registros_finais
        if r.get("empresa_id") == empresa_id or r.get("id") == empresa_id
    ]


def salvar_relatorios_por_empresa(registros_finais):

    pasta = os.path.join(CAMINHO_OUTPUT, "relatorios")
    os.makedirs(pasta, exist_ok=True)

    empresas = [r for r in registros_finais if r.get("entidade") == "empresas"]

    caminhos = {}

    for e in empresas:
        empresa_id = e.get("id")
        registros = filtrar_registros_por_empresa(registros_finais, empresa_id)

        conteudo = gerar_relatorio_gerencial_md(registros)

        caminho = os.path.join(pasta, f"{empresa_id}_relatorio.md")

        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)

        caminhos[empresa_id] = caminho

    return caminhos
