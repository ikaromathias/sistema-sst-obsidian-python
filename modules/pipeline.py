from extractor import coletar_arquivos_do_vault
from parser import processar_todos_os_registros, achatar_registro
from cleaner import normalizar_registro
from enricher import enriquecer_campos_relacionais, adicionar_campos_derivados
from validators import (
    validar_registro_por_entidade,
    validar_relacionamentos,
    gerar_resumo_validacao,
)
from exporter import executar_exportacao_completa
from analysis import exportar_analises_completas
from reporter import salvar_relatorio_gerencial, salvar_relatorios_por_empresa
from prioritizer import exportar_prioridades
from dashboard import criar_dashboard_excel


def executar_pipeline_completo(caminho_vault, mapa_pastas, caminho_output):

    print("===== INÍCIO DO PIPELINE SST =====")

    print("1. Coletando arquivos do vault...")
    registros_brutos = coletar_arquivos_do_vault(caminho_vault, mapa_pastas)

    print("2. Processando YAML...")
    registros_processados = processar_todos_os_registros(registros_brutos)

    print("3. Achatando registros...")
    registros_flat = [achatar_registro(r) for r in registros_processados]

    print("4. Normalizando dados...")
    registros_normalizados = [normalizar_registro(r) for r in registros_flat]

    print("5. Enriquecendo relacionamentos...")
    registros_enriquecidos = [enriquecer_campos_relacionais(r) for r in registros_normalizados]

    print("6. Criando campos derivados...")
    registros_finais = [adicionar_campos_derivados(r) for r in registros_enriquecidos]

    print("7. Validando registros...")
    lista_erros = []
    lista_alertas = []

    for registro in registros_finais:
        validar_registro_por_entidade(registro, lista_erros, lista_alertas)

    ids_existentes = set(r.get("id") for r in registros_finais if r.get("id"))

    for registro in registros_finais:
        validar_relacionamentos(registro, lista_erros, ids_existentes)

    print("8. Exportando base tratada...")
    resultado_exportacao = executar_exportacao_completa(
        registros_finais,
        lista_erros,
        lista_alertas,
        caminho_output
    )

    print("9. Gerando dashboard Excel...")
    resultado_dashboard = criar_dashboard_excel()

    print("10. Exportando análises...")
    resultado_analises = exportar_analises_completas(registros_finais)

    print("11. Gerando relatório geral...")
    resultado_relatorio = salvar_relatorio_gerencial(registros_finais)

    print("12. Gerando relatórios por empresa...")
    resultado_relatorios_empresas = salvar_relatorios_por_empresa(registros_finais)

    print("13. Exportando prioridades...")
    resultado_prioridades = exportar_prioridades(registros_finais)

    print("14. Gerando resumo...")
    resumo_validacao = gerar_resumo_validacao(registros_finais, lista_erros, lista_alertas)

    print("===== PIPELINE SST CONCLUÍDO COM SUCESSO =====")

    return {
        "registros_brutos": registros_brutos,
        "registros_processados": registros_processados,
        "registros_flat": registros_flat,
        "registros_normalizados": registros_normalizados,
        "registros_enriquecidos": registros_enriquecidos,
        "registros_finais": registros_finais,
        "lista_erros": lista_erros,
        "lista_alertas": lista_alertas,
        "ids_existentes": ids_existentes,
        "resumo_validacao": resumo_validacao,
        "resultado_exportacao": resultado_exportacao,
        "resultado_dashboard": resultado_dashboard,
        "resultado_analises": resultado_analises,
        "resultado_relatorio": resultado_relatorio,
        "resultado_relatorios_empresas": resultado_relatorios_empresas,
        "resultado_prioridades": resultado_prioridades,
    }
