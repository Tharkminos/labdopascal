const API = '/admin/arquivos';

let diretorioAtual = '';
let arquivoAtual = null;
let alterado = false;

let menuContexto = null;
let itemSelecionado = null;

const editor = document.getElementById('textEditor');
const lista = document.getElementById('fileList');

const elemento = id => document.getElementById(id);

function caminhoJunto(...partes) {
    return partes.filter(Boolean).join('/');
}

function nomeDoCaminho(caminho) {
    return caminho.split('/').pop();
}

function caminhoPai(caminho) {
    return caminho.split('/').slice(0, -1).join('/');
}

function limparEditor() {
    arquivoAtual = null;
    alterado = false;
    editor.value = '';
    editor.disabled = true;

    elemento('fileName').textContent = 'Nenhum arquivo aberto';
    elemento('filePath').textContent = '/';
    elemento('status').textContent = 'Pronto';
    elemento('saveBtn').disabled = true;

    atualizarContagem();
}

function atualizarEstadoSalvamento() {
    elemento('status').textContent = alterado ? 'Não salvo' : 'Salvo';
    elemento('saveBtn').disabled = !alterado || !arquivoAtual;
}

async function requisicao(url, opcoes = {}) {
    const resposta = await fetch(API + url, {
        ...opcoes,
        headers: {
            ...(opcoes.headers || {}),
            ...(opcoes.method === 'POST'
                ? { 'X-CSRF-Token': CSRF }
                : {})
        }
    });

    const dados = await resposta.json().catch(() => ({}));

    if (!resposta.ok) {
        throw new Error(dados.erro || `Erro ${resposta.status}`);
    }

    return dados;
}

// ==========================================================
// MENU DE CONTEXTO
// ==========================================================

function criarMenuContexto() {
    if (menuContexto) return;

    menuContexto = document.createElement('div');
    menuContexto.id = 'menuContexto';
    menuContexto.className = 'context-menu';

    menuContexto.innerHTML = `
        <button type="button" data-acao="renomear">
            <span aria-hidden="true">✏️</span>
            <span>Renomear</span>
        </button>

        <button type="button" data-acao="excluir" class="danger">
            <span aria-hidden="true">🗑️</span>
            <span>Excluir</span>
        </button>
    `;

    document.body.appendChild(menuContexto);

    menuContexto.addEventListener('click', async event => {
        event.stopPropagation();

        const botao = event.target.closest('button');

        if (!botao || !itemSelecionado) return;

        const item = { ...itemSelecionado };

        fecharMenuContexto();

        try {
            if (botao.dataset.acao === 'renomear') {
                await renomearArquivo(item.caminho, item.diretorio);
            }

            if (botao.dataset.acao === 'excluir') {
                await excluirArquivo(item.caminho, item.diretorio);
            }

        } catch (erro) {
            alert(erro.message);
        }
    });

    document.addEventListener('click', fecharMenuContexto);

    document.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            fecharMenuContexto();
        }
    });

    window.addEventListener('resize', fecharMenuContexto);
    window.addEventListener('scroll', fecharMenuContexto, true);
}

function mostrarMenuContexto(event, caminho, diretorio) {
    event.preventDefault();
    event.stopPropagation();

    criarMenuContexto();

    itemSelecionado = {
        caminho,
        diretorio
    };

    menuContexto.style.display = 'block';

    const margem = 8;
    const largura = menuContexto.offsetWidth;
    const altura = menuContexto.offsetHeight;

    const esquerda = Math.max(
        margem,
        Math.min(event.clientX, window.innerWidth - largura - margem)
    );

    const topo = Math.max(
        margem,
        Math.min(event.clientY, window.innerHeight - altura - margem)
    );

    menuContexto.style.left = `${esquerda}px`;
    menuContexto.style.top = `${topo}px`;
}

function fecharMenuContexto() {
    if (menuContexto) {
        menuContexto.style.display = 'none';
    }

    itemSelecionado = null;
}

// ==========================================================
// NAVEGAÇÃO ENTRE DIRETÓRIOS
// ==========================================================

async function navegar(caminho = diretorioAtual) {
    try {
        const dados = await requisicao(
            '/listar?caminho=' + encodeURIComponent(caminho)
        );

        diretorioAtual = dados.caminho;

        elemento('breadcrumb').textContent = '/' + diretorioAtual;

        lista.innerHTML = '';

        if (diretorioAtual) {
            const voltar = document.createElement('div');

            voltar.className = 'file';
            voltar.textContent = '⬅ ..';

            voltar.onclick = () => {
                navegar(caminhoPai(diretorioAtual));
            };

            lista.appendChild(voltar);
        }

        dados.arquivos.forEach(item => {
            const caminhoItem = caminhoJunto(
                diretorioAtual,
                item.nome
            );

            const linha = document.createElement('div');

            linha.className = 'file';

            linha.textContent =
                (item.diretorio ? '📁 ' : '📄 ') + item.nome;

            if (arquivoAtual === caminhoItem) {
                linha.classList.add('active');
            }

            linha.onclick = () => {
                if (item.diretorio) {
                    navegar(caminhoItem);
                } else {
                    abrirArquivo(caminhoItem);
                }
            };

            linha.oncontextmenu = event => {
                mostrarMenuContexto(
                    event,
                    caminhoItem,
                    item.diretorio
                );
            };

            lista.appendChild(linha);
        });

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// ABRIR ARQUIVOS
// ==========================================================

async function abrirArquivo(caminho) {
    if (alterado && !confirm('Descartar alterações não salvas?')) {
        return;
    }

    try {
        const dados = await requisicao(
            '/abrir?caminho=' + encodeURIComponent(caminho)
        );

        arquivoAtual = caminho;

        editor.value = dados.conteudo;
        editor.disabled = false;

        alterado = false;

        elemento('fileName').textContent = dados.nome;
        elemento('filePath').textContent = caminho;
        elemento('status').textContent = 'Salvo';
        elemento('saveBtn').disabled = true;

        atualizarContagem();

        navegar(diretorioAtual);

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// ALTERAÇÕES NO EDITOR
// ==========================================================

editor.addEventListener('input', () => {
    alterado = true;

    atualizarEstadoSalvamento();
    atualizarContagem();
});

// ==========================================================
// SALVAR ARQUIVOS
// ==========================================================

async function salvarArquivo() {
    if (!arquivoAtual || !alterado) return;

    try {
        await requisicao('/salvar', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                caminho: arquivoAtual,
                conteudo: editor.value
            })
        });

        alterado = false;

        atualizarEstadoSalvamento();

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// CRIAR ARQUIVOS
// ==========================================================

async function criarArquivo() {
    const nome = prompt('Nome do novo arquivo:');

    if (!nome) return;

    if (nome.trim() !== nome) {
        alert('Remova os espaços no início ou no final do nome.');
        return;
    }

    try {
        await requisicao('/criar', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                caminho: caminhoJunto(diretorioAtual, nome),
                tipo: 'arquivo'
            })
        });

        await navegar(diretorioAtual);

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// CRIAR PASTAS
// ==========================================================

async function criarPasta() {
    const nome = prompt('Nome da nova pasta:');

    if (!nome) return;

    if (nome.trim() !== nome) {
        alert('Remova os espaços no início ou no final do nome.');
        return;
    }

    try {
        await requisicao('/criar', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                caminho: caminhoJunto(diretorioAtual, nome),
                tipo: 'pasta'
            })
        });

        await navegar(diretorioAtual);

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// RENOMEAR ARQUIVOS E PASTAS
// ==========================================================

async function renomearArquivo(caminho, diretorio) {
    const nomeAtual = nomeDoCaminho(caminho);

    const novoNome = prompt(
        'Digite o novo nome:',
        nomeAtual
    );

    if (novoNome === null || novoNome === nomeAtual) {
        return;
    }

    if (
        !novoNome ||
        novoNome.trim() !== novoNome ||
        novoNome === '.' ||
        novoNome === '..' ||
        novoNome.startsWith('.') ||
        /[\/\\\0]/.test(novoNome)
    ) {
        alert('Nome inválido.');
        return;
    }

    const contemArquivoAberto =
        arquivoAtual === caminho ||
        (diretorio && arquivoAtual?.startsWith(caminho + '/'));

    if (contemArquivoAberto && alterado) {
        if (!confirm('O item contém alterações não salvas. Renomear mesmo assim?')) {
            return;
        }
    }

    try {
        await requisicao('/renomear', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                origem: caminho,
                nome: novoNome
            })
        });

        const novoCaminho = caminhoJunto(
            caminhoPai(caminho),
            novoNome
        );

        // Atualiza o arquivo aberto, se necessário.
        if (arquivoAtual === caminho) {
            arquivoAtual = novoCaminho;

            elemento('fileName').textContent = novoNome;
            elemento('filePath').textContent = novoCaminho;

        } else if (
            diretorio &&
            arquivoAtual?.startsWith(caminho + '/')
        ) {
            arquivoAtual =
                novoCaminho + arquivoAtual.slice(caminho.length);

            elemento('filePath').textContent = arquivoAtual;
        }

        // Atualiza o diretório atual, se ele foi renomeado.
        if (diretorioAtual === caminho) {
            diretorioAtual = novoCaminho;

        } else if (diretorio && diretorioAtual.startsWith(caminho + '/')) {
            diretorioAtual =
                novoCaminho + diretorioAtual.slice(caminho.length);
        }

        await navegar(diretorioAtual);

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// EXCLUIR ARQUIVOS E PASTAS
// ==========================================================

async function excluirArquivo(caminho, diretorio) {
    const nome = nomeDoCaminho(caminho);

    const mensagem = diretorio
        ? `Deseja excluir a pasta "${nome}" e todo o seu conteúdo?`
        : `Deseja excluir o arquivo "${nome}"?`;

    if (!confirm(mensagem)) return;

    const contemArquivoAberto =
        arquivoAtual === caminho ||
        (diretorio && arquivoAtual?.startsWith(caminho + '/'));

    if (contemArquivoAberto && alterado) {
        if (!confirm('O item contém alterações não salvas. Excluir mesmo assim?')) {
            return;
        }
    }

    try {
        await requisicao('/excluir', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                caminho
            })
        });

        // Limpa o editor se o arquivo aberto foi excluído.
        if (contemArquivoAberto) {
            limparEditor();
        }

        // Retorna ao diretório pai se a pasta atual foi excluída.
        if (
            diretorio &&
            (
                diretorioAtual === caminho ||
                diretorioAtual.startsWith(caminho + '/')
            )
        ) {
            diretorioAtual = caminhoPai(caminho);
        }

        await navegar(diretorioAtual);

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================================
// ATUALIZAR EXPLORADOR
// ==========================================================

async function atualizar() {
    if (alterado && !confirm('Descartar alterações não salvas?')) {
        return;
    }

    limparEditor();

    await navegar(diretorioAtual);
}

// ==========================================================
// CONTAGEM DE CARACTERES
// ==========================================================

function atualizarContagem() {
    elemento('charCount').textContent =
        editor.value.length + ' caracteres';
}

// ==========================================================
// ATALHOS DE TECLADO
// ==========================================================

document.addEventListener('keydown', event => {
    const ctrl = event.ctrlKey || event.metaKey;

    if (!ctrl) return;

    // Ctrl + S: salvar.
    if (event.key.toLowerCase() === 's') {
        event.preventDefault();
        salvarArquivo();
    }

    // Ctrl + Z e Ctrl + Y permanecem nativos do textarea.
});

// ==========================================================
// AVISO DE ALTERAÇÕES NÃO SALVAS
// ==========================================================

window.addEventListener('beforeunload', event => {
    if (alterado) {
        event.preventDefault();
        event.returnValue = '';
    }
});
// ==========================================================
// TECLA TAB: INSERIR ESPAÇOS NO EDITOR
// ==========================================================

editor.addEventListener('keydown', event => {
    if (event.key !== 'Tab') return;

    event.preventDefault();

    const inicio = editor.selectionStart;
    const fim = editor.selectionEnd;

    const espacamento = '    ';

    editor.setRangeText(
        espacamento,
        inicio,
        fim,
        'end'
    );

    // Dispara o evento input para atualizar o estado de salvamento.
    editor.dispatchEvent(new Event('input', {
        bubbles: true
    }));
});
// ==========================================================
// INICIALIZAÇÃO
// ==========================================================

navegar('');
atualizarContagem();
