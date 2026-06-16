
from functools import wraps

from flask import session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash

import db


# Credenciais do admin fixo, garantido na inicializacao do app.
ADMIN_EMAIL = "admin@sda.com"
ADMIN_SENHA = "admin123"
ADMIN_NOME = "Administrador"


def garantir_admin_fixo():
    """Cria o admin padrao caso ainda nao exista nenhum no banco."""
    existe = db.consultar_um(
        "SELECT id_usuario FROM usuarios WHERE email = %s", (ADMIN_EMAIL,)
    )
    if existe:
        # Garante perfil admin e redefine o hash da senha padrao
        # (o hash do arquivo .sql e apenas um placeholder).
        db.executar(
            "UPDATE usuarios SET perfil = 'admin', senha_hash = %s WHERE email = %s",
            (generate_password_hash(ADMIN_SENHA), ADMIN_EMAIL),
        )
        return
    db.executar(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil) "
        "VALUES (%s, %s, %s, 'admin')",
        (ADMIN_NOME, ADMIN_EMAIL, generate_password_hash(ADMIN_SENHA)),
    )


def registrar_usuario(nome, email, senha):
    """Cria um usuario comum. Retorna (ok, mensagem)."""
    if not nome or not email or not senha:
        return False, "Preencha todos os campos."
    ja_existe = db.consultar_um(
        "SELECT id_usuario FROM usuarios WHERE email = %s", (email,)
    )
    if ja_existe:
        return False, "Ja existe uma conta com este email."
    db.executar(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil) "
        "VALUES (%s, %s, %s, 'comum')",
        (nome, email, generate_password_hash(senha)),
    )
    return True, "Conta criada com sucesso! Faca login para continuar."


def autenticar(email, senha):
    """Valida credenciais. Retorna o dict do usuario ou None."""
    usuario = db.consultar_um(
        "SELECT * FROM usuarios WHERE email = %s", (email,)
    )
    if usuario and check_password_hash(usuario["senha_hash"], senha):
        return usuario
    return None


def login_sessao(usuario):
    """Salva os dados do usuario na sessao."""
    session["usuario_id"] = usuario["id_usuario"]
    session["usuario_nome"] = usuario["nome"]
    session["usuario_perfil"] = usuario["perfil"]


def logout_sessao():
    session.clear()


def usuario_logado():
    return "usuario_id" in session


def eh_admin():
    return session.get("usuario_perfil") == "admin"


def login_obrigatorio(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not usuario_logado():
            flash("Faca login para acessar o sistema.", "erro")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def admin_obrigatorio(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not usuario_logado():
            flash("Faca login para acessar o sistema.", "erro")
            return redirect(url_for("login"))
        if not eh_admin():
            flash("Acesso restrito a administradores.", "erro")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return wrapper
