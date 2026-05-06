import os
import pandas as pd

from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.chart import BarChart, PieChart, Reference

from config import CAMINHO_OUTPUT


def calcular_indicadores(df_empresas, df_documentos, df_riscos, df_acoes):
    indicadores = {}

    indicadores["total_empresas"] = len(df_empresas)

    indicadores["documentos_vencidos"] = len(
        df_documentos[df_documentos.get("documento_vencido") == True]
    )

    indicadores["acoes_atrasadas"] = len(
        df_acoes[df_acoes.get("acao_atrasada") == True]
    )

    indicadores["riscos_criticos"] = len(
        df_riscos[df_riscos.get("criticidade") == "Crítico"]
    )

    indicadores["acoes_pendentes"] = len(
        df_acoes[df_acoes.get("status") != "Concluído"]
    )

    return indicadores


def gerar_ranking_risco(df_riscos):
    if "empresa_id" not in df_riscos.columns or "nivel_risco" not in df_riscos.columns:
        return pd.DataFrame()

    ranking = (
        df_riscos.groupby("empresa_id")["nivel_risco"]
        .sum()
        .reset_index()
        .sort_values(by="nivel_risco", ascending=False)
    )

    return ranking


def gerar_status_acoes(df_acoes):
    if "status" not in df_acoes.columns:
        return pd.DataFrame()

    return (
        df_acoes["status"]
        .value_counts()
        .reset_index()
        .rename(columns={"index": "status", "status": "quantidade"})
    )


def gerar_riscos_por_criticidade(df_riscos):
    if "criticidade" not in df_riscos.columns:
        return pd.DataFrame()

    return (
        df_riscos["criticidade"]
        .value_counts()
        .reset_index()
        .rename(columns={"index": "criticidade", "criticidade": "quantidade"})
    )


def criar_dashboard_excel():
    caminho_excel = os.path.join(CAMINHO_OUTPUT, "excel", "sst_base_consolidada.xlsx")

    if not os.path.exists(caminho_excel):
        print("Arquivo Excel não encontrado.")
        return None

    df_empresas = pd.read_excel(caminho_excel, sheet_name="empresas")
    df_documentos = pd.read_excel(caminho_excel, sheet_name="documentos")
    df_riscos = pd.read_excel(caminho_excel, sheet_name="riscos")
    df_acoes = pd.read_excel(caminho_excel, sheet_name="acoes_corretivas")

    indicadores = calcular_indicadores(df_empresas, df_documentos, df_riscos, df_acoes)
    ranking_risco = gerar_ranking_risco(df_riscos)
    status_acoes = gerar_status_acoes(df_acoes)
    riscos_criticidade = gerar_riscos_por_criticidade(df_riscos)

    with pd.ExcelWriter(caminho_excel, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df_kpis = pd.DataFrame([
            ["Total de Empresas", indicadores["total_empresas"]],
            ["Documentos Vencidos", indicadores["documentos_vencidos"]],
            ["Ações Atrasadas", indicadores["acoes_atrasadas"]],
            ["Riscos Críticos", indicadores["riscos_criticos"]],
            ["Ações Pendentes", indicadores["acoes_pendentes"]],
        ], columns=["Indicador", "Valor"])

        df_kpis.to_excel(writer, sheet_name="dashboard", startrow=2, index=False)
        ranking_risco.to_excel(writer, sheet_name="dashboard", startrow=10, index=False)
        status_acoes.to_excel(writer, sheet_name="dashboard", startrow=25, index=False)
        riscos_criticidade.to_excel(writer, sheet_name="dashboard", startrow=25, startcol=4, index=False)

    wb = load_workbook(caminho_excel)
    ws = wb["dashboard"]

    # Estilos
    azul = "1F4E78"
    azul_claro = "D9EAF7"
    vermelho_claro = "F4CCCC"
    amarelo_claro = "FFF2CC"
    verde_claro = "D9EAD3"
    cinza_claro = "E7E6E6"

    borda_fina = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Título
    ws["A1"] = "DASHBOARD SST"
    ws["A1"].font = Font(size=18, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor=azul)
    ws["A1"].alignment = Alignment(horizontal="center")

    ws.merge_cells("A1:F1")

    # Larguras
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["E"].width = 24
    ws.column_dimensions["F"].width = 18

    # Cabeçalho KPIs
    for cell in ws["A3:B3"][0]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=azul)
        cell.alignment = Alignment(horizontal="center")
        cell.border = borda_fina

    # Formatação dos KPIs
    for row in range(4, 9):
        indicador = ws[f"A{row}"].value
        valor = ws[f"B{row}"].value

        ws[f"A{row}"].border = borda_fina
        ws[f"B{row}"].border = borda_fina
        ws[f"B{row}"].alignment = Alignment(horizontal="center")
        ws[f"B{row}"].font = Font(bold=True)

        if indicador in ["Documentos Vencidos", "Ações Atrasadas", "Riscos Críticos"] and valor and valor > 0:
            ws[f"A{row}"].fill = PatternFill("solid", fgColor=vermelho_claro)
            ws[f"B{row}"].fill = PatternFill("solid", fgColor=vermelho_claro)
        elif indicador == "Ações Pendentes" and valor and valor > 0:
            ws[f"A{row}"].fill = PatternFill("solid", fgColor=amarelo_claro)
            ws[f"B{row}"].fill = PatternFill("solid", fgColor=amarelo_claro)
        else:
            ws[f"A{row}"].fill = PatternFill("solid", fgColor=verde_claro)
            ws[f"B{row}"].fill = PatternFill("solid", fgColor=verde_claro)

    # Cabeçalhos das tabelas
    for cell in ws["A11:B11"][0]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=azul)
        cell.border = borda_fina

    for cell in ws["A26:B26"][0]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=azul)
        cell.border = borda_fina

    for cell in ws["E26:F26"][0]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=azul)
        cell.border = borda_fina

    # Gráfico 1 - Ranking de risco
    if len(ranking_risco) > 0:
        chart_ranking = BarChart()
        chart_ranking.title = "Ranking de Empresas por Risco"
        chart_ranking.y_axis.title = "Risco Total"
        chart_ranking.x_axis.title = "Empresa"

        data = Reference(ws, min_col=2, min_row=11, max_row=11 + len(ranking_risco))
        cats = Reference(ws, min_col=1, min_row=12, max_row=11 + len(ranking_risco))

        chart_ranking.add_data(data, titles_from_data=True)
        chart_ranking.set_categories(cats)

        ws.add_chart(chart_ranking, "H3")

    # Gráfico 2 - Status das ações
    if len(status_acoes) > 0:
        chart_acoes = PieChart()
        chart_acoes.title = "Ações por Status"

        data = Reference(ws, min_col=2, min_row=26, max_row=26 + len(status_acoes))
        cats = Reference(ws, min_col=1, min_row=27, max_row=26 + len(status_acoes))

        chart_acoes.add_data(data, titles_from_data=True)
        chart_acoes.set_categories(cats)

        ws.add_chart(chart_acoes, "H20")

    # Gráfico 3 - Riscos por criticidade
    if len(riscos_criticidade) > 0:
        chart_riscos = BarChart()
        chart_riscos.title = "Riscos por Criticidade"
        chart_riscos.y_axis.title = "Quantidade"
        chart_riscos.x_axis.title = "Criticidade"

        data = Reference(ws, min_col=6, min_row=26, max_row=26 + len(riscos_criticidade))
        cats = Reference(ws, min_col=5, min_row=27, max_row=26 + len(riscos_criticidade))

        chart_riscos.add_data(data, titles_from_data=True)
        chart_riscos.set_categories(cats)

        ws.add_chart(chart_riscos, "H36")

    wb.save(caminho_excel)

    return caminho_excel
