const btnAnalisar = document.getElementById("btnAnalisar");
const btnLimpar = document.getElementById("btnLimpar");
const btnCopiarTeste = document.getElementById("btnCopiarTeste");
const btnEncerrarSessao = document.getElementById("btnEncerrarSessao");
const codigoInput = document.getElementById("codigoInput");
const linguagemInput = document.getElementById("linguagem");

const API_BASE = "http://127.0.0.1:5000";

const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let typewriterTimer = null;

// Injeta estilos de animação e toast sem exigir edição manual imediata do CSS
(function injectMotionStyles() {
    if (document.getElementById("codedoctor-motion-styles")) return;
    const style = document.createElement("style");
    style.id = "codedoctor-motion-styles";
    style.textContent = `
        @keyframes cdFadeSlideUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes cdPulse {
            0%, 100% { opacity: 0.45; }
            50% { opacity: 0.9; }
        }
        .cd-enter {
            animation: cdFadeSlideUp 0.36s cubic-bezier(0.22, 1, 0.36, 1) both;
        }
        .cd-skeleton-line {
            height: 12px;
            border-radius: 6px;
            background: rgba(139, 148, 158, 0.22);
            animation: cdPulse 1.2s ease-in-out infinite;
            margin: 0.45rem 0;
            list-style: none;
        }
        .cd-skeleton-box {
            min-height: 90px;
            border-radius: 6px;
            background: rgba(139, 148, 158, 0.14);
            animation: cdPulse 1.2s ease-in-out infinite;
        }
        .badge.nota-alta { background: #238636; color: #fff; }
        .badge.nota-media { background: #9e6a03; color: #fff; }
        .badge.nota-baixa { background: #da3633; color: #fff; }
        .hist-item {
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
            cursor: pointer;
        }
        .hist-item:hover {
            transform: translateY(-3px);
            border-color: #2f81f7;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
        }
        .cd-toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 9999;
            background: #161b22;
            color: #e6edf3;
            border: 1px solid #30363d;
            border-left: 4px solid #2f81f7;
            padding: 0.75rem 1rem;
            border-radius: 8px;
            font-size: 0.9rem;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.45);
            opacity: 0;
            transform: translateY(12px);
            transition: opacity 0.25s ease, transform 0.25s ease;
        }
        .cd-toast.show { opacity: 1; transform: translateY(0); }
        .cd-toast.error { border-left-color: #f85149; }
        .cd-toast.success { border-left-color: #3fb950; }
        @media (prefers-reduced-motion: reduce) {
            .cd-enter, .cd-skeleton-line, .cd-skeleton-box { animation: none !important; }
            .hist-item, .cd-toast { transition: none !important; }
        }
    `;
    document.head.appendChild(style);
})();

function showToast(mensagem, tipo = "info") {
    const toast = document.createElement("div");
    toast.className = `cd-toast ${tipo}`;
    toast.textContent = mensagem;
    document.body.appendChild(toast);

    requestAnimationFrame(() => toast.classList.add("show"));
    setTimeout(() => {
        toast.classList.remove("show");
        setTimeout(() => toast.remove(), 260);
    }, 2800);
}

function setLoadingState(ativo) {
    const badge = document.getElementById("notaBadge");
    const listaBugs = document.getElementById("listaBugs");
    const listaMelhorias = document.getElementById("listaMelhorias");
    const codigoTestes = document.getElementById("codigoTestes");

    btnAnalisar.disabled = ativo;
    btnAnalisar.innerHTML = ativo ? `⏳ Analisando...` : `Analisar com IA`;

    if (!ativo) return;

    clearInterval(typewriterTimer);
    badge.className = "badge";
    badge.textContent = "Processando...";

    const skeletonLista = `
        <li class="cd-skeleton-line" style="width: 92%;"></li>
        <li class="cd-skeleton-line" style="width: 76%;"></li>
    `;
    listaBugs.innerHTML = skeletonLista;
    listaMelhorias.innerHTML = skeletonLista;
    codigoTestes.innerHTML = `<div class="cd-skeleton-box"></div>`;
}

function resetarPainelDiagnostico() {
    clearInterval(typewriterTimer);
    const badge = document.getElementById("notaBadge");
    badge.className = "badge";
    badge.textContent = "Aguardando...";

    document.getElementById("listaBugs").innerHTML = `<li>Cole um código ao lado e clique em Analisar.</li>`;
    document.getElementById("listaMelhorias").innerHTML = `<li>--</li>`;
    document.getElementById("codigoTestes").textContent = "// Os testes unitários aparecerão aqui";
}

function restaurarErro(mensagem) {
    const badge = document.getElementById("notaBadge");
    badge.className = "badge nota-baixa";
    badge.textContent = "Erro";

    document.getElementById("listaBugs").innerHTML = `<li>${escapeHtml(mensagem)}</li>`;
    document.getElementById("listaMelhorias").innerHTML = `<li>Confira se o Flask está rodando em ${API_BASE}.</li>`;
    document.getElementById("codigoTestes").textContent = "// Falha ao obter testes do servidor.";
}

function animarNota(badge, linguagem, notaFinal) {
    const notaNum = Number(notaFinal) || 0;
    badge.classList.remove("nota-alta", "nota-media", "nota-baixa");
    if (notaNum >= 8) badge.classList.add("nota-alta");
    else if (notaNum >= 5) badge.classList.add("nota-media");
    else badge.classList.add("nota-baixa");

    if (prefersReducedMotion) {
        badge.textContent = `${linguagem} | Nota: ${notaNum.toFixed(1)}/10`;
        return;
    }

    const duracao = 650;
    const inicio = performance.now();

    function tick(agora) {
        const progresso = Math.min((agora - inicio) / duracao, 1);
        const eased = 1 - Math.pow(1 - progresso, 3);
        const atual = (notaNum * eased).toFixed(1);
        badge.textContent = `${linguagem} | Nota: ${atual}/10`;
        if (progresso < 1) requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
}

function renderListaAnimada(ul, itens, vazioMsg) {
    const lista = Array.isArray(itens) && itens.length ? itens : [vazioMsg];
    ul.innerHTML = "";

    lista.forEach((texto, idx) => {
        const li = document.createElement("li");
        li.textContent = texto;
        li.className = "cd-enter";
        li.style.animationDelay = `${Math.min(idx * 70, 350)}ms`;
        ul.appendChild(li);
    });
}

function escreverTestes(texto) {
    clearInterval(typewriterTimer);
    const pre = document.getElementById("codigoTestes");
    const conteudo = texto || "// Nenhum teste retornado";

    if (prefersReducedMotion || conteudo.length > 1400) {
        pre.textContent = conteudo;
        return;
    }

    pre.textContent = "";
    let i = 0;
    const passo = conteudo.length > 500 ? 4 : 2;

    typewriterTimer = setInterval(() => {
        pre.textContent += conteudo.slice(i, i + passo);
        i += passo;
        if (i >= conteudo.length) {
            clearInterval(typewriterTimer);
        }
    }, 12);
}

btnAnalisar.addEventListener("click", async () => {
    const codigo = codigoInput.value.trim();
    const linguagem = linguagemInput.value.trim() || "Detectar Automaticamente";

    if (!codigo) {
        showToast("Cole algum código antes de analisar.", "error");
        codigoInput.focus();
        return;
    }

    setLoadingState(true);

    try {
        const resposta = await fetch(`${API_BASE}/api/analisar`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ codigo, linguagem })
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            const msg = dados.erro || "Erro ao analisar o código.";
            restaurarErro(msg);
            showToast(msg, "error");
            return;
        }

        const payload = dados.resultado || dados;
        exibirResultado(payload);
        showToast("Diagnóstico concluído!", "success");

        await carregarHistorico();
    } catch (erro) {
        restaurarErro("Erro ao conectar com o servidor Python.");
        showToast("Erro ao conectar com o servidor Python.", "error");
    } finally {
        setLoadingState(false);
    }
});

btnLimpar.addEventListener("click", () => {
    clearInterval(typewriterTimer);
    codigoInput.value = "";
    linguagemInput.value = "";
    codigoInput.focus();
    showToast("Editor limpo.");
});

btnCopiarTeste.addEventListener("click", async () => {
    clearInterval(typewriterTimer);
    const texto = document.getElementById("codigoTestes").textContent;
    try {
        await navigator.clipboard.writeText(texto);
        btnCopiarTeste.textContent = "Copiado!";
        showToast("Testes copiados para a área de transferência.", "success");
        setTimeout(() => { btnCopiarTeste.textContent = "Copiar"; }, 2000);
    } catch {
        showToast("Não foi possível copiar automaticamente.", "error");
    }
});

async function encerrarSessao(viaBeacon = false) {
    const url = `${API_BASE}/api/encerrar`;
    if (viaBeacon && navigator.sendBeacon) {
        const payload = new Blob([JSON.stringify({})], { type: "application/json" });
        navigator.sendBeacon(url, payload);
        return true;
    }

    const resp = await fetch(url, { method: "POST", keepalive: true });
    if (resp.ok) return true;

    const fallback = await fetch(`${API_BASE}/api/historico`, {
        method: "DELETE",
        keepalive: true
    });
    return fallback.ok;
}

btnEncerrarSessao?.addEventListener("click", async () => {
    try {
        const ok = await encerrarSessao(false);
        if (!ok) {
            showToast("Não foi possível limpar o histórico no servidor.", "error");
            return;
        }
        codigoInput.value = "";
        linguagemInput.value = "";
        resetarPainelDiagnostico();
        renderHistorico([]);
        showToast("Sessão encerrada e histórico limpo para o próximo usuário.", "success");
    } catch {
        showToast("Erro ao encerrar a sessão com o servidor Python.", "error");
    }
});

window.addEventListener("pagehide", () => {
    encerrarSessao(true);
});

function exibirResultado(res) {
    try {
        if (!res || typeof res !== "object") return;
        const badge = document.getElementById("notaBadge");
        const linguagem = res.linguagem_detectada || "Detectada";
        animarNota(badge, linguagem, res.nota);

        renderListaAnimada(
            document.getElementById("listaBugs"),
            res.bugs,
            "Nenhum bug crítico identificado."
        );
        renderListaAnimada(
            document.getElementById("listaMelhorias"),
            res.melhorias,
            "Sem sugestões adicionais."
        );
        escreverTestes(res.testes);

        document.getElementById("painelResultado")?.scrollIntoView({
            behavior: prefersReducedMotion ? "auto" : "smooth",
            block: "nearest"
        });
    } catch (err) {
        console.error("Falha ao renderizar resultado:", err);
        restaurarErro("Resposta recebida, mas falhou ao exibir no painel.");
    }
}

function renderHistorico(lista) {
    const container = document.getElementById("listaHistorico");
    if (!Array.isArray(lista) || lista.length === 0) {
        container.innerHTML = `<p style="color: #8b949e;">Nenhuma análise salva na sessão atual.</p>`;
        return;
    }

    container.innerHTML = "";
    lista.forEach((item, idx) => {
        const card = document.createElement("div");
        card.className = "hist-item cd-enter";
        card.style.animationDelay = `${Math.min(idx * 55, 300)}ms`;
        card.title = "Clique para reabrir este diagnóstico";

        const nota = item.resultado?.nota ?? "-";
        card.innerHTML = `
            <strong>[${escapeHtml(item.linguagem || "Auto")}]</strong> - ${escapeHtml(item.data || "")}<br>
            <span style="color: #8b949e;">${escapeHtml(item.trecho || "")}</span><br>
            <small style="color: #7ee787;">Nota: ${escapeHtml(String(nota))}/10</small>
        `;

        card.addEventListener("click", () => {
            if (item.resultado) {
                exibirResultado(item.resultado);
                showToast("Diagnóstico carregado da sessão atual.");
            }
        });

        container.appendChild(card);
    });
}

async function carregarHistorico() {
    try {
        const resp = await fetch(`${API_BASE}/api/historico`);
        const lista = await resp.json();
        renderHistorico(lista);
    } catch (e) {
        console.error("Erro ao carregar histórico:", e);
    }
}

function escapeHtml(texto) {
    return String(texto)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

carregarHistorico();