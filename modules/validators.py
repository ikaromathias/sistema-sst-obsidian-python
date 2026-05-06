from collections import Counter

from cleaner import extrair_id_principal
from config import (
    STATUS_PERMITIDOS,
    CRITICIDADES_PERMITIDAS,
    TIPOS_RISCO_PERMITIDOS,
    PRIORIDADES_PERMITIDAS,
)

# ==========================================================
# REGISTRO DE OCORRÊNCIAS
# ==========================================================

def registrar_erro(lista_erros, registro, campo, mensagem):
    """
    Registra um erro de validação.
    """
    erro = {
        "entidade": registro.get("entidade"),
        "id": registro.get("id"),
        "nome_arquivo": registro.get("nome_arquivo"),
        "campo": campo,
        "tipo": "erro",
        "mensagem": mensagem,
    }
    lista_erros.append(erro)


def registrar_alerta(lista_alertas, registro, campo, mensagem):
    """
    Registra um alerta de validação.
    """
    alerta = {
        "entidade": registro.get("entidade"),
        "id": registro.get("id"),
        "nome_arquivo": registro.get("nome_arquivo"),
        "campo": campo,
        "tipo": "alerta",
        "mensagem": mensagem,
    }
    lista_alertas.append(alerta)


# ==========================================================
# VALIDAÇÕES GENÉRICAS
# ==========================================================

def validar_campos_obrigatorios(registro, campos_obrigatorios, lista_erros):
    """
    Verifica se todos os campos obrigatórios estão preenchidos.
    """
    for campo in campos_obrigatorios:
        valor = registro.get(campo)

        if valor is None or valor == "":
            registrar_erro(
                lista_erros,
                registro,
                campo,
                f"Campo obrigatório '{campo}' não preenchido."
            )


def validar_prefixo_id(registro, prefixo_esperado, lista_erros):
    """
    Verifica se o campo id possui o prefixo esperado.
    """
    valor_id = registro.get("id")

    if not valor_id:
        return

    if not isinstance(valor_id, str) or not valor_id.startswith(prefixo_esperado):
        registrar_erro(
            lista_erros,
            registro,
            "id",
            f"ID inválido. Esperado prefixo '{prefixo_esperado}'."
        )


def validar_valor_em_lista(registro, campo, valores_permitidos, lista_erros):
    """
    Verifica se um campo possui valor dentro da lista permitida.
    """
    valor = registro.get(campo)

    if valor is None:
        return

    if valor not in valores_permitidos:
        registrar_erro(
            lista_erros,
            registro,
            campo,
            f"Valor inválido para '{campo}': {valor}. Permitidos: {valores_permitidos}"
        )


# ==========================================================
# VALIDAÇÕES TÉCNICAS ESPECÍFICAS
# ==========================================================

def validar_nivel_risco(registro, lista_erros):
    """
    Verifica se nivel_risco é igual a probabilidade x severidade.
    """
    probabilidade = registro.get("probabilidade")
    severidade = registro.get("severidade")
    nivel_risco = registro.get("nivel_risco")

    if probabilidade is None or severidade is None or nivel_risco is None:
        return

    try:
        calculado = probabilidade * severidade

        if calculado != nivel_risco:
            registrar_erro(
                lista_erros,
                registro,
                "nivel_risco",
                f"Nível de risco inconsistente. Esperado {calculado}, encontrado {nivel_risco}."
            )
    except Exception:
        registrar_erro(
            lista_erros,
            registro,
            "nivel_risco",
            "Não foi possível validar o cálculo do nível de risco."
        )


def validar_datas_documento(registro, lista_erros):
    """
    Verifica se data_validade não é anterior à data_emissao.
    """
    emissao = registro.get("data_emissao")
    validade = registro.get("data_validade")

    if not emissao or not validade:
        return

    try:
        if validade < emissao:
            registrar_erro(
                lista_erros,
                registro,
                "data_validade",
                "Data de validade anterior à data de emissão."
            )
    except Exception:
        registrar_erro(
            lista_erros,
            registro,
            "data_validade",
            "Não foi possível comparar data_emissao e data_validade."
        )


def validar_acao_corretiva(registro, lista_erros, lista_alertas):
    """
    Aplica validações específicas de ação corretiva.
    """
    status = registro.get("status")
    prazo = registro.get("prazo")
    prioridade = registro.get("prioridade")
    responsavel = registro.get("responsavel")
    data_conclusao = registro.get("data_conclusao")

    if status == "Concluído" and not data_conclusao:
        registrar_alerta(
            lista_alertas,
            registro,
            "data_conclusao",
            "Ação concluída sem data_conclusao preenchida."
        )

    if status != "Concluído" and not prazo:
        registrar_erro(
            lista_erros,
            registro,
            "prazo",
            "Ação não concluída sem prazo definido."
        )

    if not prioridade:
        registrar_alerta(
            lista_alertas,
            registro,
            "prioridade",
            "Ação sem prioridade preenchida."
        )

    if not responsavel:
        registrar_erro(
            lista_erros,
            registro,
            "responsavel",
            "Ação sem responsável."
        )


# ==========================================================
# VALIDAÇÕES POR ENTIDADE
# ==========================================================

def validar_empresa(registro, lista_erros, lista_alertas):
    """
    Valida um registro da entidade empresa.
    """
    validar_campos_obrigatorios(registro, ["id", "nome", "status"], lista_erros)
    validar_prefixo_id(registro, "EMP-", lista_erros)
    validar_valor_em_lista(registro, "status", STATUS_PERMITIDOS, lista_erros)

    if not registro.get("cnpj"):
        registrar_alerta(lista_alertas, registro, "cnpj", "Empresa sem CNPJ preenchido.")

    if not registro.get("cnae"):
        registrar_alerta(lista_alertas, registro, "cnae", "Empresa sem CNAE preenchido.")

    if not registro.get("responsavel_sst"):
        registrar_alerta(lista_alertas, registro, "responsavel_sst", "Empresa sem responsável SST.")


def validar_documento(registro, lista_erros, lista_alertas):
    """
    Valida um registro da entidade documento.
    """
    validar_campos_obrigatorios(registro, ["id", "tipo", "empresa", "status"], lista_erros)
    validar_prefixo_id(registro, "DOC-", lista_erros)
    validar_valor_em_lista(registro, "status", STATUS_PERMITIDOS, lista_erros)
    validar_datas_documento(registro, lista_erros)

    if not registro.get("responsavel"):
        registrar_alerta(lista_alertas, registro, "responsavel", "Documento sem responsável.")

    if not registro.get("arquivo_referencia"):
        registrar_alerta(lista_alertas, registro, "arquivo_referencia", "Documento sem arquivo de referência.")


def validar_inspecao(registro, lista_erros, lista_alertas):
    """
    Valida um registro da entidade inspeção.
    """
    validar_campos_obrigatorios(registro, ["id", "empresa", "setor", "data", "status"], lista_erros)
    validar_prefixo_id(registro, "INS-", lista_erros)
    validar_valor_em_lista(registro, "status", STATUS_PERMITIDOS, lista_erros)

    if not registro.get("responsavel"):
        registrar_alerta(lista_alertas, registro, "responsavel", "Inspeção sem responsável.")

    if not registro.get("riscos_identificados"):
        registrar_alerta(lista_alertas, registro, "riscos_identificados", "Inspeção sem riscos_identificados.")


def validar_risco(registro, lista_erros, lista_alertas):
    """
    Valida um registro da entidade risco.
    """
    validar_campos_obrigatorios(
        registro,
        ["id", "empresa", "setor", "tipo_risco", "probabilidade", "severidade", "nivel_risco", "status"],
        lista_erros
    )

    validar_prefixo_id(registro, "RSK-", lista_erros)
    validar_valor_em_lista(registro, "status", STATUS_PERMITIDOS, lista_erros)

    if registro.get("criticidade") is not None:
        validar_valor_em_lista(registro, "criticidade", CRITICIDADES_PERMITIDAS, lista_erros)

    if registro.get("tipo_risco") is not None:
        validar_valor_em_lista(registro, "tipo_risco", TIPOS_RISCO_PERMITIDOS, lista_erros)

    validar_nivel_risco(registro, lista_erros)

    if not registro.get("origem"):
        registrar_alerta(lista_alertas, registro, "origem", "Risco sem origem.")

    if not registro.get("agente"):
        registrar_alerta(lista_alertas, registro, "agente", "Risco sem agente.")

    if not registro.get("medidas_existentes"):
        registrar_alerta(lista_alertas, registro, "medidas_existentes", "Risco sem medidas_existentes.")


def validar_registro_acao(registro, lista_erros, lista_alertas):
    """
    Valida um registro da entidade ação corretiva.
    """
    validar_campos_obrigatorios(
        registro,
        ["id", "empresa", "descricao", "responsavel", "prazo", "status"],
        lista_erros
    )

    validar_prefixo_id(registro, "ACT-", lista_erros)
    validar_valor_em_lista(registro, "status", STATUS_PERMITIDOS, lista_erros)

    if registro.get("prioridade"):
        validar_valor_em_lista(registro, "prioridade", PRIORIDADES_PERMITIDAS, lista_erros)

    validar_acao_corretiva(registro, lista_erros, lista_alertas)

    if not registro.get("origem"):
        registrar_alerta(lista_alertas, registro, "origem", "Ação corretiva sem origem.")


def validar_norma(registro, lista_erros, lista_alertas):
    """
    Valida um registro da entidade norma.
    """
    validar_campos_obrigatorios(registro, ["id", "titulo", "status"], lista_erros)
    validar_prefixo_id(registro, "NR-", lista_erros)
    validar_valor_em_lista(registro, "status", STATUS_PERMITIDOS, lista_erros)

    if (
        not registro.get("documentos_relacionados")
        and not registro.get("riscos_relacionados")
        and not registro.get("acoes_relacionadas")
    ):
        registrar_alerta(
            lista_alertas,
            registro,
            "relacionamentos",
            "Norma sem relacionamentos com documentos, riscos ou ações."
        )


def validar_registro_por_entidade(registro, lista_erros, lista_alertas):
    """
    Direciona a validação conforme a entidade do registro.
    """
    entidade = registro.get("entidade")

    if entidade == "empresas":
        validar_empresa(registro, lista_erros, lista_alertas)
    elif entidade == "documentos":
        validar_documento(registro, lista_erros, lista_alertas)
    elif entidade == "inspecoes":
        validar_inspecao(registro, lista_erros, lista_alertas)
    elif entidade == "riscos":
        validar_risco(registro, lista_erros, lista_alertas)
    elif entidade == "acoes_corretivas":
        validar_registro_acao(registro, lista_erros, lista_alertas)
    elif entidade == "normas":
        validar_norma(registro, lista_erros, lista_alertas)


# ==========================================================
# VALIDAÇÕES RELACIONAIS
# ==========================================================

def validar_referencia_existente(registro, campo_id, lista_erros, ids_existentes):
    """
    Verifica se referências simples ou em lista apontam para IDs existentes.
    """
    valor = registro.get(campo_id)

    if not valor:
        return

    if isinstance(valor, list):
        for item in valor:
            if isinstance(item, list):
                for subitem in item:
                    subitem_id = extrair_id_principal(subitem)

                    if isinstance(subitem_id, list):
                        registrar_erro(
                            lista_erros,
                            registro,
                            campo_id,
                            f"Valor inválido no campo '{campo_id}': lista aninhada inesperada {subitem_id}"
                        )
                    elif subitem_id not in ids_existentes:
                        registrar_erro(
                            lista_erros,
                            registro,
                            campo_id,
                            f"Referência inexistente na sublista: {subitem_id}"
                        )
            else:
                item_id = extrair_id_principal(item)

                if isinstance(item_id, list):
                    registrar_erro(
                        lista_erros,
                        registro,
                        campo_id,
                        f"Valor inválido no campo '{campo_id}': lista inesperada {item_id}"
                    )
                elif item_id not in ids_existentes:
                    registrar_erro(
                        lista_erros,
                        registro,
                        campo_id,
                        f"Referência inexistente na lista: {item_id}"
                    )
    else:
        valor_id = extrair_id_principal(valor)

        if isinstance(valor_id, list):
            registrar_erro(
                lista_erros,
                registro,
                campo_id,
                f"Valor inválido no campo '{campo_id}': lista inesperada {valor_id}"
            )
        elif valor_id not in ids_existentes:
            registrar_erro(
                lista_erros,
                registro,
                campo_id,
                f"Referência inexistente: {valor_id}"
            )


def validar_relacionamentos(registro, lista_erros, ids_existentes):
    """
    Valida os relacionamentos entre entidades.
    """
    entidade = registro.get("entidade")

    if entidade in ["documentos", "inspecoes", "riscos", "acoes_corretivas"]:
        validar_referencia_existente(registro, "empresa", lista_erros, ids_existentes)

    if entidade in ["riscos", "acoes_corretivas"]:
        validar_referencia_existente(registro, "origem", lista_erros, ids_existentes)

    if entidade == "inspecoes":
        validar_referencia_existente(registro, "riscos_identificados", lista_erros, ids_existentes)
        validar_referencia_existente(registro, "acoes_geradas", lista_erros, ids_existentes)

    if entidade in ["documentos", "inspecoes", "riscos", "acoes_corretivas"]:
        validar_referencia_existente(registro, "normas_relacionadas", lista_erros, ids_existentes)

    if entidade == "normas":
        validar_referencia_existente(registro, "documentos_relacionados", lista_erros, ids_existentes)
        validar_referencia_existente(registro, "riscos_relacionados", lista_erros, ids_existentes)
        validar_referencia_existente(registro, "acoes_relacionadas", lista_erros, ids_existentes)


# ==========================================================
# RESUMO E EXIBIÇÃO
# ==========================================================

def gerar_resumo_validacao(registros, erros, alertas):
    """
    Gera um resumo simples da validação.
    """
    return {
        "total_registros": len(registros),
        "total_erros": len(erros),
        "total_alertas": len(alertas),
    }


def exibir_ocorrencias(lista_ocorrencias, limite=20):
    """
    Exibe erros ou alertas de forma legível no notebook.
    """
    for i, ocorrencia in enumerate(lista_ocorrencias[:limite], start=1):
        print(f"{i}. Entidade: {ocorrencia['entidade']}")
        print(f"   ID: {ocorrencia['id']}")
        print(f"   Arquivo: {ocorrencia['nome_arquivo']}")
        print(f"   Campo: {ocorrencia['campo']}")
        print(f"   Tipo: {ocorrencia['tipo']}")
        print(f"   Mensagem: {ocorrencia['mensagem']}")
        print("-" * 60)


def resumir_ocorrencias_por_entidade(erros, alertas):
    """
    Retorna a contagem de erros e alertas por entidade.
    """
    erros_por_entidade = Counter(e["entidade"] for e in erros)
    alertas_por_entidade = Counter(a["entidade"] for a in alertas)
    return erros_por_entidade, alertas_por_entidade
