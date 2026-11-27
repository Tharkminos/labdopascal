$$$ p5js


// ==========================================
// LABORATÓRIO DO PASCAL
// JOGO: ROBÔ E A ESTRELA
// ==========================================

const W = 400;
const H = 850;

const COLUNAS = 6;
const LINHAS = 5;

const MAX_COMANDOS = 8;
const INTERVALO = 450;

let escala;
let offsetX;
let offsetY;

let nivel = 0;

let tabuleiro = [];
let obstaculos = [];

let robo = { x: 0, y: 4 };
let estrela = { x: 5, y: 0 };

let comandos = [];

let executando = false;
let venceu = false;
let perdeu = false;

let indiceComando = 0;
let proximoMovimento = 0;

let mensagem = "Monte o caminho até a estrela!";

let cell;
let boardX;
let boardY;

let cy = 590;
let seqY = 705;
let btnY = 815;

// ==========================================
// CONFIGURAÇÃO
// ==========================================

function setup() {
  createCanvas(windowWidth, windowHeight);

  textFont("Arial");

  calcularEscala();
  gerarFase();
}

function windowResized() {
  resizeCanvas(windowWidth, windowHeight);
  calcularEscala();
}

function calcularEscala() {
  escala = min(width / W, height / H);

  offsetX = (width - W * escala) / 2;
  offsetY = (height - H * escala) / 2;
}

// ==========================================
// DESENHO PRINCIPAL
// ==========================================

function draw() {
  background("#eaf3ff");

  push();

  translate(offsetX, offsetY);
  scale(escala);

  desenharJogo();

  pop();

  // A execução é controlada separadamente.
  // Não existe movimento automático no draw().
  controlarExecucao();
}

// ==========================================
// DESENHAR INTERFACE
// ==========================================

function desenharJogo() {
  background("#eaf3ff");

  // Cabeçalho
  noStroke();
  fill("#2563eb");
  rect(0, 0, W, 95);

  fill("white");
  textAlign(CENTER, CENTER);

  textSize(25);
  textStyle(BOLD);
  text("ROBÔ E A ESTRELA", W / 2, 32);

  textSize(16);
  textStyle(NORMAL);
  text("Fase " + (nivel + 1), W / 2, 68);

  // Instrução
  fill("#1e3a8a");
  textSize(17);
  textStyle(BOLD);
  text("Leve o robô até a estrela!", W / 2, 112);

  // Tabuleiro
  desenharTabuleiro();

  // Mensagem
  fill("#1e40af");
  textSize(15);
  textStyle(BOLD);
  text(mensagem, W / 2, 475);

  // Área dos comandos
  fill("#1e3a8a");
  textSize(19);
  text("1. Escolha as setas", W / 2, 525);

  desenharSetas();

  // Sequência
  fill("#1e3a8a");
  textSize(19);
  text("2. Sua sequência", W / 2, 675);

  desenharSequencia();

  // Botões
  desenharBotoes();
}

// ==========================================
// TABULEIRO
// ==========================================

function desenharTabuleiro() {
  cell = min(62, (W - 32) / COLUNAS);

  boardX = (W - COLUNAS * cell) / 2;
  boardY = 145;

  for (let y = 0; y < LINHAS; y++) {
    for (let x = 0; x < COLUNAS; x++) {
      let px = boardX + x * cell;
      let py = boardY + y * cell;

      fill("#ffffff");
      stroke("#bfdbfe");
      strokeWeight(2);
      rect(px, py, cell, cell, 8);

      // Obstáculos
      if (temObstaculo(x, y)) {
        noStroke();
        fill("#64748b");
        rect(px + 5, py + 5, cell - 10, cell - 10, 8);

        fill("#ffffff");
        textSize(23);
        text("■", px + cell / 2, py + cell / 2);
      }

      // Estrela
      if (x === estrela.x && y === estrela.y) {
        noStroke();
        textSize(33);
        text("⭐", px + cell / 2, py + cell / 2);
      }

      // Robô
      if (x === robo.x && y === robo.y) {
        noStroke();
        textSize(34);
        text("🤖", px + cell / 2, py + cell / 2);
      }
    }
  }
}

// ==========================================
// SETAS
// ==========================================

function desenharSetas() {
  let tam = 58;

  desenharBotaoSeta(W / 2 - tam / 2, cy - 58, tam, "↑", "cima");

  desenharBotaoSeta(W / 2 - tam - 8, cy + 8, tam, "←", "esquerda");

  desenharBotaoSeta(W / 2 - tam / 2, cy + 8, tam, "↓", "baixo");

  desenharBotaoSeta(W / 2 + 8, cy + 8, tam, "→", "direita");
}

function desenharBotaoSeta(x, y, tam, simbolo, direcao) {
  let bloqueado = executando || venceu || perdeu ||
                  comandos.length >= MAX_COMANDOS;

  fill(bloqueado ? "#94a3b8" : "#3b82f6");
  noStroke();
  rect(x, y, tam, tam, 12);

  fill("white");
  textAlign(CENTER, CENTER);
  textSize(32);
  text(simbolo, x + tam / 2, y + tam / 2);
}

// ==========================================
// SEQUÊNCIA DE COMANDOS
// ==========================================

function desenharSequencia() {
  let largura = 39;
  let espacamento = 7;

  let total = MAX_COMANDOS * largura +
              (MAX_COMANDOS - 1) * espacamento;

  let inicioX = (W - total) / 2;

  for (let i = 0; i < MAX_COMANDOS; i++) {
    let x = inicioX + i * (largura + espacamento);
    let y = seqY + 27;

    fill("#ffffff");
    stroke("#93c5fd");
    strokeWeight(2);
    rect(x, y, largura, 43, 8);

    if (i < comandos.length) {
      fill("#1d4ed8");
      noStroke();
      textSize(25);
      text(simboloComando(comandos[i]), x + largura / 2, y + 22);
    }
  }
}

function simboloComando(comando) {
  if (comando === "cima") return "↑";
  if (comando === "baixo") return "↓";
  if (comando === "esquerda") return "←";
  if (comando === "direita") return "→";
  return "?";
}

// ==========================================
// BOTÕES
// ==========================================

function desenharBotoes() {
  desenharBotao(35, btnY, 150, 48, "▶ JOGAR", "#16a34a");

  desenharBotao(215, btnY, 150, 48, "↺ LIMPAR", "#64748b");

  if (venceu) {
    desenharBotao(85, btnY + 65, 230, 48, "PRÓXIMA FASE →", "#2563eb");
  }
}

function desenharBotao(x, y, w, h, textoBotao, cor) {
  noStroke();
  fill(cor);
  rect(x, y, w, h, 12);

  fill("white");
  textAlign(CENTER, CENTER);
  textSize(17);
  textStyle(BOLD);
  text(textoBotao, x + w / 2, y + h / 2);
}

// ==========================================
// CLIQUES
// ==========================================

function mousePressed() {
  let mx = (mouseX - offsetX) / escala;
  let my = (mouseY - offsetY) / escala;

  // Bloqueia cliques fora da área do jogo
  if (mx < 0 || mx > W || my < 0 || my > H) {
    return;
  }

  // Não permite alterar comandos durante a execução
  if (!executando && !venceu && !perdeu) {
    verificarSetas(mx, my);
  }

  // Jogar
  if (clicou(mx, my, 35, btnY, 150, 48)) {
    iniciarExecucao();
    return;
  }

  // Limpar
  if (clicou(mx, my, 215, btnY, 150, 48)) {
    limparFase();
    return;
  }

  // Próxima fase
  if (venceu && clicou(mx, my, 85, btnY + 65, 230, 48)) {
    nivel++;
    gerarFase();
    return;
  }
}

function clicou(mx, my, x, y, w, h) {
  return mx >= x && mx <= x + w &&
         my >= y && my <= y + h;
}

// ==========================================
// IDENTIFICAR CLIQUES NAS SETAS
// ==========================================

function verificarSetas(mx, my) {
  let tam = 58;

  if (clicou(mx, my, W / 2 - tam / 2, cy - 58, tam, tam)) {
    adicionarComando("cima");
  }

  else if (clicou(mx, my, W / 2 - tam - 8, cy + 8, tam, tam)) {
    adicionarComando("esquerda");
  }

  else if (clicou(mx, my, W / 2 - tam / 2, cy + 8, tam, tam)) {
    adicionarComando("baixo");
  }

  else if (clicou(mx, my, W / 2 + 8, cy + 8, tam, tam)) {
    adicionarComando("direita");
  }
}

function adicionarComando(direcao) {
  if (comandos.length >= MAX_COMANDOS) return;

  comandos.push(direcao);
}

// ==========================================
// EXECUÇÃO DOS COMANDOS
// ==========================================

function iniciarExecucao() {
  // Evita iniciar duas execuções simultâneas
  if (executando || venceu || perdeu) return;

  if (comandos.length === 0) {
    mensagem = "Escolha algumas setas primeiro!";
    return;
  }

  executando = true;
  indiceComando = 0;

  // Executa o primeiro comando após o intervalo
  proximoMovimento = millis() + INTERVALO;

  mensagem = "O robô está andando!";
}

function controlarExecucao() {
  if (!executando) return;

  // Aguarda o momento do próximo movimento
  if (millis() < proximoMovimento) return;

  // Verifica se ainda existem comandos
  if (indiceComando >= comandos.length) {
    finalizarExecucao();
    return;
  }

  // Executa exatamente um comando
  let direcao = comandos[indiceComando];

  moverRobo(direcao);

  indiceComando++;

  // Verifica vitória ou derrota
  if (robo.x === estrela.x && robo.y === estrela.y) {
    executando = false;
    venceu = true;
    mensagem = "Você conseguiu! Parabéns! ⭐";
    return;
  }

  if (perdeu) {
    executando = false;
    return;
  }

  // Agenda o próximo comando
  proximoMovimento = millis() + INTERVALO;

  // Se terminou a sequência, finaliza após o movimento
  if (indiceComando >= comandos.length) {
    // O próximo ciclo encerrará a execução.
    return;
  }
}

function finalizarExecucao() {
  executando = false;

  if (!venceu && !perdeu) {
    mensagem = "Fim dos comandos! Tente outro caminho.";
  }
}

// ==========================================
// MOVIMENTAÇÃO
// ==========================================

function moverRobo(direcao) {
  let novoX = robo.x;
  let novoY = robo.y;

  if (direcao === "cima") novoY--;
  if (direcao === "baixo") novoY++;
  if (direcao === "esquerda") novoX--;
  if (direcao === "direita") novoX++;

  // Impede sair do tabuleiro
  if (
    novoX < 0 ||
    novoX >= COLUNAS ||
    novoY < 0 ||
    novoY >= LINHAS
  ) {
    perdeu = true;
    mensagem = "Ops! O robô saiu do caminho.";
    return;
  }

  // Impede atravessar obstáculos
  if (temObstaculo(novoX, novoY)) {
    perdeu = true;
    mensagem = "Ops! O robô encontrou um obstáculo.";
    return;
  }

  robo.x = novoX;
  robo.y = novoY;
}

// ==========================================
// LIMPAR E REINICIAR
// ==========================================

function limparFase() {
  executando = false;
  venceu = false;
  perdeu = false;

  indiceComando = 0;
  comandos = [];

  robo = { x: 0, y: 4 };

  mensagem = "Monte o caminho até a estrela!";
}

// ==========================================
// GERAÇÃO DE FASES
// ==========================================

function n(lvl) {
  return floor(lvl / 4) + 1;
}

function gerarFase() {
  executando = false;
  venceu = false;
  perdeu = false;

  comandos = [];
  indiceComando = 0;

  robo = { x: 0, y: 4 };
  estrela = { x: 5, y: 0 };

  mensagem = "Monte o caminho até a estrela!";

  let quantidade = min(n(nivel), 28);

  obstaculos = [];

  // Tenta gerar um tabuleiro com caminho possível
  let tentativas = 0;

  while (tentativas < 1000) {
    tentativas++;

    obstaculos = [];

    while (obstaculos.length < quantidade) {
      let x = floor(random(COLUNAS));
      let y = floor(random(LINHAS));

      // Não coloca obstáculos no início ou na estrela
      if ((x === robo.x && y === robo.y) ||
          (x === estrela.x && y === estrela.y)) {
        continue;
      }

      if (!temObstaculo(x, y)) {
        obstaculos.push({ x, y });
      }
    }

    if (existeCaminho()) {
      return;
    }
  }

  // Segurança: se não encontrar uma fase possível,
  // cria um tabuleiro sem obstáculos.
  obstaculos = [];
}

// ==========================================
// VERIFICAR OBSTÁCULOS
// ==========================================

function temObstaculo(x, y) {
  return obstaculos.some(o => o.x === x && o.y === y);
}

// ==========================================
// BUSCA DE CAMINHO (BFS)
// ==========================================

function existeCaminho() {
  let fila = [{ x: robo.x, y: robo.y }];
  let visitados = new Set();

  visitados.add(robo.x + "," + robo.y);

  let direcoes = [
    { x: 0, y: -1 },
    { x: 0, y: 1 },
    { x: -1, y: 0 },
    { x: 1, y: 0 }
  ];

  while (fila.length > 0) {
    let atual = fila.shift();

    if (atual.x === estrela.x && atual.y === estrela.y) {
      return true;
    }

    for (let d of direcoes) {
      let nx = atual.x + d.x;
      let ny = atual.y + d.y;

      if (
        nx < 0 || nx >= COLUNAS ||
        ny < 0 || ny >= LINHAS
      ) {
        continue;
      }

      if (temObstaculo(nx, ny)) continue;

      let chave = nx + "," + ny;

      if (visitados.has(chave)) continue;

      visitados.add(chave);
      fila.push({ x: nx, y: ny });
    }
  }

  return false;
}


$$$