import os


def listar_arquivos_markdown(caminho_pasta):
    """
    Lista apenas arquivos .md existentes em uma pasta.
    Se a pasta não existir, retorna lista vazia.
    """
    arquivos_md = []

    if not os.path.exists(caminho_pasta):
        return arquivos_md

    for arquivo in os.listdir(caminho_pasta):
        if arquivo.endswith(".md"):
            arquivos_md.append(arquivo)

    return arquivos_md


def ler_arquivo_texto(caminho_arquivo):
    """
    Lê o conteúdo completo de um arquivo texto em UTF-8.
    """
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        conteudo = f.read()
    return conteudo


def coletar_arquivos_do_vault(caminho_vault, mapa_pastas):
    """
    Percorre as pastas do vault definidas em mapa_pastas e coleta
    os arquivos markdown encontrados.

    Retorna uma lista de registros brutos contendo:
    - entidade
    - pasta_origem
    - nome_arquivo
    - caminho_arquivo
    - conteudo_bruto
    """
    registros = []

    for nome_pasta, entidade in mapa_pastas.items():
        caminho_pasta = os.path.join(caminho_vault, nome_pasta)
        arquivos_md = listar_arquivos_markdown(caminho_pasta)

        for arquivo in arquivos_md:
            caminho_arquivo = os.path.join(caminho_pasta, arquivo)

            registro = {
                "entidade": entidade,
                "pasta_origem": nome_pasta,
                "nome_arquivo": arquivo,
                "caminho_arquivo": caminho_arquivo,
                "conteudo_bruto": ler_arquivo_texto(caminho_arquivo),
            }

            registros.append(registro)

    return registros
