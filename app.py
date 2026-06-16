

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, redirect, url_for, flash, session

import repositorio as repo
import auth


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "sistema-doacoes-alimentos")

# Garante o admin fixo no banco ao iniciar.
try:
    auth.garantir_admin_fixo()
except Exception as exc:  # pragma: no cover
    print(f"[aviso] Nao foi possivel verificar o admin fixo: {exc}")


# Disponibiliza dados do usuario logado para todos os templates.
@app.context_processor
def injetar_usuario():
    return {
        "usuario_logado": auth.usuario_logado(),
        "usuario_nome": session.get("usuario_nome"),
        "eh_admin": auth.eh_admin(),
    }


# ════════════════════════════════
# Autenticacao
# ════════════════════════════════
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")
        usuario = auth.autenticar(email, senha)
        if usuario:
            auth.login_sessao(usuario)
            flash(f"Bem-vindo(a), {usuario['nome']}!", "sucesso")
            return redirect(url_for("index"))
        flash("Email ou senha invalidos.", "erro")
    return render_template("login.html")


@app.route("/registrar", methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")
        ok, msg = auth.registrar_usuario(nome, email, senha)
        flash(msg, "sucesso" if ok else "erro")
        if ok:
            return redirect(url_for("login"))
    return render_template("registrar.html")


@app.route("/logout")
def logout():
    auth.logout_sessao()
    flash("Voce saiu da sua conta.", "sucesso")
    return redirect(url_for("login"))


# ════════════════════════════════
# Pagina inicial / Relatorio Geral
# ════════════════════════════════
@app.route("/")
@auth.login_obrigatorio
def index():
    return render_template("index.html", **repo.totais())


# ════════════════════════════════
# Doadores
# ════════════════════════════════
@app.route("/doadores")
@auth.login_obrigatorio
def doadores():
    return render_template("doadores.html", doadores=repo.listar_doadores())


@app.route("/doadores/cadastrar", methods=["POST"])
@auth.login_obrigatorio
def cadastrar_doador():
    f = request.form
    tipo = f.get("tipo")
    nome = f.get("nome", "").strip()
    email = f.get("email", "").strip()
    telefone = f.get("telefone", "").strip()
    endereco = f.get("endereco", "").strip()

    if tipo == "PF":
        repo.criar_doador_pf(nome, email, telefone, endereco, f.get("cpf", "").strip())
    else:
        repo.criar_doador_pj(nome, email, telefone, endereco,
                             f.get("cnpj", "").strip(), f.get("razao_social", "").strip())

    flash(f"Doador '{nome}' cadastrado com sucesso!", "sucesso")
    return redirect(url_for("doadores"))


# ════════════════════════════════
# Beneficiarios (por prioridade)
# ════════════════════════════════
@app.route("/beneficiarios")
@auth.login_obrigatorio
def beneficiarios():
    return render_template("beneficiarios.html", beneficiarios=repo.listar_beneficiarios())


@app.route("/beneficiarios/cadastrar", methods=["POST"])
@auth.login_obrigatorio
def cadastrar_beneficiario():
    f = request.form
    tipo = f.get("tipo")
    nome = f.get("nome", "").strip()
    email = f.get("email", "").strip()
    telefone = f.get("telefone", "").strip()
    endereco = f.get("endereco", "").strip()
    renda = float(f.get("renda", "0").replace(",", ".") or 0)
    deps = int(f.get("dependentes", "0") or 0)
    vuln = f.get("vulnerabilidade", "").strip()

    if tipo == "PF":
        prioridade = repo.criar_beneficiario_pf(
            nome, email, telefone, endereco, f.get("cpf", "").strip(),
            int(f.get("idade", "0") or 0), renda, deps, vuln)
    else:
        prioridade = repo.criar_beneficiario_pj(
            nome, email, telefone, endereco, f.get("cnpj", "").strip(),
            f.get("razao_social", "").strip(), renda, deps, vuln)

    flash(f"Beneficiario '{nome}' cadastrado! Prioridade: {prioridade} pts", "sucesso")
    return redirect(url_for("beneficiarios"))


# ════════════════════════════════
# Instituicoes  (cadastro restrito a ADMIN)
# ════════════════════════════════
@app.route("/instituicoes")
@auth.login_obrigatorio
def instituicoes():
    return render_template("instituicoes.html", instituicoes=repo.listar_instituicoes())


@app.route("/instituicoes/cadastrar", methods=["POST"])
@auth.admin_obrigatorio
def cadastrar_instituicao():
    f = request.form
    repo.criar_instituicao(
        f.get("nome", "").strip(), f.get("cnpj", "").strip(),
        f.get("endereco", "").strip(), f.get("telefone", "").strip(),
        f.get("email", "").strip(), f.get("tipo", "ONG"))
    flash(f"Instituicao '{f.get('nome', '').strip()}' cadastrada com sucesso!", "sucesso")
    return redirect(url_for("instituicoes"))


# ════════════════════════════════
# Doacoes
# ════════════════════════════════
@app.route("/doacoes")
@auth.login_obrigatorio
def doacoes():
    return render_template(
        "doacoes.html",
        doacoes=repo.listar_doacoes(),
        doadores=repo.listar_doadores(),
        instituicoes=repo.listar_instituicoes(),
        beneficiarios=repo.listar_beneficiarios(),
    )


@app.route("/doacoes/realizar", methods=["POST"])
@auth.login_obrigatorio
def realizar_doacao():
    f = request.form
    id_doador = f.get("doador", "")
    cnpj_inst = f.get("instituicao", "")
    id_benef = f.get("beneficiario", "")
    alimento = f.get("alimento", "").strip()
    quantidade = int(f.get("quantidade", "0") or 0)

    if not id_doador or not cnpj_inst:
        flash("Selecione doador e instituicao.", "erro")
        return redirect(url_for("doacoes"))

    id_benef = int(id_benef) if id_benef and id_benef != "-1" else None
    repo.realizar_doacao(int(id_doador), cnpj_inst, id_benef, alimento, quantidade)
    flash(f"Doacao de {quantidade} kg de '{alimento}' registrada com sucesso!", "sucesso")
    return redirect(url_for("doacoes"))


# ════════════════════════════════
# Estoque das Instituicoes
# ════════════════════════════════
@app.route("/estoque")
@auth.login_obrigatorio
def estoque():
    return render_template("estoque.html", instituicoes=repo.listar_instituicoes())


# ════════════════════════════════
# Area administrativa (somente ADMIN)
# ════════════════════════════════
@app.route("/admin")
@auth.admin_obrigatorio
def admin():
    import db
    usuarios = db.consultar(
        "SELECT id_usuario, nome, email, perfil, data_cadastro "
        "FROM usuarios ORDER BY id_usuario")
    return render_template("admin.html", usuarios=usuarios, **repo.totais())


# ════════════════════════════════
# Exclusoes (somente ADMIN)
# ════════════════════════════════
@app.route("/doacoes/excluir/<int:id_doacao>", methods=["POST"])
@auth.admin_obrigatorio
def excluir_doacao(id_doacao):
    import db
    doacao = db.consultar_um(
        "SELECT alimento, quantidade, cnpj_instituicao FROM doacoes WHERE id_doacao = %s",
        (id_doacao,))
    if not doacao:
        flash("Doação não encontrada.", "erro")
        return redirect(url_for("doacoes"))
    # Reverte o estoque da instituição
    db.executar(
        "UPDATE estoques_instituicao SET quantidade = quantidade - %s "
        "WHERE cnpj_instituicao = %s AND alimento = %s",
        (doacao["quantidade"], doacao["cnpj_instituicao"], doacao["alimento"]))
    db.executar("DELETE FROM estoques_instituicao WHERE quantidade <= 0")
    db.executar("DELETE FROM doacoes WHERE id_doacao = %s", (id_doacao,))
    flash(f"Doação #{id_doacao} excluída e estoque revertido.", "sucesso")
    return redirect(url_for("doacoes"))


@app.route("/doadores/excluir/<int:id_doador>", methods=["POST"])
@auth.admin_obrigatorio
def excluir_doador(id_doador):
    import db
    doador = db.consultar_um(
        "SELECT nome FROM doadores WHERE id_doador = %s", (id_doador,))
    if not doador:
        flash("Doador não encontrado.", "erro")
        return redirect(url_for("doadores"))
    tem_doacoes = db.consultar_um(
        "SELECT COUNT(*) AS n FROM doacoes WHERE id_doador = %s", (id_doador,))
    if tem_doacoes and tem_doacoes["n"] > 0:
        flash(f"Não é possível excluir '{doador['nome']}': possui doações vinculadas.", "erro")
        return redirect(url_for("doadores"))
    db.executar("DELETE FROM doadores WHERE id_doador = %s", (id_doador,))
    flash(f"Doador '{doador['nome']}' excluído com sucesso.", "sucesso")
    return redirect(url_for("doadores"))


@app.route("/beneficiarios/excluir/<int:id_beneficiario>", methods=["POST"])
@auth.admin_obrigatorio
def excluir_beneficiario(id_beneficiario):
    import db
    benef = db.consultar_um(
        "SELECT nome FROM beneficiarios WHERE id_beneficiario = %s", (id_beneficiario,))
    if not benef:
        flash("Beneficiário não encontrado.", "erro")
        return redirect(url_for("beneficiarios"))
    # Remove vínculo nas doações antes de excluir
    db.executar(
        "UPDATE doacoes SET id_beneficiario = NULL WHERE id_beneficiario = %s",
        (id_beneficiario,))
    db.executar("DELETE FROM beneficiarios WHERE id_beneficiario = %s", (id_beneficiario,))
    flash(f"Beneficiário '{benef['nome']}' excluído com sucesso.", "sucesso")
    return redirect(url_for("beneficiarios"))


@app.route("/instituicoes/excluir", methods=["POST"])
@auth.admin_obrigatorio
def excluir_instituicao():
    cnpj = request.form.get("cnpj", "")
    import db
    inst = db.consultar_um(
        "SELECT nome FROM instituicoes WHERE cnpj = %s", (cnpj,))
    if not inst:
        flash("Instituição não encontrada.", "erro")
        return redirect(url_for("instituicoes"))
    tem_doacoes = db.consultar_um(
        "SELECT COUNT(*) AS n FROM doacoes WHERE cnpj_instituicao = %s", (cnpj,))
    if tem_doacoes and tem_doacoes["n"] > 0:
        flash(f"Não é possível excluir '{inst['nome']}': possui doações vinculadas.", "erro")
        return redirect(url_for("instituicoes"))
    db.executar("DELETE FROM estoques_instituicao WHERE cnpj_instituicao = %s", (cnpj,))
    db.executar("DELETE FROM instituicoes WHERE cnpj = %s", (cnpj,))
    flash(f"Instituição '{inst['nome']}' excluída com sucesso.", "sucesso")
    return redirect(url_for("instituicoes"))


@app.route("/admin/excluir_usuario/<int:id_usuario>", methods=["POST"])
@auth.admin_obrigatorio
def excluir_usuario(id_usuario):
    import db
    # Impede excluir o proprio admin logado
    if id_usuario == session.get("usuario_id"):
        flash("Voce nao pode excluir sua propria conta.", "erro")
        return redirect(url_for("admin"))
    usuario = db.consultar_um(
        "SELECT nome, perfil FROM usuarios WHERE id_usuario = %s", (id_usuario,)
    )
    if not usuario:
        flash("Usuario nao encontrado.", "erro")
        return redirect(url_for("admin"))
    db.executar("DELETE FROM usuarios WHERE id_usuario = %s", (id_usuario,))
    flash(f"Usuario '{usuario['nome']}' excluido com sucesso.", "sucesso")
    return redirect(url_for("admin"))


@app.route("/admin/alterar_perfil/<int:id_usuario>", methods=["POST"])
@auth.admin_obrigatorio
def alterar_perfil(id_usuario):
    import db
    if id_usuario == session.get("usuario_id"):
        flash("Voce nao pode alterar o perfil da sua propria conta.", "erro")
        return redirect(url_for("admin"))
    novo_perfil = request.form.get("perfil")
    if novo_perfil not in ("admin", "comum"):
        flash("Perfil invalido.", "erro")
        return redirect(url_for("admin"))
    usuario = db.consultar_um(
        "SELECT nome FROM usuarios WHERE id_usuario = %s", (id_usuario,)
    )
    if not usuario:
        flash("Usuario nao encontrado.", "erro")
        return redirect(url_for("admin"))
    db.executar(
        "UPDATE usuarios SET perfil = %s WHERE id_usuario = %s",
        (novo_perfil, id_usuario),
    )
    flash(f"Perfil de '{usuario['nome']}' alterado para '{novo_perfil}'.", "sucesso")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)
