$$$ p5js


let nivel = 0;
let comandos = [];
let robo;
let executando = false;
let indice = 0;
let tempoPasso = 0;
let mensagem = "MONTE O CAMINHO!";
let resultado = "";

const W = 400;
const H = 850;

const COLUNAS = 6;
const LINHAS = 5;
const MAX_COMANDOS = 8;

let fases = {
  inicio: [0, 4],
  fim: [5, 0],
  obstaculos: []
};

let escala, offsetX, offsetY;
let cell, boardX, boardY;
let cy, seqY, btnY;

const direcoes = {
  cima: {x:0, y:-1, seta:"↑"},
  baixo: {x:0, y:1, seta:"↓"},
  esquerda: {x:-1, y:0, seta:"←"},
  direita: {x:1, y:0, seta:"→"}
};

function setup() {
  createCanvas(windowWidth, windowHeight);
  textFont("Arial");
  gerarFase();
}

function windowResized() {
  resizeCanvas(windowWidth, windowHeight);
}

function n(lvl) {
  return floor(lvl / 4) + 1;
}

// ================================================
// GERAÇÃO DAS FASES
// ================================================

function gerarFase() {
  let inicio = [0, 4];
  let fim = [5, 0];

  let quantidade = min(n(nivel), 28);
  let tentativa = 0;

  while (tentativa < 1000) {
    tentativa++;

    let obstaculos = [];

    while (obstaculos.length < quantidade) {
      let x = floor(random(COLUNAS));
      let y = floor(random(LINHAS));

      let ocupado =
        (x === inicio[0] && y === inicio[1]) ||
        (x === fim[0] && y === fim[1]) ||
        obstaculos.some(o => o[0] === x && o[1] === y);

      if (!ocupado) {
        obstaculos.push([x, y]);
      }
    }

    if (existeCaminho(inicio, fim, obstaculos)) {
      fases = {
        inicio: inicio,
        fim: fim,
        obstaculos: obstaculos
      };

      iniciarNivel();
      return;
    }
  }

  fases = {
    inicio: inicio,
    fim: fim,
    obstaculos: []
  };

  iniciarNivel();
}

// ================================================
// BUSCA BFS
// ================================================

function existeCaminho(inicio, fim, obstaculos) {
  let fila = [inicio];
  let visitados = new Set();

  visitados.add(inicio[0] + "," + inicio[1]);

  while (fila.length > 0) {
    let atual = fila.shift();

    let x = atual[0];
    let y = atual[1];

    if (x === fim[0] && y === fim[1]) {
      return true;
    }

    for (let d of Object.values(direcoes)) {
      let nx = x + d.x;
      let ny = y + d.y;

      if (
        nx < 0 || nx >= COLUNAS ||
        ny < 0 || ny >= LINHAS
      ) continue;

      let bloqueado = obstaculos.some(
        o => o[0] === nx && o[1] === ny
      );

      if (bloqueado) continue;

      let chave = nx + "," + ny;

      if (!visitados.has(chave)) {
        visitados.add(chave);
        fila.push([nx, ny]);
      }
    }
  }

  return false;
}

// ================================================
// DESENHO PRINCIPAL
// ================================================

function draw() {
  background(240, 246, 252);

  escala = min(width / W, height / H);

  offsetX = (width - W * escala) / 2;
  offsetY = (height - H * escala) / 2;

  push();

  translate(offsetX, offsetY);
  scale(escala);

  desenharJogo();
  atualizar();

  pop();
}

function desenharJogo() {

  // Cabeçalho
  noStroke();
  fill(35, 67, 110);
  rect(0, 0, W, 100);

  fill(255);
  textAlign(CENTER, CENTER);
  textStyle(BOLD);
  textSize(25);
  text("ROBÔ E A ESTRELA", W/2, 35);

  textSize(17);
  text("FASE " + (nivel + 1), W/2, 72);

  // Tabuleiro
  cell = min(62, (W - 32) / COLUNAS);
  boardX = (W - cell * COLUNAS) / 2;
  boardY = 130;

  fill(220, 230, 242);
  rect(
    boardX - 7,
    boardY - 7,
    cell * COLUNAS + 14,
    cell * LINHAS + 14,
    14
  );

  for (let y = 0; y < LINHAS; y++) {
    for (let x = 0; x < COLUNAS; x++) {

      let px = boardX + x * cell;
      let py = boardY + y * cell;

      let bloqueado = fases.obstaculos.some(
        o => o[0] === x && o[1] === y
      );

      fill(bloqueado ? color(105,120,140) : color(255));

      stroke(205,215,230);
      strokeWeight(2);

      rect(px+2,py+2,cell-4,cell-4,9);

      if (bloqueado) {
        noStroke();
        fill(255);
        textSize(22);
        text("✖",px+cell/2,py+cell/2);
      }
    }
  }

  // Estrela
  let gx = boardX + fases.fim[0]*cell + cell/2;
  let gy = boardY + fases.fim[1]*cell + cell/2;

  desenharEstrela(gx,gy,cell*0.34);

  // Robô
  desenharRobo(
    boardX + robo.x*cell + cell/2,
    boardY + robo.y*cell + cell/2,
    cell*0.65
  );

  // Mensagem
  fill(40,65,100);
  noStroke();
  textSize(18);
  textStyle(BOLD);
  text(mensagem,W/2,boardY+cell*LINHAS+35);

  // ==============================================
  // SETAS - ESPAÇO MAIOR
  // ==============================================

  cy = 590;

  desenharBotaoSeta(W/2,cy-58,"cima");
  desenharBotaoSeta(W/2-68,cy+8,"esquerda");
  desenharBotaoSeta(W/2,cy+8,"baixo");
  desenharBotaoSeta(W/2+68,cy+8,"direita");

  // ==============================================
  // SEQUÊNCIA
  // ==============================================

  seqY = 705;

  fill(35,65,100);
  textSize(18);
  text("SEQUÊNCIA DE COMANDOS",W/2,seqY);

  for(let i=0;i<MAX_COMANDOS;i++) {

    let x=25+i*44;
    let y=seqY+27;

    fill(
      i<comandos.length ?
      color(210,235,250) :
      color(255)
    );

    stroke(205);
    strokeWeight(2);

    rect(x,y,39,40,8);

    if(comandos[i]) {
      noStroke();
      fill(35,105,170);
      textSize(25);
      text(
        direcoes[comandos[i]].seta,
        x+19.5,
        y+20
      );
    }
  }

  // ==============================================
  // BOTÕES
  // ==============================================

  btnY = 815;

  desenharBotao(
    W/2-85,btnY,155,52,
    "▶ JOGAR",
    color(70,180,110)
  );

  desenharBotao(
    W/2+85,btnY,155,52,
    "↻ LIMPAR",
    color(240,165,65)
  );

  if(resultado==="proximo") {
    desenharBotao(
      W/2,btnY+65,210,48,
      "PRÓXIMA FASE →",
      color(65,145,220)
    );
  }

  if(resultado==="errou") {
    fill(200,65,65);
    textSize(17);
    text("TENTE NOVAMENTE!",W/2,btnY+65);
  }
}

// ================================================
// ELEMENTOS VISUAIS
// ================================================

function desenharBotaoSeta(x,y,d) {

  noStroke();
  fill(65,150,225);
  circle(x,y,58);

  fill(255);
  textAlign(CENTER,CENTER);
  textStyle(BOLD);
  textSize(34);

  text(direcoes[d].seta,x,y-1);
}

function desenharBotao(x,y,w,h,txt,cor) {

  noStroke();
  fill(cor);

  rectMode(CENTER);
  rect(x,y,w,h,12);
  rectMode(CORNER);

  fill(255);
  textAlign(CENTER,CENTER);
  textStyle(BOLD);
  textSize(17);

  text(txt,x,y);
}

function desenharRobo(x,y,s) {

  push();
  translate(x,y);

  stroke(60,90,120);
  strokeWeight(3);
  line(0,-s*0.42,0,-s*0.58);

  noStroke();
  fill(255,205,60);
  circle(0,-s*0.62,s*0.16);

  fill(70,150,225);
  stroke(40,100,160);
  strokeWeight(2);

  rectMode(CENTER);
  rect(0,0,s*0.72,s*0.70,s*0.15);

  noStroke();
  fill(255);

  circle(-s*0.15,-s*0.10,s*0.18);
  circle(s*0.15,-s*0.10,s*0.18);

  fill(40,60,90);

  circle(-s*0.15,-s*0.10,s*0.08);
  circle(s*0.15,-s*0.10,s*0.08);

  stroke(255);
  strokeWeight(2);

  line(-s*0.12,s*0.16,s*0.12,s*0.16);

  pop();
}

function desenharEstrela(x,y,r) {

  push();
  translate(x,y);

  fill(255,210,55);
  noStroke();

  beginShape();

  for(let i=0;i<10;i++) {

    let a=-HALF_PI+i*PI/5;
    let rr=i%2===0?r:r*0.45;

    vertex(cos(a)*rr,sin(a)*rr);
  }

  endShape(CLOSE);
  pop();
}

// ================================================
// INTERAÇÃO
// ================================================

function mousePressed() {

  let mx=(mouseX-offsetX)/escala;
  let my=(mouseY-offsetY)/escala;

  if(executando) return;

  if(dist(mx,my,W/2,cy-58)<31)
    adicionar("cima");

  if(dist(mx,my,W/2-68,cy+8)<31)
    adicionar("esquerda");

  if(dist(mx,my,W/2,cy+8)<31)
    adicionar("baixo");

  if(dist(mx,my,W/2+68,cy+8)<31)
    adicionar("direita");

  if(
    mx>W/2-165 && mx<W/2-5 &&
    my>btnY-26 && my<btnY+26
  ) {
    jogar();
  }

  if(
    mx>W/2+5 && mx<W/2+165 &&
    my>btnY-26 && my<btnY+26
  ) {
    iniciarNivel();
  }

  if(
    resultado==="proximo" &&
    mx>W/2-105 && mx<W/2+105 &&
    my>btnY+41 && my<btnY+89
  ) {
    nivel++;
    gerarFase();
  }
}

function adicionar(d) {

  if(
    comandos.length<MAX_COMANDOS &&
    resultado===""
  ) {
    comandos.push(d);
    mensagem="MUITO BEM! CONTINUE!";
  }
}

// ================================================
// EXECUÇÃO
// ================================================

function jogar() {

  if(comandos.length===0) {
    mensagem="ESCOLHA UMA SETA!";
    return;
  }

  robo={
    x:fases.inicio[0],
    y:fases.inicio[1]
  };

  executando=true;
  indice=0;
  tempoPasso=millis();

  resultado="";
  mensagem="VAMOS LÁ!";
}

function atualizar() {

  if(
    !executando ||
    millis()-tempoPasso<400
  ) return;

  tempoPasso=millis();

  if(indice>=comandos.length) {

    executando=false;
    resultado="errou";
    mensagem="FALTARAM COMANDOS!";

    return;
  }

  let d=direcoes[comandos[indice]];

  let nx=robo.x+d.x;
  let ny=robo.y+d.y;

  let bloqueado=fases.obstaculos.some(
    o=>o[0]===nx&&o[1]===ny
  );

  if(
    nx<0 || nx>=COLUNAS ||
    ny<0 || ny>=LINHAS ||
    bloqueado
  ) {

    executando=false;
    resultado="errou";
    mensagem="CAMINHO BLOQUEADO!";

    return;
  }

  robo.x=nx;
  robo.y=ny;

  indice++;

  if(
    robo.x===fases.fim[0] &&
    robo.y===fases.fim[1]
  ) {

    executando=false;
    resultado="proximo";
    mensagem="VOCÊ CONSEGUIU!";

    return;
  }

  if(indice>=comandos.length) {

    executando=false;
    resultado="errou";
    mensagem="TENTE OUTRO CAMINHO!";
  }
}

// ================================================
// REINICIALIZAÇÃO
// ================================================

function iniciarNivel() {

  robo={
    x:fases.inicio[0],
    y:fases.inicio[1]
  };

  comandos=[];
  executando=false;
  indice=0;
  resultado="";
  mensagem="MONTE O CAMINHO!";
}

$$$