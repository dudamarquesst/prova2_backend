# Autor: Maria Eduarda Marques dos Santos
# routes/livros.py - CRUD de livros (relacionados a autores)

from flask import Blueprint, request

from database import conectar_banco
from routes import admin_obrigatorio, resposta

livros_bp = Blueprint("livros", __name__)

# Consulta com JOIN para trazer os dados do autor junto com o livro
SELECT_LIVROS = """
    SELECT
        livros.id,
        livros.titulo,
        livros.ano,
        autores.id AS autor_id,
        autores.nome AS autor_nome,
        autores.nacionalidade AS autor_nacionalidade
    FROM livros
    JOIN autores ON livros.autor_id = autores.id
"""


def montar_livro(linha):
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor_nome"],
            "nacionalidade": linha["autor_nacionalidade"]
        }
    }


def validar_livro(dados):
    """Retorna uma mensagem de erro, ou None se estiver tudo certo."""
    if not dados:
        return "Envie os dados em formato JSON"
    titulo = dados.get("titulo")
    if not isinstance(titulo, str) or titulo.strip() == "":
        return "O campo 'titulo' é obrigatório"
    autor_id = dados.get("autor_id")
    if not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return "O campo 'autor_id' é obrigatório e deve ser um número inteiro"
    ano = dados.get("ano")
    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return "O campo 'ano' deve ser um número inteiro"
    return None


def autor_existe(conexao, autor_id):
    return conexao.execute(
        "SELECT id FROM autores WHERE id = ?", (autor_id,)
    ).fetchone() is not None


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conexao = conectar_banco()
    livros = conexao.execute(SELECT_LIVROS + " ORDER BY livros.id").fetchall()
    conexao.close()

    return resposta("Livros listados com sucesso", 200, [montar_livro(l) for l in livros])


@livros_bp.route("/livros/<int:id>", methods=["GET"])
def buscar_livro(id):
    conexao = conectar_banco()
    livro = conexao.execute(SELECT_LIVROS + " WHERE livros.id = ?", (id,)).fetchone()
    conexao.close()

    if livro is None:
        return resposta("Livro não encontrado", 404)

    return resposta("Livro encontrado", 200, montar_livro(livro))


@livros_bp.route("/livros", methods=["POST"])
@admin_obrigatorio
def cadastrar_livro():
    dados = request.get_json(silent=True)
    erro = validar_livro(dados)
    if erro:
        return resposta(erro, 400)

    conexao = conectar_banco()

    # Todo livro precisa estar ligado a um autor existente
    if not autor_existe(conexao, dados["autor_id"]):
        conexao.close()
        return resposta("Autor não encontrado", 404)

    cursor = conexao.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (dados["titulo"].strip(), dados.get("ano"), dados["autor_id"])
    )
    conexao.commit()

    livro = conexao.execute(
        SELECT_LIVROS + " WHERE livros.id = ?", (cursor.lastrowid,)
    ).fetchone()
    conexao.close()

    return resposta("Livro cadastrado com sucesso", 201, montar_livro(livro))


@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@admin_obrigatorio
def atualizar_livro(id):
    dados = request.get_json(silent=True)
    erro = validar_livro(dados)
    if erro:
        return resposta(erro, 400)

    conexao = conectar_banco()

    # Verifica se o livro existe antes de atualizar
    if conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone() is None:
        conexao.close()
        return resposta("Livro não encontrado", 404)

    if not autor_existe(conexao, dados["autor_id"]):
        conexao.close()
        return resposta("Autor não encontrado", 404)

    conexao.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (dados["titulo"].strip(), dados.get("ano"), dados["autor_id"], id)
    )
    conexao.commit()

    livro = conexao.execute(SELECT_LIVROS + " WHERE livros.id = ?", (id,)).fetchone()
    conexao.close()

    return resposta("Livro atualizado com sucesso", 200, montar_livro(livro))


@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@admin_obrigatorio
def excluir_livro(id):
    conexao = conectar_banco()

    # Verifica se o livro existe antes de excluir
    if conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone() is None:
        conexao.close()
        return resposta("Livro não encontrado", 404)

    conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()

    return resposta("Livro excluído com sucesso", 200)