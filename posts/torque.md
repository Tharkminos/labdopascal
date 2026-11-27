$$$ p5js



// ==========================================
// LABORATÓRIO DO PASCAL
// ROBÔ E A ESTRELA
// CANVAS FIXO: 400 x 850
// ==========================================

const W = 400;
const H = 850;

const COLUNAS = 6;
const LINHAS = 5;

const MAX_COMANDOS = 12;
const INTERVALO = 450;

let nivel = 0;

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

let cell = 60;
let boardX = 20;
let boardY = 145;

const cy = 570;
const seqY = 685;
const btnY = 775;

// ==========================================
// CONFIGURAÇÃO
// ==========================================

function setup() {
  let canvas = createCanvas(W, H);

  // Mantém o tamanho físico do canvas
  canvas.elt.style.setProperty("width", "400px", "important");
  canvas.elt.style.setProperty("height", "850px", "important");
  canvas.elt.style.setProperty("max-width", "none", "important");
  canvas.elt.style.display = "block";
  canvas.elt.style.touchAction = "none";

  pixelDensity(1);

  textFont("Arial");

  gerarFase();
}

function draw() {
  background("#eaf3ff");

  desenharJogo();

  controlarExecucao();
}

// ==========================================
// INTERFACE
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
  text("ROBÔ E A ESTRELA", 200, 32);

  textSize(16);
  textStyle(NORMAL);
  text("Fase " + (nivel + 1), 200, 68);

  // Instrução
  fill("#1e3a8a");
  textSize(17);
  textStyle(BOLD);
  text("Leve o robô até a estrela!", 200, 112);

  desenharTabuleiro();

  // Mensagem
  fill("#1e40af");
  textSize(15);
  textStyle(BOLD);
  text(mensagem, 200, 465);

  // Setas
  fill("#1e3a8a");
  textSize(18);
  text("1. Escolha as setas", 200, 490);

  desenharSetas();

  // Sequência
  fill("#1e3a8a");
  textSize(18);
  text("2. Sua sequência", 200, 660);

  desenharSequencia();

  // Botões
  desenharBotoes();
}

// ==========================================
// TABULEIRO
// ==========================================

function desenharTabuleiro() {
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

        rect(
          px + 5,
          py + 5,
          cell - 10,
          cell - 10,
          8
        );

        fill("white");
        textSize(23);
        text("■", px + 30, py + 30);
      }

      // Estrela
      if (x === estrela.x && y === estrela.y) {
        noStroke();
        textSize(33);
        text("⭐", px + 30, py + 30);
      }

      // Robô
      if (x === robo.x && y === robo.y) {
        noStroke();
        textSize(34);
        text("🤖", px + 30, py + 30);
      }
    }
  }
}

// ==========================================
// SETAS
// ==========================================

function desenharSetas() {
  let tam = 58;

  desenharBotaoSeta(
    200 - tam / 2,
    cy - 58,
    tam,
    "↑"
  );

  desenharBotaoSeta(
    200 - tam - 8,
    cy + 8,
    tam,
    "←"
  );

  desenharBotaoSeta(
    200 - tam / 2,
    cy + 8,
    tam,
    "↓"
  );

  desenharBotaoSeta(
    200 + 8,
    cy + 8,
    tam,
    "→"
  );
}

function desenharBotaoSeta(x, y, tam, simbolo) {
  let bloqueado =
    executando ||
    venceu ||
    perdeu ||
    comandos.length >= MAX_COMANDOS;

  noStroke();

  fill(bloqueado ? "#94a3b8" : "#3b82f6");

  rect(x, y, tam, tam, 12);

  fill("white");
  textAlign(CENTER, CENTER);
  textSize(32);

  text(
    simbolo,
    x + tam / 2,
    y + tam / 2
  );
}

// ==========================================
// SEQUÊNCIA DE COMANDOS
// ==========================================

function desenharSequencia() {
  let largura = 25;
  let espacamento = 5;

  let total =
    MAX_COMANDOS * largura +
    (MAX_COMANDOS - 1) * espacamento;

  let inicioX = (W - total) / 2;

  for (let i = 0; i < MAX_COMANDOS; i++) {

    let x = inicioX + i * (largura + espacamento);
    let y = seqY;

    fill("#ffffff");
    stroke("#93c5fd");
    strokeWeight(2);

    rect(x, y, largura, 43, 6);

    if (i < comandos.length) {

      // Destaca o comando que será executado
      if (executando && i === indiceComando) {
        fill("#facc15");
        noStroke();
        rect(x, y, largura, 43, 6);
      }

      fill("#1d4ed8");
      noStroke();

      textSize(20);

      text(
        simboloComando(comandos[i]),
        x + largura / 2,
        y + 21
      );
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

  if (venceu) {

    desenharBotao(
      85,
      btnY,
      230,
      48,
      "PRÓXIMA FASE →",
      "#2563eb"
    );

    return;
  }

  desenharBotao(
    35,
    btnY,
    150,
    48,
    "▶ JOGAR",
    executando ? "#94a3b8" : "#16a34a"
  );

  desenharBotao(
    215,
    btnY,
    150,
    48,
    "↺ LIMPAR",
    "#64748b"
  );
}

function desenharBotao(x, y, w, h, textoBotao, cor) {

  noStroke();
  fill(cor);

  rect(x, y, w, h, 12);

  fill("white");
  textAlign(CENTER, CENTER);
  textSize(17);
  textStyle(BOLD);

  text(
    textoBotao,
    x + w / 2,
    y + h / 2
  );
}

// ==========================================
// CLIQUES
// ==========================================

function mousePressed() {

  // Coordenadas internas do canvas
  let mx = mouseX;
  let my = mouseY;

  if (
    mx < 0 || mx > W ||
    my < 0 || my > H
  ) {
    return false;
  }

  // Próxima fase
  if (venceu) {

    if (
      clicou(mx, my, 85, btnY, 230, 48)
    ) {
      nivel++;
      gerarFase();
    }

    return false;
  }

  // Jogar
  if (clicou(mx, my, 35, btnY, 150, 48)) {
    iniciarExecucao();
    return false;
  }

  // Limpar
  if (clicou(mx, my, 215, btnY, 150, 48)) {
    limparFase();
    return false;
  }

  // Setas
  if (!executando && !perdeu) {
    verificarSetas(mx, my);
  }

  return false;
}

function clicou(mx, my, x, y, w, h) {

  return (
    mx >= x &&
    mx <= x + w &&
    my >= y &&
    my <= y + h
  );
}

// ==========================================
// IDENTIFICAR CLIQUES NAS SETAS
// ==========================================

function verificarSetas(mx, my) {

  let tam = 58;

  if (
    clicou(
      mx,
      my,
      200 - tam / 2,
      cy - 58,
      tam,
      tam
    )
  ) {
    adicionarComando("cima");
  }

  else if (
    clicou(
      mx,
      my,
      200 - tam - 8,
      cy + 8,
      tam,
      tam
    )
  ) {
    adicionarComando("esquerda");
  }

  else if (
    clicou(
      mx,
      my,
      200 - tam / 2,
      cy + 8,
      tam,
      tam
    )
  ) {
    adicionarComando("baixo");
  }

  else if (
    clicou(
      mx,
      my,
      200 + 8,
      cy + 8,
      tam,
      tam
    )
  ) {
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

  if (executando || venceu || perdeu) return;

  if (comandos.length === 0) {
    mensagem = "Escolha algumas setas primeiro!";
    return;
  }

  // Reinicia a posição antes de executar
  robo = { x: 0, y: 4 };

  executando = true;
  indiceComando = 0;

  proximoMovimento = millis() + INTERVALO;

  mensagem = "O robô está andando!";
}

function controlarExecucao() {

  if (!executando) return;

  if (millis() < proximoMovimento) return;

  // Acabaram os comandos
  if (indiceComando >= comandos.length) {

    executando = false;

    if (!venceu && !perdeu) {
      mensagem = "Fim dos comandos! Tente outro caminho.";
    }

    return;
  }

  // Executa somente um comando
  let direcao = comandos[indiceComando];

  moverRobo(direcao);

  indiceComando++;

  // Para imediatamente se vencer ou perder
  if (venceu || perdeu) {
    executando = false;
    return;
  }

  // Agenda o próximo movimento
  proximoMovimento = millis() + INTERVALO;
}

// ==========================================
// MOVIMENTAÇÃO DO ROBÔ
// ==========================================

function moverRobo(direcao) {

  let novoX = robo.x;
  let novoY = robo.y;

  if (direcao === "cima") novoY--;
  if (direcao === "baixo") novoY++;
  if (direcao === "esquerda") novoX--;
  if (direcao === "direita") novoX++;

  // Verifica limites
  if (
    novoX < 0 ||
    novoX >= COLUNAS ||
    novoY < 0 ||
    novoY >= LINHAS
  ) {

    perdeu = true;
    executando = false;

    mensagem = "Ops! O robô saiu do caminho.";

    return;
  }

  // Verifica obstáculos
  if (temObstaculo(novoX, novoY)) {

    perdeu = true;
    executando = false;

    mensagem = "Ops! O robô encontrou um obstáculo.";

    return;
  }

  // Movimento válido
  robo.x = novoX;
  robo.y = novoY;

  // Verifica chegada
  if (
    robo.x === estrela.x &&
    robo.y === estrela.y
  ) {

    venceu = true;
    executando = false;

    mensagem = "Você conseguiu! Parabéns! ⭐";
  }
}

// ==========================================
// LIMPAR FASE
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
// QUANTIDADE DE OBSTÁCULOS
// ==========================================

function n(lvl) {

  return floor(lvl / 4) + 1;

}

// ==========================================
// GERAR FASE
// ==========================================

function gerarFase() {

  executando = false;
  venceu = false;
  perdeu = false;

  comandos = [];
  indiceComando = 0;

  robo = { x: 0, y: 4 };
  estrela = { x: 5, y: 0 };

  mensagem = "Monte o caminho até a estrela!";

  // Limite de obstáculos para manter
  // a possibilidade de uma rota curta.
  let quantidade = min(n(nivel), 18);

  obstaculos = [];

  let tentativas = 0;

  while (tentativas < 2000) {

    tentativas++;

    obstaculos = [];

    while (obstaculos.length < quantidade) {

      let x = floor(random(COLUNAS));
      let y = floor(random(LINHAS));

      // Preserva início e destino
      if (
        (x === robo.x && y === robo.y) ||
        (x === estrela.x && y === estrela.y)
      ) {
        continue;
      }

      if (!temObstaculo(x, y)) {
        obstaculos.push({ x, y });
      }
    }

    // Exige caminho que caiba na sequência
    let distancia = distanciaMinima();

    if (
      distancia !== -1 &&
      distancia <= MAX_COMANDOS
    ) {
      return;
    }
  }

  // Segurança: fase sem obstáculos
  obstaculos = [];
}

// ==========================================
// VERIFICAR OBSTÁCULOS
// ==========================================

function temObstaculo(x, y) {

  return obstaculos.some(
    o => o.x === x && o.y === y
  );

}

// ==========================================
// BFS: DISTÂNCIA MÍNIMA
// ==========================================

function distanciaMinima() {

  let fila = [
    {
      x: robo.x,
      y: robo.y,
      passos: 0
    }
  ];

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

    if (
      atual.x === estrela.x &&
      atual.y === estrela.y
    ) {
      return atual.passos;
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

      fila.push({
        x: nx,
        y: ny,
        passos: atual.passos + 1
      });
    }
  }

  return -1;
}

$$$