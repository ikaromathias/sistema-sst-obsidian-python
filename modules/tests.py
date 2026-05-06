import os
import pandas as pd

from cleaner import (
    limpar_link_obsidian,
    extrair_id_principal,
    normalizar_lista,
)

from parser import separar_yaml_e_conteudo, converter_yaml_para_dict
from enricher import enriquecer_campos_relacionais, adicionar_campos_derivados
from validators import (
    gerar_resumo_validacao,
    validar_nivel_risco,
    validar_campos_obrigatorios,
)
from exporter import (
    criar_dataframe,
    preparar_valor_para_tabela,
)
from pipeline import executar_pipeline_completo
from config import CAMINHO_VAULT, MAPA_PASTAS, CAMINHO_OUTPUT


def teste_limpar_link_obsidian():
    assert limpar_link_obsidian("[[EMP-001]]") == "EMP-001"
    assert limpar_link_obsidian("[[INS-003|Inspeção]]") == "INS-003"
    assert limpar_link_obsidian("texto comum") == "texto comum"


def teste_extrair_id_principal():
    assert extrair_id_principal("EMP-001") == "EMP-001"
    assert extrair_id_principal("EMP-001 - Metalúrgica Horizonte") == "EMP-001"
    assert extrair_id_principal("RSK-006") == "RSK-006"


def teste_normalizar_lista():
    entrada = [" [[NR-18]] ", " [[NR-35|Altura]] ", "", None]
    esperado = ["NR-18", "NR-35"]
    assert normalizar_lista(entrada) == esperado


def teste_separar_yaml_e_conteudo():
    texto = """---
    id: EMP-001
    nome: "Empresa Teste"
---
# Título

Conteúdo da nota
"""
    yaml_texto, conteudo = separar_yaml_e_conteudo(texto)

    assert "id: EMP-001" in yaml_texto
    assert "# Título" in conteudo


def teste_converter_yaml_para_dict():
    yaml_texto = """
id: EMP-001
nome: "Empresa Teste"
status: Ativo
"""
    dados = converter_yaml_para_dict(yaml_texto)

    assert dados["id"] == "EMP-001"
    assert dados["nome"] == "Empresa Teste"
    assert dados["status"] == "Ativo"


def teste_enriquecer_campos_relacionais():
    registro = {
        "empresa": "EMP-001 - Empresa Teste",
        "origem": "RSK-005 - Risco Teste"
    }

    resultado = enriquecer_campos_relacionais(registro)

    assert resultado["empresa_ref"] == "EMP-001 - Empresa Teste"
    assert resultado["empresa_id"] == "EMP-001"
    assert resultado["origem_ref"] == "RSK-005 - Risco Teste"
    assert resultado["origem_id"] == "RSK-005"
    assert resultado["origem_tipo"] == "risco"


def teste_adicionar_campos_derivados():
    registro_acao = {
        "entidade": "acoes_corretivas",
        "status": "Pendente",
        "prazo": "2020-01-01"
    }

    resultado = adicionar_campos_derivados(registro_acao)

    assert resultado["acao_atrasada"] is True


def teste_gerar_resumo_validacao():
    registros = [1, 2, 3]
    erros = [{"erro": 1}]
    alertas = [{"alerta": 1}, {"alerta": 2}]

    resumo = gerar_resumo_validacao(registros, erros, alertas)

    assert resumo["total_registros"] == 3
    assert resumo["total_erros"] == 1
    assert resumo["total_alertas"] == 2


def teste_validar_nivel_risco_com_erro():
    registro = {
        "entidade": "riscos",
        "id": "RSK-001",
        "nome_arquivo": "RSK-001.md",
        "probabilidade": 3,
        "severidade": 4,
        "nivel_risco": 15
    }

    lista_erros = []
    validar_nivel_risco(registro, lista_erros)

    assert len(lista_erros) == 1
    assert lista_erros[0]["campo"] == "nivel_risco"


def teste_validar_campos_obrigatorios():
    registro = {
        "entidade": "empresas",
        "id": "EMP-001",
        "nome_arquivo": "EMP-001.md",
        "nome": None
    }

    lista_erros = []
    validar_campos_obrigatorios(registro, ["id", "nome"], lista_erros)

    assert len(lista_erros) == 1
    assert lista_erros[0]["campo"] == "nome"


def teste_preparar_valor_para_tabela():
    assert preparar_valor_para_tabela(["NR-18", "NR-35"]) == "NR-18; NR-35"
    assert preparar_valor_para_tabela(None) == ""
    assert preparar_valor_para_tabela("texto") == "texto"


def teste_criar_dataframe():
    registros = [
        {"id": "EMP-001", "nome": "Empresa A", "setores": ["Adm", "Prod"]},
        {"id": "EMP-002", "nome": "Empresa B", "setores": ["Operação"]},
    ]

    df = criar_dataframe(registros)

    assert isinstance(df, pd.DataFrame)
    assert df.shape[0] == 2
    assert "id" in df.columns
    assert df.loc[0, "setores"] == "Adm; Prod"


def teste_pipeline_completo(resultado):
    assert isinstance(resultado, dict)
    assert "registros_finais" in resultado
    assert "lista_erros" in resultado
    assert "lista_alertas" in resultado
    assert "resumo_validacao" in resultado
    assert "resultado_exportacao" in resultado
    assert "resultado_dashboard" in resultado
    assert "resultado_analises" in resultado
    assert "resultado_relatorio" in resultado
    assert "resultado_relatorios_empresas" in resultado
    assert "resultado_prioridades" in resultado
    assert isinstance(resultado["registros_finais"], list)

def teste_relatorio_contem_prioridades(resultado):
    relatorio = resultado["resultado_relatorio"]

    assert os.path.exists(relatorio)

    with open(relatorio, "r", encoding="utf-8") as f:
        conteudo = f.read()

    assert "## 3. TOP 3 Prioridades SST" in conteudo
    assert "## 8. Prioridades SST" in conteudo
    assert "## 10. Conclusão Técnica" in conteudo

def teste_pipeline_resultado_estruturado(resultado):
    resumo = resultado["resumo_validacao"]
    exportacao = resultado["resultado_exportacao"]
    analises = resultado["resultado_analises"]

    assert "total_registros" in resumo
    assert "total_erros" in resumo
    assert "total_alertas" in resumo

    assert "csv" in exportacao
    assert "excel" in exportacao
    assert "json" in exportacao
    assert "logs" in exportacao
    assert "resumo" in exportacao

    assert "indicadores_gerais" in analises
    assert "ranking_empresas_por_risco" in analises
    assert "ranking_empresas_por_acoes_pendentes" in analises
    assert "documentos_vencidos" in analises
    assert "acoes_atrasadas" in analises
    assert "riscos_criticos" in analises
    assert "resumo_executivo" in analises


def teste_pipeline_gera_arquivos(resultado):
    exportacao = resultado["resultado_exportacao"]
    dashboard = resultado["resultado_dashboard"]
    analises = resultado["resultado_analises"]
    relatorio = resultado["resultado_relatorio"]
    relatorios_empresas = resultado["resultado_relatorios_empresas"]

    assert os.path.exists(exportacao["excel"])
    assert os.path.exists(exportacao["json"])
    assert os.path.exists(exportacao["resumo"])

    assert os.path.exists(dashboard)
    assert dashboard.endswith(".xlsx")

    caminho_csv_empresas = os.path.join(exportacao["csv"], "empresas.csv")
    caminho_log_erros = os.path.join(exportacao["logs"], "log_erros.csv")

    assert os.path.exists(caminho_csv_empresas)
    assert os.path.exists(caminho_log_erros)

    assert os.path.exists(analises["indicadores_gerais"])
    assert os.path.exists(analises["ranking_empresas_por_risco"])
    assert os.path.exists(analises["ranking_empresas_por_acoes_pendentes"])
    assert os.path.exists(analises["documentos_vencidos"])
    assert os.path.exists(analises["acoes_atrasadas"])
    assert os.path.exists(analises["riscos_criticos"])
    assert os.path.exists(analises["resumo_executivo"])

    assert os.path.exists(relatorio)
    assert relatorio.endswith(".md")

    assert isinstance(relatorios_empresas, dict)
    for empresa_id, caminho in relatorios_empresas.items():
        assert os.path.exists(caminho)
        assert caminho.endswith(".md")

def teste_dashboard_excel_abas(resultado):
    dashboard = resultado["resultado_dashboard"]

    assert os.path.exists(dashboard)
    assert dashboard.endswith(".xlsx")

    wb = load_workbook(dashboard, read_only=True)
    abas = wb.sheetnames

    assert "dashboard" in abas

    # A aba prioridades deve existir quando o pipeline gera arquivo de prioridades
    if "resultado_prioridades" in resultado:
        assert "prioridades" in abas

def executar_todos_os_testes():
    print("Iniciando testes...")

    teste_limpar_link_obsidian()
    print("OK - teste_limpar_link_obsidian")

    teste_extrair_id_principal()
    print("OK - teste_extrair_id_principal")

    teste_normalizar_lista()
    print("OK - teste_normalizar_lista")

    teste_separar_yaml_e_conteudo()
    print("OK - teste_separar_yaml_e_conteudo")

    teste_converter_yaml_para_dict()
    print("OK - teste_converter_yaml_para_dict")

    teste_enriquecer_campos_relacionais()
    print("OK - teste_enriquecer_campos_relacionais")

    teste_adicionar_campos_derivados()
    print("OK - teste_adicionar_campos_derivados")

    teste_gerar_resumo_validacao()
    print("OK - teste_gerar_resumo_validacao")

    teste_validar_nivel_risco_com_erro()
    print("OK - teste_validar_nivel_risco_com_erro")

    teste_validar_campos_obrigatorios()
    print("OK - teste_validar_campos_obrigatorios")

    teste_preparar_valor_para_tabela()
    print("OK - teste_preparar_valor_para_tabela")

    teste_criar_dataframe()
    print("OK - teste_criar_dataframe")

    print("Executando pipeline uma única vez para testes integrados...")

    resultado_pipeline = executar_pipeline_completo(
        CAMINHO_VAULT,
        MAPA_PASTAS,
        CAMINHO_OUTPUT
    )

    teste_pipeline_completo(resultado_pipeline)
    print("OK - teste_pipeline_completo")

    teste_pipeline_resultado_estruturado(resultado_pipeline)
    print("OK - teste_pipeline_resultado_estruturado")

    teste_pipeline_gera_arquivos(resultado_pipeline)
    print("OK - teste_pipeline_gera_arquivos")

    teste_relatorio_contem_prioridades(resultado_pipeline)
    print("OK - teste_relatorio_contem_prioridades")

    teste_dashboard_excel_abas(resultado_pipeline)
    print("OK - teste_dashboard_excel_abas")

    print("Todos os testes passaram com sucesso.")
