# 🩺 CodeDoctor AI — Revisor Universal de Código & Gerador de Testes

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/pt-BR/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)](https://developer.mozilla.org/pt-BR/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES6%2B-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/pt-BR/docs/Web/JavaScript)
[![Gemini AI](https://img.shields.io/badge/Google_Gemini-AI-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)

> **Plataforma Web Full Stack orientada a dados** que integra **Python + Inteligência Artificial + JSON** a uma interface moderna em **HTML5, CSS3 e JavaScript** para revisar códigos em **qualquer linguagem de programação**, detectar vulnerabilidades e gerar testes unitários automatizados.

---

## 📋 Índice

- [🩺 CodeDoctor AI — Revisor Universal de Código \& Gerador de Testes](#-codedoctor-ai--revisor-universal-de-código--gerador-de-testes)
  - [📋 Índice](#-índice)
  - [💡 Sobre o Projeto](#-sobre-o-projeto)
  - [✨ Principais Funcionalidades](#-principais-funcionalidades)
  - [🏗️ Arquitetura e Fluxo de Dados](#️-arquitetura-e-fluxo-de-dados)
  - [📂 Estrutura de Diretórios](#-estrutura-de-diretórios)
  - [🚀 Pré-requisitos e Instalação](#-pré-requisitos-e-instalação)
    - [1. Clone o repositório](#1-clone-o-repositório)
    - [2. Crie e ative o ambiente virtual](#2-crie-e-ative-o-ambiente-virtual)
    - [3. Instale as dependências](#3-instale-as-dependências)
    - [4. Configure a chave da API de IA *(Opcional)*](#4-configure-a-chave-da-api-de-ia-opcional)
    - [5. Execute a aplicação](#5-execute-a-aplicação)
  - [🔌 Documentação da API (JSON)](#-documentação-da-api-json)
    - [`POST /api/analisar`](#post-apianalisar)
    - [`GET /api/historico`](#get-apihistorico)
  - [🗺️ Roadmap de Evolução](#️-roadmap-de-evolução)
  - [👨‍💻 Autor](#-autor)

---

## 💡 Sobre o Projeto

O **CodeDoctor AI** foi projetado para acelerar a revisão de código (*Code Review*) e o aprendizado de boas práticas de engenharia de software. Ao colar um algoritmo ou função na plataforma, o sistema identifica automaticamente a linguagem utilizada, avalia a qualidade estrutural, aponta falhas críticas (como vazamentos de memória em C/C++ ou riscos de segurança) e gera casos de teste unitário prontos para execução.

---

## ✨ Principais Funcionalidades

- **🔍 Detecção Automática de Linguagem:** Suporte universal para **C, C++, Python, Java, JavaScript, TypeScript, Rust, Go, PHP, SQL, Assembly** e outras linguagens.
- **🐛 Diagnóstico Inteligente de Bugs & Segurança:** Identifica vazamentos de memória (`malloc` sem `free`), riscos de *Buffer Overflow*, falhas lógicas e tratamentos genéricos de exceção.
- **🚀 Refatoração e Boas Práticas:** Sugere melhorias de legibilidade, complexidade algorítmica e organização do código.
- **🧪 Gerador de Testes Unitários:** Cria suítes de testes prontas na mesma linguagem analisada, com botão de cópia rápida para a área de transferência.
- **💾 Persistência Estruturada em JSON:** Armazena automaticamente o histórico das análises recentes em `historico.json`, exibindo os registros em tempo real no dashboard.
- **⚡ Modo Offline Resiliente (Fallback):** Caso nenhuma chave de API esteja configurada, o motor local realiza análise estática básica sem interromper o funcionamento da aplicação.

---

## 🏗️ Arquitetura e Fluxo de Dados

```text
[Front-End: HTML5 + CSS3 + JS]
        │
        ├── POST /api/analisar (JSON: { codigo, linguagem })
        ▼
[Back-End: Python + Flask] ──► [Motor de IA: Gemini API / Fallback Estático]
        │
        ├── Grava registro estruturado em ──► [historico.json]
        │
        └── Retorna diagnóstico JSON ──► [Atualiza DOM em tempo real]
```

---

## 📂 Estrutura de Diretórios

```text
codedoctor-ai/
├── app.py               # Servidor Flask, rotas REST, integração com IA e leitura/escrita JSON
├── historico.json       # Banco de dados leve em JSON com as análises realizadas
├── requirements.txt     # Dependências do ambiente Python
├── .gitignore           # Arquivos e pastas ignorados pelo controle de versão Git
├── README.md            # Documentação oficial do projeto
└── static/
    ├── index.html       # Estrutura semântica da interface web
    ├── style.css        # Estilização responsiva Dark Mode (CSS Grid & Flexbox)
    └── script.js        # Requisições assíncronas (Fetch API) e renderização dinâmica
```

---

## 🚀 Pré-requisitos e Instalação

### 1. Clone o repositório
```bash
git clone https://github.com/Hydrechurgelmahoungoumbouaka/CodeDoctorIA.git
cd codedoctor-ai
```

### 2. Crie e ative o ambiente virtual
```bash
python -m venv venv

# Linux / macOS:
source venv/bin/activate

# Windows (PowerShell):
venv\Scripts\Activate.ps1
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure a chave da API de IA *(Opcional)*
Para habilitar a análise completa via **Google Gemini**, defina a variável de ambiente com sua chave do [Google AI Studio](https://aistudio.google.com/):

* **Linux / macOS:**
  ```bash
  export GEMINI_API_KEY="sua_chave_aqui"
  ```
* **Windows (PowerShell):**
  ```powershell
  $env:GEMINI_API_KEY="sua_chave_aqui"
  ```

### 5. Execute a aplicação
```bash
python3 app.py
```
Acesse no navegador: **[`http://127.0.0.1:5000`](http://127.0.0.1:5500/static/index.html)**

---

## 🔌 Documentação da API (JSON)

### `POST /api/analisar`
Envia um trecho de código para diagnóstico e salva no histórico.

**Request Body:**
```json
{
  "codigo": "int *p = malloc(sizeof(int) * 10);",
  "linguagem": "Detectar Automaticamente"
}
```

**Response (`200 API OK`):**
```json
{
  "id": "143022",
  "data": "30/12/2026 14:30",
  "linguagem": "C/C++",
  "trecho": "int *p = malloc(sizeof(int) * 10);",
  "resultado": {
    "linguagem_detectada": "C/C++",
    "nota": 6.0,
    "bugs": ["Possível vazamento de memória: uso de 'malloc' sem 'free'."],
    "melhorias": ["Verificar se o ponteiro retornado por malloc é NULL."],
    "testes": "// Teste unitário gerado automaticamente..."
  }
}
```
**Response (`400 API FALHOU`)**

### `GET /api/historico`
Retorna a lista em JSON das últimas 20 análises registradas em `historico.json`.

---


## 🗺️ Roadmap de Evolução

- [ ] Exportação de relatórios de revisão em PDF e Markdown
- [ ] Destaque de sintaxe (*Syntax Highlighting*) em tempo real no editor
- [ ] Suporte a análise de múltiplos arquivos simultâneos (`.zip` ou repositório)
- [ ] Execução isolada de testes unitários em container Docker

---

## 👨‍💻 Autor

Desenvolvido por **Hydrech Mahoungou**  
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=flat&logo=github&logoColor=white)](https://github.com/Hydrechurgelmahoungoumbouaka/CodeDoctorIA.git)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/hydrech-mahoungou-5778073b6/)