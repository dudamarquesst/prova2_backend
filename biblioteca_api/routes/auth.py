# Autor: Maria Eduarda Marques dos Santos
# routes/auth.py - cadastro, login e perfil com JWT

import sqlite3

from flask import Blueprint, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from database import conectar_banco
from routes import resposta

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)
    if not dados:
        return resposta("Envie os dados em formato JSON", 400)

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")

    if not nome or not email or not senha:
        return resposta("Os campos 'nome', 'email' e 'senha' são obrigatórios", 400)

    if not isinstance(nome, str) or not isinstance(email, str) or not isinstance(senha, str):
        return resposta("Os campos 'nome', 'email' e 'senha' devem ser texto", 400)

    if "@" not in email:
        return resposta("E-mail inválido", 400)

    # Todo cadastro público entra como usuário comum
    senha_hash = generate_password_hash(senha)

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'usuario')",
            (nome.strip(), email.strip().lower(), senha_hash)
        )
        conexao.commit()
    except sqlite3.IntegrityError:
        conexao.close()
        return resposta("E-mail já cadastrado", 409)

    id_usuario = cursor.lastrowid
    conexao.close()

    return resposta("Usuário cadastrado com sucesso", 201, {
        "id": id_usuario,
        "nome": nome.strip(),
        "email": email.strip().lower(),
        "perfil": "usuario"
    })


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)
    if not dados or not dados.get("email") or not dados.get("senha"):
        return resposta("Os campos 'email' e 'senha' são obrigatórios", 400)

    conexao = conectar_banco()
    usuario = conexao.execute(
        "SELECT * FROM usuarios WHERE email = ?",
        (str(dados["email"]).strip().lower(),)
    ).fetchone()
    conexao.close()

    if usuario is None or not check_password_hash(usuario["senha"], str(dados["senha"])):
        return resposta("E-mail ou senha inválidos", 401)

    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"]}
    )

    return resposta("Login realizado com sucesso", 200, {
        "token": token,
        "perfil": usuario["perfil"]
    })


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    id_usuario = get_jwt_identity()

    conexao = conectar_banco()
    usuario = conexao.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (id_usuario,)
    ).fetchone()
    conexao.close()

    if usuario is None:
        return resposta("Usuário não encontrado", 404)

    return resposta("Perfil do usuário autenticado", 200, dict(usuario))