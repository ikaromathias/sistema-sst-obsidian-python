# Sistema de Gestão de Segurança do Trabalho com Obsidian + Python

## 📌 Descrição

Sistema completo para gestão de Segurança do Trabalho utilizando Obsidian como base de dados estruturada e Python para automação, análise e geração de relatórios e dashboards.

O projeto permite controlar documentos obrigatórios, registrar inspeções, identificar riscos e gerenciar ações corretivas, com geração automática de indicadores e priorização inteligente para tomada de decisão.

---

## 🚨 Problema

Empresas frequentemente enfrentam dificuldades em:

* Controlar documentos obrigatórios (PGR, PCMSO, LTCAT, ASO)
* Acompanhar riscos por setor
* Gerenciar ações corretivas
* Priorizar o que deve ser tratado primeiro
* Centralizar informações de Segurança do Trabalho

Essas informações geralmente ficam dispersas, sem padronização e difíceis de analisar.

---

## ✅ Solução

Foi desenvolvido um sistema estruturado que:

* Utiliza o Obsidian como base de dados (modelo relacional com notas)
* Processa e valida dados com Python
* Gera relatórios automáticos
* Cria dashboards em Excel
* Define prioridades com base em risco e criticidade

---

## ⚙️ Funcionalidades

* Cadastro de empresas, riscos, inspeções e ações corretivas
* Controle de documentos obrigatórios (PGR, PCMSO, LTCAT, ASO)
* Validação automática de dados
* Identificação de inconsistências
* Geração de relatórios gerenciais (.md)
* Dashboard automático em Excel
* Priorização inteligente de ações (score de risco)
* Relatórios individuais por empresa
* Testes automatizados do sistema

---

## 🧠 Diferencial

O sistema não apenas organiza dados, mas:

* Identifica automaticamente os principais riscos
* Classifica prioridades de ação
* Apoia a tomada de decisão em Segurança do Trabalho
* Integra organização de dados com análise técnica

---

## 🛠️ Tecnologias Utilizadas

* Python
* Obsidian (Properties + Dataview)
* Pandas
* OpenPyXL
* Markdown

---

## 📊 Estrutura do Projeto

```text
Projeto_SST/
├── obsidian/                # Base de dados (notas estruturadas)
├── automacao_python/
│   ├── modules/            # Módulos Python (pipeline, análise, etc.)
│   ├── output/
│   │   ├── excel/          # Base consolidada
│   │   ├── relatorios/     # Relatórios gerenciais
│   │   ├── prioridades/    # Lista de prioridades
│   │   └── logs/           # Logs de validação
```

---

## 📈 Dashboard

Exemplo de dashboard gerado automaticamente em Excel:

![Dashboard SST](imagens/dashboard.png)

---

## 📄 Relatório Gerencial

Relatório gerado automaticamente com:

* Diagnóstico
* Indicadores
* Riscos críticos
* Ações atrasadas
* Prioridades SST

![Relatório SST](imagens/relatorio.png)

---

## 🔥 Exemplo de Saída

O sistema gera automaticamente:

* 📊 Dashboard em Excel
* 📄 Relatório gerencial (.md)
* 📌 Relatórios por empresa
* ⚠️ Lista priorizada de ações SST

---

## 🚀 Como Funciona

1. Os dados são cadastrados no Obsidian
2. O Python lê e processa os dados
3. O sistema valida inconsistências
4. Gera base estruturada
5. Cria análises e relatórios
6. Define prioridades automaticamente

---

## 📌 Aplicações

* Gestão de Segurança do Trabalho
* Consultorias em SST
* Auditorias
* Controle de documentos legais
* Análise de riscos ocupacionais

---

## 👨‍💻 Autor

Íkaro Mathias Lopes da Silva
Engenheiro Civil | Técnico em Segurança do Trabalho
Pós-graduação em Engenharia de Segurança do Trabalho

---

## 🎯 Objetivo do Projeto

Demonstrar a aplicação de tecnologia e automação na área de Segurança do Trabalho, integrando organização de dados, análise e suporte à decisão.
