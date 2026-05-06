import datetime

from cleaner import extrair_id_principal


def enriquecer_campos_relacionais(registro):
    """
    Cria campos auxiliares de relacionamento.

    Exemplos:
    - empresa -> empresa_ref e empresa_id
    - origem -> origem_ref, origem_id e origem_tipo
    """
    novo = dict(registro)

    # Relacionamento com empresa
    if "empresa" in novo:
        novo["empresa_ref"] = novo["empresa"]
        novo["empresa_id"] = extrair_id_principal(novo["empresa"])

    # Relacionamento com origem
    if "origem" in novo:
        novo["origem_ref"] = novo["origem"]
        novo["origem_id"] = extrair_id_principal(novo["origem"])

        origem_id = novo["origem_id"]

        if isinstance(origem_id, str):
            if origem_id.startswith("INS-"):
                novo["origem_tipo"] = "inspecao"
            elif origem_id.startswith("RSK-"):
                novo["origem_tipo"] = "risco"
            else:
                novo["origem_tipo"] = None
        else:
            novo["origem_tipo"] = None

    return novo


def adicionar_campos_derivados(registro):
    """
    Adiciona campos derivados úteis para análise e exportação.

    Campos criados:
    - acao_atrasada
    - documento_vencido
    - risco_critico
    """
    novo = dict(registro)

    # Ação corretiva atrasada
    if novo.get("entidade") == "acoes_corretivas":
        status = novo.get("status")
        prazo = novo.get("prazo")
        novo["acao_atrasada"] = False

        if prazo and status != "Concluído":
            hoje = datetime.date.today().isoformat()
            novo["acao_atrasada"] = prazo < hoje

    # Documento vencido
    if novo.get("entidade") == "documentos":
        validade = novo.get("data_validade")
        novo["documento_vencido"] = False

        if validade:
            hoje = datetime.date.today().isoformat()
            novo["documento_vencido"] = validade < hoje

    # Risco crítico
    if novo.get("entidade") == "riscos":
        novo["risco_critico"] = novo.get("criticidade") == "Crítico"

    return novo
