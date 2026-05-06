import os

# ==========================================================
# CONFIGURAÇÕES GERAIS DO PROJETO
# ==========================================================

# Caminho principal do projeto no Google Drive
CAMINHO_PROJETO = "/content/drive/MyDrive/Projeto_SST"

# Caminhos internos do projeto
CAMINHO_VAULT = os.path.join(CAMINHO_PROJETO, "vault_obsidian")
CAMINHO_AUTOMACAO = os.path.join(CAMINHO_PROJETO, "automacao_python")
CAMINHO_MODULES = os.path.join(CAMINHO_AUTOMACAO, "modules")
CAMINHO_OUTPUT = os.path.join(CAMINHO_AUTOMACAO, "output")

# ==========================================================
# PASTAS DE SAÍDA
# ==========================================================

CAMINHO_CSV = os.path.join(CAMINHO_OUTPUT, "csv")
CAMINHO_EXCEL = os.path.join(CAMINHO_OUTPUT, "excel")
CAMINHO_JSON = os.path.join(CAMINHO_OUTPUT, "json")
CAMINHO_LOGS = os.path.join(CAMINHO_OUTPUT, "logs")
CAMINHO_ANALISES = os.path.join(CAMINHO_OUTPUT, "analises")

# ==========================================================
# MAPEAMENTO DAS PASTAS DO VAULT
# ==========================================================

MAPA_PASTAS = {
    "01 - Empresas": "empresas",
    "02 - Inspeções": "inspecoes",
    "03 - Riscos": "riscos",
    "04 - Ações Corretivas": "acoes_corretivas",
    "05 - Normas (NRs)": "normas",
    "08 - Documentos": "documentos",
}

# ==========================================================
# LISTAS DE VALORES PERMITIDOS
# ==========================================================

STATUS_PERMITIDOS = ["Ativo", "Pendente", "Vencido", "Concluído"]
CRITICIDADES_PERMITIDAS = ["Baixo", "Médio", "Alto", "Crítico"]
TIPOS_RISCO_PERMITIDOS = ["Físico", "Químico", "Biológico", "Ergonômico", "Acidente"]
PRIORIDADES_PERMITIDAS = ["Baixa", "Média", "Alta", "Crítica"]

# ==========================================================
# FUNÇÕES UTILITÁRIAS DE CONFIGURAÇÃO
# ==========================================================

def garantir_pastas_saida():
    """
    Garante que todas as pastas necessárias para saída existam.
    Cria as pastas caso ainda não existam.
    """
    pastas = [
        CAMINHO_AUTOMACAO,
        CAMINHO_MODULES,
        CAMINHO_OUTPUT,
        CAMINHO_CSV,
        CAMINHO_EXCEL,
        CAMINHO_JSON,
        CAMINHO_LOGS,
        CAMINHO_ANALISES,
    ]

    for pasta in pastas:
        os.makedirs(pasta, exist_ok=True)
