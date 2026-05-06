import yaml


def separar_yaml_e_conteudo(texto):
    """
    Separa o bloco YAML do corpo da nota.

    Regras:
    - se o texto não começar com '---', assume que não há YAML
    - se não for possível separar corretamente, retorna YAML como None
    """
    if not texto.startswith("---"):
        return None, texto

    partes = texto.split("---", 2)

    if len(partes) < 3:
        return None, texto

    yaml_texto = partes[1].strip()
    conteudo_texto = partes[2].strip()

    return yaml_texto, conteudo_texto


def converter_yaml_para_dict(yaml_texto):
    """
    Converte um bloco YAML em dicionário Python.
    Se o conteúdo for inválido ou não resultar em dict, retorna {}.
    """
    if not yaml_texto:
        return {}

    try:
        dados = yaml.safe_load(yaml_texto)

        if isinstance(dados, dict):
            return dados

        return {}

    except Exception as e:
        print("Erro ao converter YAML:", e)
        return {}


def processar_registro_bruto(registro):
    """
    Processa um registro bruto, separando:
    - YAML
    - conteúdo da nota
    - properties convertidas em dicionário
    """
    texto = registro["conteudo_bruto"]

    yaml_texto, conteudo_texto = separar_yaml_e_conteudo(texto)
    properties = converter_yaml_para_dict(yaml_texto)

    return {
        "entidade": registro["entidade"],
        "pasta_origem": registro["pasta_origem"],
        "nome_arquivo": registro["nome_arquivo"],
        "caminho_arquivo": registro["caminho_arquivo"],
        "yaml_texto": yaml_texto,
        "conteudo_nota": conteudo_texto,
        "properties": properties,
    }


def processar_todos_os_registros(registros_brutos):
    """
    Processa todos os registros brutos do vault.
    """
    return [processar_registro_bruto(r) for r in registros_brutos]


def achatar_registro(registro_processado):
    """
    Une metadados do arquivo com as properties YAML em um único dicionário.
    """
    registro_flat = {
        "entidade": registro_processado["entidade"],
        "pasta_origem": registro_processado["pasta_origem"],
        "nome_arquivo": registro_processado["nome_arquivo"],
        "caminho_arquivo": registro_processado["caminho_arquivo"],
        "conteudo_nota": registro_processado["conteudo_nota"],
    }

    properties = registro_processado.get("properties", {})

    for chave, valor in properties.items():
        registro_flat[chave] = valor

    return registro_flat
