# Autor: Maria Eduarda Marques dos Santos
# routes/autores.py - CRUD de autores

import sqlite3

from flask import Blueprint, request

from database import conectar_banco
from routes import admin_obrigatorio, resposta

autores_bp = Blueprint("autores", __name__)


def validar_autor(dados):
    """Retorna uma mensagem de erro, ou None se estiver tudo certo."""
    if not dados:
        return "Envie os dados em formato JSON"
    nome = dados.get("nome")
    if not isinstance(nome, str) or nome.strip() == "":
        return "O campo 'nome' é obrigatório"
    nacionalidade = dados.get("nacionalidade")
    if nacionalidade is not None and not isinstance(nacionalidade, str):
        return "O campo 'nacionalidade' deve ser um texto"
    return None


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar_banco()
    autores = conexao.execute("SELECT * FROM autores ORDER BY id").fetchall()
    conexao.close()

    return resposta("Autores listados com sucesso", 200, [dict(a) for a in autores])


@autores_bp.route("/autores/<int:id>", methods=["GET"])
def buscar_autor(id):
    conexao = conectar_banco()
    autor = conexao.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    conexao.close()

    if autor is None:
        return resposta("Autor não encontrado", 404)

    return resposta("Autor encontrado", 200, dict(autor))


@autores_bp.route("/autores", methods=["POST"])
@admin_obrigatorio
def cadastrar_autor():
    dados = request.get_json(silent=True)
    erro = validar_autor(dados)
    if erro:
        return resposta(erro, 400)

    nome = dados["nome"].strip()
    nacionalidade = dados.get("nacionalidade")

    conexao = conectar_banco()
    cursor = conexao.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, nacionalidade)
    )
    conexao.commit()
    id_autor = cursor.lastrowid
    conexao.close()

    return resposta("Autor cadastrado com sucesso", 201, {
        "id": id_autor,
        "nome": nome,
        "nacionalidade": nacionalidade
    })


@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@admin_obrigatorio
def atualizar_autor(id):
    dados = request.get_json(silent=True)
    erro = validar_autor(dados)
    if erro:
        return resposta(erro, 400)

    conexao = conectar_banco()

    # Verifica se o autor existe antes de atualizar
    autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (id,)).fetchone()
    if autor is None:
        conexao.close()
        return resposta("Autor não encontrado", 404)

    nome = dados["nome"].strip()
    nacionalidade = dados.get("nacionalidade")

    conexao.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, id)
    )
    conexao.commit()
    conexao.close()

    return resposta("Autor atualizado com sucesso", 200, {
        "id": id,
        "nome": nome,
        "nacionalidade": nacionalidade
    })


@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@admin_obrigatorio
def excluir_autor(id):
    conexao = conectar_banco()

    # Verifica se o autor existe antes de excluir
    autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (id,)).fetchone()
    if autor is None:
        conexao.close()
        return resposta("Autor não encontrado", 404)

    try:
        conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()
    except sqlite3.IntegrityError:
        conexao.close()
        return resposta("Não é possível excluir: o autor possui livros cadastrados", 409)

    conexao.close()
    return resposta("Autor excluído com sucesso", 200)