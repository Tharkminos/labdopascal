
from flask import (
    Blueprint, render_template, request,
    jsonify, session, abort
)

from pathlib import Path
from functools import wraps
import secrets
import os
import shutil
import tempfile


arquivos_bp = Blueprint(
    "gerenciador_arquivos",
    __name__,
    url_prefix="/admin/arquivos"
)


# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

BASE_DIR = Path("/var/www/labdopascal").resolve()

MAX_SIZE = 2 * 1024 * 1024

BLOQUEADOS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules"
}

# Arquivos que não devem ser manipulados pelo editor.
ARQUIVOS_PROTEGIDOS = {
    "site.db",
    "app.py",
    "config.py",
    "gerenciador_arquivos.py"
}


# ==========================================================
# AUTORIZAÇÃO
# ==========================================================

def administrador(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        if not session.get("id"):
            abort(401)

        # O SQLite pode fornecer 1 como inteiro ou como booleano.
        if session.get("admin") not in (1, True):
            abort(403)

        return f(*args, **kwargs)

    return wrapper


def verificar_csrf():

    token = request.headers.get("X-CSRF-Token")

    if not token or token != session.get("arquivos_csrf"):
        abort(403)


# ==========================================================
# SEGURANÇA DE CAMINHOS
# ==========================================================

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

    destino = BASE_DIR / relativo

    # Verifica links simbólicos em todos os componentes.
    atual = BASE_DIR

    for parte in relativo.parts:
        atual = atual / parte

        if atual.is_symlink():
            abort(403)

    try:
        destino_resolvido = destino.resolve(strict=False)
    except (OSError, RuntimeError):
        abort(403)

    if not destino_resolvido.is_relative_to(BASE_DIR):
        abort(403)

    return destino_resolvido


def verificar_arquivo_protegido(caminho):

    if caminho.name in ARQUIVOS_PROTEGIDOS:
        abort(403)


# ==========================================================
# INTERFACE
# ==========================================================

@arquivos_bp.route("/")
@administrador
def index():

    if "arquivos_csrf" not in session:
        session["arquivos_csrf"] = secrets.token_urlsafe(32)

    return render_template(
        "gerenciador_arquivos.html",
        csrf_token=session["arquivos_csrf"]
    )


# ==========================================================
# LISTAR DIRETÓRIO
# ==========================================================

@arquivos_bp.route("/listar")
@administrador
def listar():

    caminho = request.args.get("caminho", "")

    diretorio = caminho_seguro(caminho)

    if not diretorio.is_dir():
        abort(404)

    arquivos = []

    try:
        itens = sorted(
            diretorio.iterdir(),
            key=lambda x: (not x.is_dir(), x.name.lower())
        )

        for item in itens:

            if item.name.startswith("."):
                continue

            if item.name in BLOQUEADOS:
                continue

            if item.is_symlink():
                continue

            if item.is_dir():
                tamanho = 0
            elif item.is_file():
                tamanho = item.stat().st_size
            else:
                continue

            arquivos.append({
                "nome": item.name,
                "diretorio": item.is_dir(),
                "tamanho": tamanho
            })

    except OSError:
        abort(403)

    return jsonify({
        "caminho": caminho,
        "arquivos": arquivos
    })


# ==========================================================
# ABRIR ARQUIVO
# ==========================================================

@arquivos_bp.route("/abrir")
@administrador
def abrir():

    caminho = request.args.get("caminho", "")

    arquivo = caminho_seguro(caminho)

    if not arquivo.is_file():
        abort(404)

    verificar_arquivo_protegido(arquivo)

    if arquivo.stat().st_size > MAX_SIZE:
        return jsonify({
            "erro": "Arquivo muito grande"
        }), 413

    try:
        conteudo = arquivo.read_text(encoding="utf-8")

    except UnicodeDecodeError:
        return jsonify({
            "erro": "Arquivo não é texto UTF-8"
        }), 415

    except OSError:
        abort(403)

    return jsonify({
        "nome": arquivo.name,
        "conteudo": conteudo
    })


# ==========================================================
# SALVAR ARQUIVO
# ==========================================================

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
        return jsonify({
            "erro": "Arquivo muito grande"
        }), 413

    arquivo = caminho_seguro(caminho)

    if not arquivo.is_file():
        abort(404)

    verificar_arquivo_protegido(arquivo)

    temporario = None

    try:
        # Cria arquivo temporário exclusivo no mesmo diretório.
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=arquivo.parent,
            prefix=".editor_",
            suffix=".tmp",
            delete=False
        ) as temp:

            temporario = Path(temp.name)
            temp.write(conteudo)

        os.replace(temporario, arquivo)

    except OSError:
        abort(500)

    finally:
        if temporario and temporario.exists():
            temporario.unlink()

    return jsonify({
        "sucesso": True
    })


# ==========================================================
# CRIAR ARQUIVOS E PASTAS
# ==========================================================

@arquivos_bp.route("/criar", methods=["POST"])
@administrador
def criar():

    verificar_csrf()

    dados = request.get_json(silent=True) or {}

    caminho = caminho_seguro(dados.get("caminho"))

    if caminho == BASE_DIR:
        abort(403)

    verificar_arquivo_protegido(caminho)

    if caminho.exists():
        return jsonify({
            "erro": "Já existe um arquivo ou pasta com esse nome"
        }), 409

    if not caminho.parent.is_dir():
        abort(404)

    try:
        if dados.get("tipo") == "pasta":
            caminho.mkdir()
        elif dados.get("tipo") == "arquivo":
            caminho.touch(exist_ok=False)
        else:
            abort(400)

    except FileExistsError:
        return jsonify({
            "erro": "Já existe"
        }), 409

    except OSError:
        abort(403)

    return jsonify({
        "sucesso": True
    })


# ==========================================================
# EXCLUIR ARQUIVOS E PASTAS
# ==========================================================

@arquivos_bp.route("/excluir", methods=["POST"])
@administrador
def excluir():

    verificar_csrf()

    dados = request.get_json(silent=True) or {}

    caminho = caminho_seguro(dados.get("caminho"))

    if caminho == BASE_DIR or not caminho.exists():
        abort(404)

    verificar_arquivo_protegido(caminho)

    try:
        if caminho.is_dir():
            shutil.rmtree(caminho)
        else:
            caminho.unlink()

    except OSError:
        abort(403)

    return jsonify({
        "sucesso": True
    })


# ==========================================================
# RENOMEAR ARQUIVOS E PASTAS
# ==========================================================

@arquivos_bp.route("/renomear", methods=["POST"])
@administrador
def renomear():

    verificar_csrf()

    dados = request.get_json(silent=True) or {}

    origem = caminho_seguro(dados.get("origem"))

    nome = dados.get("nome")

    if not isinstance(nome, str) or not nome.strip():
        abort(400)

    nome = nome.strip()

    if (
        nome in {".", ".."}
        or "/" in nome
        or "\\" in nome
        or "\x00" in nome
        or nome.startswith(".")
    ):
        abort(400)

    if not origem.exists() or origem == BASE_DIR:
        abort(404)

    verificar_arquivo_protegido(origem)

    destino = caminho_seguro(
        str(origem.parent.relative_to(BASE_DIR) / nome)
    )

    verificar_arquivo_protegido(destino)

    if destino.exists():
        return jsonify({
            "erro": "Já existe um arquivo com esse nome"
        }), 409

    try:
        origem.rename(destino)

    except OSError:
        abort(403)

    return jsonify({
        "sucesso": True
    })
