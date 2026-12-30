import os
import re
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="static")
CORS(
    app,
    resources={
        r"/api/*": {"origins": ["http://127.0.0.1:5500", "http://localhost:5500"]}
    },
)

ARQUIVO_JSON = "historico.json"
MODELO_PADRAO = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def ler_historico():
    if not os.path.exists(ARQUIVO_JSON):
        return []
    with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def extrair_json_resposta(texto):
    limpo = texto.strip()
    match = re.search(r"\{.*\}", limpo, flags=re.DOTALL)
    if not match:
        raise ValueError("Resposta da IA não continha JSON válido.")
    return json.loads(match.group(0))


def limpar_historico():
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump([], f, indent=4, ensure_ascii=False)


def salvar_historico(registro):
    dados = ler_historico()
    dados.insert(0, registro)
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(dados[:20], f, indent=4, ensure_ascii=False)


def detectar_linguagem_offline(codigo):
    if re.search(
        r"\b(SELECT|INSERT|UPDATE|DELETE|CREATE\s+TABLE|DROP\s+TABLE)\b",
        codigo,
        re.I,
    ):
        return "SQL"
    if re.search(
        r"\b(section\s+\.(text|data|bss)|global\s+_start|mov\s+(eax|rax|ebx|rdi))",
        codigo,
        re.I,
    ):
        return "Assembly"
    if re.search(r"<\?php|\$\w+\s*=", codigo):
        return "PHP"
    if re.search(r"\bfn\s+main\s*\(|\blet\s+mut\b|println!\s*\(", codigo):
        return "Rust"
    if re.search(r"\bpackage\s+main\b|\bfunc\s+\w+\s*\(", codigo):
        return "Go"
    if re.search(r"\b(interface|type)\s+\w+\s*=|:\s*(string|number|boolean)\b", codigo):
        return "TypeScript"
    if re.search(r"\b(console\.log|const|let|=>)\b", codigo):
        return "JavaScript"
    if re.search(r"\b(public\s+class|System\.out\.println|psvm)\b", codigo):
        return "Java"
    if re.search(r"\b(namespace\s+\w+|Console\.WriteLine|using\s+System;)\b", codigo):
        return "C#"
    if re.search(
        r"(#include\s*<[^>]+>|std::(cout|cin|vector)|int\s+main\s*\()", codigo
    ):
        if re.search(
            r"\b(std::|cout|cin|nullptr|template\s*<|class\s+\w+\s*\{)", codigo
        ):
            return "C++"
        return "C"
    if re.search(r"\b(def\s+\w+\s*\(|import\s+\w+|print\s*\()", codigo):
        return "Python"
    return "Detectar Automaticamente"


def analisar_offline_por_linguagem(codigo, linguagem_escolhida):
    usar_auto = (
        not linguagem_escolhida
        or linguagem_escolhida.lower() == "detectar automaticamente"
    )
    lang = detectar_linguagem_offline(codigo) if usar_auto else linguagem_escolhida

    bugs = []
    melhorias = []
    nota = 9.0

    if lang in {
        "C",
        "C++",
        "Java",
        "C#",
        "JavaScript",
        "TypeScript",
        "Go",
        "Rust",
    }:
        if codigo.count("{") != codigo.count("}"):
            bugs.append("Chaves '{' e '}' desbalanceadas (possível erro de sintaxe).")
            nota -= 1.5
        if codigo.count("(") != codigo.count(")"):
            bugs.append("Parênteses '(' e ')' desbalanceados.")
            nota -= 1.0

    if lang in {"C", "C++"}:
        if re.search(r"(?m)^\s*include\s*<", codigo):
            bugs.append("Diretiva 'include' sem '#' inicial (use #include <...>).")
            nota -= 2.0
        if (
            re.search(r"\b(scanf|printf|malloc|free)\b", codigo)
            and "#include" not in codigo
        ):
            bugs.append(
                "Uso de funções da biblioteca padrão sem '#include' correspondente."
            )
            nota -= 1.5
        if "malloc" in codigo and "free" not in codigo:
            bugs.append("Possível vazamento de memória: 'malloc' sem 'free'.")
            nota -= 1.5
        if re.search(r'\bgets\s*\(|scanf\s*\(\s*"%s"', codigo):
            bugs.append("Risco de buffer overflow na leitura de string sem limite.")
            nota -= 2.0
        if re.search(r"\bint\s+main\s*\(", codigo) and "return " not in codigo:
            bugs.append("Função 'main' sem instrução de retorno explícita.")
            nota -= 0.5
        for var in set(re.findall(r"scanf\s*\([^)]*&\s*([A-Za-z_]\w*)", codigo)):
            if not re.search(rf"\b{re.escape(var)}\b\s*[;,=]", codigo):
                bugs.append(f"Variável '{var}' usada em scanf sem declaração visível.")
                nota -= 1.0
        melhorias.extend(
            [
                f"Validar retorno de scanf/leituras e inicializar variáveis em {lang}.",
                "Compilar com flags de aviso (-Wall -Wextra) antes de enviar.",
            ]
        )
        teste = (
            f"// {lang}: teste básico de entrada/saída\n"
            "// Configure GEMINI_API_KEY para testes completos gerados pela IA"
        )

    elif lang == "Python":
        if (
            re.search(r"(?m)^(def|if|for|while|class)\b.*:\s*$", codigo)
            and "\t" in codigo
            and "    " in codigo
        ):
            bugs.append("Mistura de tabs e espaços na indentação.")
            nota -= 1.5
        if re.search(r"\bexcept\s*:", codigo):
            bugs.append("Bloco 'except:' genérico; capture exceções específicas.")
            nota -= 1.0
        if re.search(r"\beval\s*\(|\bexec\s*\(", codigo):
            bugs.append("Uso de eval/exec representa risco de execução arbitrária.")
            nota -= 2.5
        melhorias.extend(
            [
                "Adicionar type hints e validação de entradas/nulos.",
                "Escrever testes parametrizados com pytest.",
            ]
        )
        teste = (
            "def test_exemplo():\n"
            "    assert True  # Configure GEMINI_API_KEY para testes reais"
        )

    elif lang in {"JavaScript", "TypeScript"}:
        if re.search(r"\bvar\s+", codigo):
            bugs.append(
                "Uso de 'var' em vez de 'const' ou 'let' (escopo de função/hoisting)."
            )
            nota -= 0.5
        if re.search(r"==(?!=)|!=(?!=)", codigo):
            bugs.append("Comparação frouxa (== / !=); prefira === / !==.")
            nota -= 1.0
        if re.search(r"\beval\s*\(", codigo):
            bugs.append("Uso de eval() oferece risco de XSS/injeção.")
            nota -= 2.5
        if lang == "TypeScript" and ": any" in codigo:
            bugs.append("Uso de 'any' reduz a segurança de tipos do TypeScript.")
            nota -= 1.0
        melhorias.extend(
            [
                f"Validar entradas e tratar rejeições de Promises em {lang}.",
                "Rodar ESLint e cobrir casos extremos (null/undefined/vazios).",
            ]
        )
        teste = f"// {lang}: configure GEMINI_API_KEY para suíte Jest/Vitest completa"

    elif lang == "Java":
        if "public class " not in codigo:
            bugs.append("Classe pública principal não identificada.")
            nota -= 1.0
        if re.search(r"catch\s*\(\s*Exception\b", codigo):
            bugs.append("Captura genérica de Exception; trate tipos específicos.")
            nota -= 1.0
        melhorias.extend(
            [
                "Validar argumentos nulos (Objects.requireNonNull) e fechar recursos com try-with-resources.",
                "Adicionar testes com JUnit 5.",
            ]
        )
        teste = "// JUnit 5: configure GEMINI_API_KEY para gerar testes completos"

    elif lang == "C#":
        if re.search(r"catch\s*\(\s*Exception\b", codigo):
            bugs.append(
                "Catch genérico em C#; especifique exceções ou registre contexto."
            )
            nota -= 1.0
        if "using " not in codigo:
            bugs.append(
                "Diretivas 'using' ausentes (verifique namespaces necessários)."
            )
            nota -= 0.5
        melhorias.extend(
            [
                "Habilitar nullable reference types e validar entradas.",
                "Adicionar testes com xUnit ou NUnit.",
            ]
        )
        teste = "// xUnit: configure GEMINI_API_KEY para gerar testes completos"

    elif lang == "Go":
        if re.search(r"\berr\b", codigo) and not re.search(
            r"if\s+err\s*!=\s*nil", codigo
        ):
            bugs.append("Erro retornado pode estar sendo ignorado em Go.")
            nota -= 1.5
        melhorias.extend(
            [
                'Verificar e envolver erros com fmt.Errorf("contexto: %w", err).',
                "Adicionar table-driven tests com go test.",
            ]
        )
        teste = "// Go test: configure GEMINI_API_KEY para gerar testes completos"

    elif lang == "Rust":
        if "unsafe" in codigo:
            bugs.append(
                "Bloco 'unsafe' detectado; revise invariantes de memória e borrowing."
            )
            nota -= 1.5
        if ".unwrap()" in codigo:
            bugs.append("Uso de .unwrap() pode causar panic em produção.")
            nota -= 1.0
        melhorias.extend(
            [
                "Substituir unwrap() por match/? com tipos de erro explícitos.",
                "Rodar cargo clippy e testes unitários.",
            ]
        )
        teste = (
            "// Rust #[cfg(test)]: configure GEMINI_API_KEY para gerar testes completos"
        )

    elif lang == "PHP":
        if "<?php" not in codigo:
            bugs.append("Tag de abertura '<?php' ausente.")
            nota -= 1.0
        if re.search(r"\b(mysql_|eval\s*\()", codigo):
            bugs.append("Função insegura ou obsoleta em PHP.")
            nota -= 2.0
        melhorias.extend(
            [
                "Usar PDO com prepared statements e strict_types=1.",
                "Adicionar testes com PHPUnit.",
            ]
        )
        teste = "<?php // PHPUnit: configure GEMINI_API_KEY para testes completos"

    elif lang == "SQL":
        if re.search(r"(?i)\bSELECT\s+\*\s+FROM\b", codigo):
            bugs.append(
                "Uso de 'SELECT *' pode trazer colunas desnecessárias e quebrar contratos."
            )
            nota -= 0.5
        if re.search(r"(?i)\b(UPDATE|DELETE)\b(?![^;]*\bWHERE\b)", codigo):
            bugs.append("UPDATE/DELETE sem cláusula WHERE pode afetar todas as linhas.")
            nota -= 3.0
        melhorias.extend(
            [
                "Explicitar colunas e testar em transação (BEGIN/ROLLBACK) antes de COMMIT.",
                "Verificar índices para filtros e JOINs.",
            ]
        )
        teste = "-- SQL: configure GEMINI_API_KEY para scripts de validação"

    elif lang == "Assembly":
        if not re.search(r"(?im)^\s*(global\s+_start|section\s+\.text)", codigo):
            bugs.append(
                "Estrutura de seção/ponto de entrada (.text / _start) não identificada."
            )
            nota -= 1.0
        melhorias.extend(
            [
                "Documentar convenção de chamada e registradores preservados em cada bloco.",
                "Validar limites de buffers e códigos de saída de syscalls.",
            ]
        )
        teste = "; Assembly: configure GEMINI_API_KEY para testes automatizados"

    else:
        melhorias.extend(
            [
                f"Definir ou confirmar a linguagem em {lang} e validar entradas/casos extremos.",
                "Adicionar testes automatizados para o fluxo principal.",
            ]
        )
        teste = f"// {lang}: configure GEMINI_API_KEY para testes completos"

    if not bugs:
        bugs.append(
            f"Nenhum erro óbvio encontrado pela checagem offline de {lang} (modo limitado)."
        )

    bugs.append(
        "Aviso: análise em modo offline (sem GEMINI_API_KEY); erros sutis de compilação podem passar."
    )
    nota = max(0.0, min(10.0, round(nota, 1)))

    return {
        "linguagem_detectada": lang,
        "nota": nota,
        "bugs": bugs,
        "melhorias": melhorias,
        "testes": teste,
    }


def analisar_com_ia(codigo, linguagem):
    api_key = os.getenv("GEMINI_API_KEY")
    usar_auto = not linguagem or linguagem.lower() == "detectar automaticamente"
    instrucao_lang = (
        "identificando automaticamente qual é a linguagem de programação"
        if usar_auto
        else f"considerando a linguagem {linguagem}"
    )

    if api_key:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = f"""
        Analise o código abaixo {instrucao_lang}.
        Responda ESTRITAMENTE em JSON válido (sem markdown extra) com exatamente estas chaves:
- "linguagem_detectada": string com o nome da linguagem
- "nota": número de 0 a 10
- "bugs": lista de strings apontando erros, vulnerabilidades ou vazamentos de memória
- "melhorias": lista de strings com boas práticas e otimizações
- "testes": string contendo código de teste unitário pronto na mesma linguagem

        Código:
        {codigo}
        """
        resp = client.models.generate_content(model=MODELO_PADRAO, contents=prompt)
        return extrair_json_resposta(resp.text)

    return analisar_offline_por_linguagem(codigo, linguagem)


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory("static", path)


@app.route("/api/analisar", methods=["POST"])
def api_analisar():
    dados = request.get_json(silent=True) or {}
    codigo = str(dados.get("codigo", "")).strip()
    linguagem = str(dados.get("linguagem", "")).strip()

    if not codigo:
        return jsonify({"erro": "Envie algum código para análise."}), 400

    try:
        resultado_ia = analisar_com_ia(codigo, linguagem)
    except Exception as e:
        return jsonify({"erro": f"Falha ao processar análise: {str(e)}"}), 500

    lang_registrada = resultado_ia.get("linguagem_detectada", linguagem or "Auto")

    registro = {
        "id": datetime.now().strftime("%H%M%S"),
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "linguagem": lang_registrada,
        "trecho": codigo[:60] + ("..." if len(codigo) > 60 else ""),
        "resultado": resultado_ia,
    }

    salvar_historico(registro)
    return jsonify(registro)


@app.route("/api/historico", methods=["GET", "DELETE"])
def api_historico():
    if request.method == "DELETE":
        limpar_historico()
        return jsonify({"status": "limpo"})
    return jsonify(ler_historico())


@app.route("/api/encerrar", methods=["POST"])
def api_encerrar():
    limpar_historico()
    return jsonify({"status": "limpo"})


if __name__ == "__main__":
    app.run(debug=True)
