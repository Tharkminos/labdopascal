
from flask import (
    Blueprint, render_template, request,
    jsonify, session, abort
)

from pathlib import Path
from functools import wraps
import secrets
import os

arquivos_bp = Blueprint(
    "gerenciador_arquivos",
    __name__,
    url_prefix="/admin/arquivos"
)

# Diretório principal do site
BASE_DIR = Path("/var/www/labdopascal").resolve()

# Limite de leitura e edição: 2 MB
MAX_SIZE = 2 * 1024 * 1024

# Diretórios que não devem aparecer no gerenciador
BLOQUEADOS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules"
}


# ================= AUTORIZAÇÃO =================

def administrador(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        if not session.get("id"):
            abort(401)

        if session.get("admin") is not True:
            abort(403)

        return f(*args, **kwargs)

    return wrapper


def verificar_csrf():
    token = request.headers.get("X-CSRF-Token")

    if not token or token != session.get("arquivos_csrf"):
        abort(403)


# ================= SEGURANÇA DE CAMINHOS =================

def caminho_seguro(caminho):

    if not isinstance(caminho, str):
        abort(400)

    caminho = caminho.strip()

    if "\x00" in caminho:
        abort(400)

    relativo = Path(caminho)

    if relativo.is_absolute() or ".." in relativo.parts:
        abort(403)

    if any(parte.startswith(".") for parte in relativo.parts):
        abort(403)

    if any(parte in BLOQUEADOS for parte in relativo.parts):
        abort(403)

    destino = (BASE_DIR / relativo).resolve()

    if not destino.is_relative_to(BASE_DIR):
        abort(403)

    # Não permitir acesso a links simbólicos
    atual = BASE_DIR

    for parte in relativo.parts:
        atual = atual / parte

        if atual.is_symlink():
            abort(403)

    return destino


# ================= INTERFACE =================

@arquivos_bp.route("/")
@administrador
def index():

    if "arquivos_csrf" not in session:
        session["arquivos_csrf"] = secrets.token_urlsafe(32)

    return render_template(
        "gerenciador_arquivos.html",
        csrf_token=session["arquivos_csrf"]
    )


# ================= LISTAR DIRETÓRIO =================

@arquivos_bp.route("/listar")
@administrador
def listar():

    caminho = request.args.get("caminho", "")

    diretorio = caminho_seguro(caminho)

    if not diretorio.is_dir():
        abort(404)

    arquivos = []

    for item in sorted(
        diretorio.iterdir(),
        key=lambda x: (not x.is_dir(), x.name.lower())
    ):

        if item.name.startswith(".") or item.name in BLOQUEADOS:
            continue

        if item.is_symlink():
            continue

        arquivos.append({
            "nome": item.name,
            "diretorio": item.is_dir(),
            "tamanho": item.stat().st_size if item.is_file() else 0
        })

    return jsonify({
        "caminho": caminho,
        "arquivos": arquivos
    })


# ================= ABRIR ARQUIVO =================

@arquivos_bp.route("/abrir")
@administrador
def abrir():

    caminho = request.args.get("caminho", "")
    arquivo = caminho_seguro(caminho)

    if not arquivo.is_file():
        abort(404)

    if arquivo.stat().st_size > MAX_SIZE:
        return jsonify({"erro": "Arquivo muito grande"}), 413

    try:
        conteudo = arquivo.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return jsonify({"erro": "Arquivo não é texto UTF-8"}), 415

    return jsonify({
        "nome": arquivo.name,
        "conteudo": conteudo
    })


# ================= SALVAR ARQUIVO =================

@arquivos_bp.route("/salvar", methods=["POST"])
@administrador
def salvar():

    verificar_csrf()

    dados = request.get_json(silent=True) or {}

    caminho = dados.get("caminho")
    conteudo = dados.get("conteudo")

    if not isinstance(conteudo, str):
        abort(400)

    if len(conteudo.encode("utf-8")) > MAX_SIZE:
        return jsonify({"erro": "Arquivo muito grande"}), 413

    arquivo = caminho_seguro(caminho)

    if not arquivo.is_file():
        abort(404)

    temporario = arquivo.with_name(
        arquivo.name + ".tmp"
    )

    try:
        temporario.write_text(conteudo, encoding="utf-8")
        os.replace(temporario, arquivo)

    finally:
        if temporario.exists():
            temporario.unlink()

    return jsonify({"sucesso": True})


# ================= CRIAR ARQUIVO =================

@arquivos_bp.route("/criar", methods=["POST"])
@administrador
def criar():

    verificar_csrf()

    dados = request.get_json(silent=True) or {}

    caminho = caminho_seguro(dados.get("caminho"))

    if caminho.exists():
        return jsonify({"erro": "Já existe"}), 409

    if not caminho.parent.is_dir():
        abort(404)

    if dados.get("tipo") == "pasta":
        caminho.mkdir()
    else:
        caminho.touch()

    return jsonify({"sucesso": True})


# ================= EXCLUIR =================

@arquivos_bp.route("/excluir", methods=["POST"])
@administrador

import shutil

@arquivos_bp.route("/excluir", methods=["POST"])
@administrador
def excluir():

    verificar_csrf()

    dados = request.get_json(silent=True) or {}

    caminho = caminho_seguro(dados.get("caminho"))

    if caminho == BASE_DIR or not caminho.exists():
        abort(404)

    if caminho.is_dir():
        shutil.rmtree(caminho)
    else:
        caminho.unlink()

    return jsonify({"sucesso": True})

