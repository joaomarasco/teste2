"""
Repositorio: le e grava dados no MySQL e reconstroi os objetos das classes
existentes em models.py, para que os templates continuem funcionando sem
nenhuma alteracao de estilo ou estrutura.
"""

from datetime import datetime

import db
from models import (
    DoadorPF, DoadorPJ,
    BeneficiarioPF, BeneficiarioPJ,
    Instituicao,
)


def _agora():
    return datetime.now().strftime("%d/%m/%Y %H:%M")


# ════════════════════════════════
# Objeto leve para exibir doacoes
# ════════════════════════════════
class _DoacaoView:
    """Representa uma doacao apenas para exibicao nos templates."""
    class _Inst:
        def __init__(self, nome):
            self.nome = nome

    def __init__(self, id, alimento, quantidade, doador, instituicao_nome,
                 beneficiario, data, status):
        self.id = id
        self.alimento = alimento
        self.quantidade = quantidade
        self.doador = doador
        self.instituicao = self._Inst(instituicao_nome)
        self.beneficiario = beneficiario
        self.data = data
        self.status = status


# ════════════════════════════════
# DOADORES
# ════════════════════════════════
def listar_doadores():
    linhas = db.consultar("SELECT * FROM doadores ORDER BY id_doador")
    doadores = []
    for r in linhas:
        if r["tipo_pessoa"] == "PF":
            d = DoadorPF(r["nome"], r["email"], r["telefone"],
                         r["endereco"], r["cpf"] or "")
        else:
            d = DoadorPJ(r["nome"], r["email"], r["telefone"], r["endereco"],
                         r["cnpj"] or "", r["razao_social"] or r["nome"])
        d.id_doador = r["id_doador"]
        # historico = numero de doacoes desse doador (para o contador no template)
        cont = db.consultar_um(
            "SELECT COUNT(*) AS n FROM doacoes WHERE id_doador = %s",
            (r["id_doador"],))
        d.historico_doacoes = [None] * (cont["n"] if cont else 0)
        doadores.append(d)
    return doadores


def criar_doador_pf(nome, email, telefone, endereco, cpf):
    db.executar(
        "INSERT INTO doadores (nome, email, telefone, endereco, tipo_pessoa, "
        "cpf, data_cadastro) VALUES (%s,%s,%s,%s,'PF',%s,%s)",
        (nome, email, telefone, endereco, cpf or None, _agora()))


def criar_doador_pj(nome, email, telefone, endereco, cnpj, razao_social):
    db.executar(
        "INSERT INTO doadores (nome, email, telefone, endereco, tipo_pessoa, "
        "cnpj, razao_social, data_cadastro) VALUES (%s,%s,%s,%s,'PJ',%s,%s,%s)",
        (nome, email, telefone, endereco, cnpj or None, razao_social, _agora()))


# ════════════════════════════════
# BENEFICIARIOS
# ════════════════════════════════
def listar_beneficiarios():
    linhas = db.consultar("SELECT * FROM beneficiarios ORDER BY prioridade DESC")
    beneficiarios = []
    for r in linhas:
        renda = float(r["renda_familiar"])
        deps = int(r["num_dependentes"])
        vuln = r["vulnerabilidade"] or ""
        if r["tipo_pessoa"] == "PF":
            b = BeneficiarioPF(r["nome"], r["email"], r["telefone"],
                               r["endereco"], r["cpf"] or "",
                               int(r["idade"] or 0), renda, deps, vuln)
        else:
            b = BeneficiarioPJ(r["nome"], r["email"], r["telefone"],
                               r["endereco"], r["cnpj"] or "",
                               r["razao_social"] or r["nome"], renda, deps, vuln)
        b.id_beneficiario = r["id_beneficiario"]
        beneficiarios.append(b)
    return beneficiarios


def criar_beneficiario_pf(nome, email, telefone, endereco, cpf, idade,
                          renda, dependentes, vulnerabilidade):
    b = BeneficiarioPF(nome, email, telefone, endereco, cpf or "",
                       idade, renda, dependentes, vulnerabilidade)
    db.executar(
        "INSERT INTO beneficiarios (nome, email, telefone, endereco, tipo_pessoa, "
        "renda_familiar, num_dependentes, vulnerabilidade, cpf, idade, "
        "prioridade, data_cadastro) VALUES (%s,%s,%s,%s,'PF',%s,%s,%s,%s,%s,%s,%s)",
        (nome, email, telefone, endereco, renda, dependentes,
         vulnerabilidade or None, cpf or None, idade, b.prioridade, _agora()))
    return b.prioridade


def criar_beneficiario_pj(nome, email, telefone, endereco, cnpj, razao_social,
                          renda, dependentes, vulnerabilidade):
    b = BeneficiarioPJ(nome, email, telefone, endereco, cnpj or "",
                       razao_social, renda, dependentes, vulnerabilidade)
    db.executar(
        "INSERT INTO beneficiarios (nome, email, telefone, endereco, tipo_pessoa, "
        "renda_familiar, num_dependentes, vulnerabilidade, cnpj, razao_social, "
        "prioridade, data_cadastro) VALUES (%s,%s,%s,%s,'PJ',%s,%s,%s,%s,%s,%s,%s)",
        (nome, email, telefone, endereco, renda, dependentes,
         vulnerabilidade or None, cnpj or None, razao_social, b.prioridade, _agora()))
    return b.prioridade


# ════════════════════════════════
# INSTITUICOES (com estoque)
# ════════════════════════════════
def listar_instituicoes():
    linhas = db.consultar("SELECT * FROM instituicoes ORDER BY nome")
    instituicoes = []
    for r in linhas:
        inst = Instituicao(r["nome"], r["cnpj"], r["endereco"],
                           r["telefone"], r["email"], r["tipo"] or "ONG")
        estoque = db.consultar(
            "SELECT alimento, quantidade FROM estoques_instituicao "
            "WHERE cnpj_instituicao = %s", (r["cnpj"],))
        for e in estoque:
            inst.adicionar_estoque(e["alimento"], int(e["quantidade"]))
        instituicoes.append(inst)
    return instituicoes


def criar_instituicao(nome, cnpj, endereco, telefone, email, tipo):
    db.executar(
        "INSERT INTO instituicoes (cnpj, nome, email, telefone, endereco, tipo, "
        "data_cadastro) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (cnpj, nome, email, telefone, endereco, tipo, _agora()))


# ════════════════════════════════
# DOACOES
# ════════════════════════════════
def listar_doacoes():
    sql = (
        "SELECT dc.id_doacao, dc.alimento, dc.quantidade, dc.data_doacao, dc.status, "
        "       d.nome AS doador_nome, i.nome AS inst_nome, b.nome AS benef_nome "
        "FROM doacoes dc "
        "JOIN doadores d ON d.id_doador = dc.id_doador "
        "JOIN instituicoes i ON i.cnpj = dc.cnpj_instituicao "
        "LEFT JOIN beneficiarios b ON b.id_beneficiario = dc.id_beneficiario "
        "ORDER BY dc.id_doacao DESC"
    )
    doacoes = []
    for r in db.consultar(sql):
        doacoes.append(_DoacaoView(
            id=r["id_doacao"], alimento=r["alimento"], quantidade=r["quantidade"],
            doador=r["doador_nome"], instituicao_nome=r["inst_nome"],
            beneficiario=r["benef_nome"], data=r["data_doacao"], status=r["status"]))
    return doacoes


def realizar_doacao(id_doador, cnpj_instituicao, id_beneficiario,
                    alimento, quantidade):
    """Registra a doacao e soma a quantidade ao estoque da instituicao."""
    alimento = alimento.strip().lower()
    db.executar(
        "INSERT INTO doacoes (id_doador, cnpj_instituicao, id_beneficiario, "
        "alimento, quantidade, data_doacao, status) "
        "VALUES (%s,%s,%s,%s,%s,%s,'concluida')",
        (id_doador, cnpj_instituicao, id_beneficiario or None,
         alimento, quantidade, _agora()))

    # Atualiza estoque (insere ou soma).
    existente = db.consultar_um(
        "SELECT quantidade FROM estoques_instituicao "
        "WHERE cnpj_instituicao = %s AND alimento = %s",
        (cnpj_instituicao, alimento))
    if existente:
        db.executar(
            "UPDATE estoques_instituicao SET quantidade = quantidade + %s "
            "WHERE cnpj_instituicao = %s AND alimento = %s",
            (quantidade, cnpj_instituicao, alimento))
    else:
        db.executar(
            "INSERT INTO estoques_instituicao (cnpj_instituicao, alimento, quantidade) "
            "VALUES (%s,%s,%s)", (cnpj_instituicao, alimento, quantidade))


# ════════════════════════════════
# RELATORIO (pagina inicial)
# ════════════════════════════════
def totais():
    def _cont(sql):
        r = db.consultar_um(sql)
        return r["n"] if r else 0
    total_kg = db.consultar_um("SELECT COALESCE(SUM(quantidade),0) AS n FROM doacoes")
    return {
        "total_doadores": _cont("SELECT COUNT(*) AS n FROM doadores"),
        "total_beneficiarios": _cont("SELECT COUNT(*) AS n FROM beneficiarios"),
        "total_instituicoes": _cont("SELECT COUNT(*) AS n FROM instituicoes"),
        "total_doacoes": _cont("SELECT COUNT(*) AS n FROM doacoes"),
        "total_kg": total_kg["n"] if total_kg else 0,
    }
