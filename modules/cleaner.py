import re
import datetime

def limpar_texto(valor):
    """
    Remove espaços no início e no fim de um texto.
    Se o valor não for string, retorna o valor original.
    """
    if isinstance(valor, str):
        return valor.strip()
    return valor


def limpar_link_obsidian(valor):
    """
    Remove a sintaxe de links do Obsidian.

    Exemplos:
    [[EMP-001]] -> EMP-001
    [[EMP-001 - Empresa]] -> EMP-001 - Empresa
    [[INS-003|Inspeção]] -> INS-003
    """
    if not isinstance(valor, str):
        return valor

    valor = valor.strip()

    if valor.startswith("[[") and valor.endswith("]]"):
        conteudo = valor[2:-2].strip()

        if "|" in conteudo:
            conteudo = conteudo.split("|")[0].strip()

        return conteudo

    return valor


def extrair_id_principal(valor):
    """
    Tenta extrair o ID principal no início do texto.

    Exemplos:
    EMP-001 -> EMP-001
    EMP-001 - Metalúrgica Horizonte -> EMP-001
    RSK-006 -> RSK-006
    """
    if not isinstance(valor, str):
        return valor

    valor = valor.strip()
    padrao = r"^([A-Z]{2,4}-\d{3})"
    resultado = re.match(padrao, valor)

    if resultado:
        return resultado.group(1)

    return valor


def normalizar_lista(lista_valores):
    """
    Normaliza uma lista:
    - remove vazios
    - limpa textos
    - limpa links do Obsidian
    - trata listas aninhadas
    """
    if not isinstance(lista_valores, list):
        return lista_valores

    lista_normalizada = []

    for item in lista_valores:
        if isinstance(item, list):
            sublista = normalizar_lista(item)

            if isinstance(sublista, list):
                lista_normalizada.extend(sublista)
            elif sublista not in [None, "", []]:
                lista_normalizada.append(sublista)

        else:
            item = limpar_texto(item)
            item = limpar_link_obsidian(item)

            if item not in [None, "", []]:
                lista_normalizada.append(item)

    return lista_normalizada


def normalizar_data(valor):
    """
    Converte datas para string no formato YYYY-MM-DD.
    Se for string vazia, retorna None.
    """
    if valor is None:
        return None

    if isinstance(valor, datetime.date):
        return valor.isoformat()

    if isinstance(valor, str):
        valor = valor.strip()
        return valor if valor else None

    return valor


def normalizar_vazio(valor):
    """
    Padroniza valores vazios.
    - None continua None
    - string vazia vira None
    - lista vazia continua lista vazia
    """
    if valor is None:
        return None

    if isinstance(valor, str) and valor.strip() == "":
        return None

    if isinstance(valor, list) and len(valor) == 0:
        return []

    return valor


def normalizar_valor(valor):
    """
    Normaliza um valor individual conforme seu tipo.
    """
    valor = normalizar_vazio(valor)

    if valor is None:
        return None

    if isinstance(valor, list):
        return normalizar_lista(valor)

    if isinstance(valor, datetime.date):
        return normalizar_data(valor)

    if isinstance(valor, bool):
        return valor

    if isinstance(valor, (int, float)):
        return valor

    if isinstance(valor, str):
        valor = limpar_texto(valor)
        valor = limpar_link_obsidian(valor)
        valor = normalizar_vazio(valor)
        return valor

    return valor


def normalizar_registro(registro):
    """
    Normaliza todos os campos de um registro.
    """
    registro_normalizado = {}

    for chave, valor in registro.items():
        registro_normalizado[chave] = normalizar_valor(valor)

    return registro_normalizado
