# Autor: Maria Eduarda Marques dos Santos
# app.py - ponto de entrada da API da Biblioteca

import os
from datetime import timedelta

from flask import Flask
from flask_jwt_extended import JWTManager

from database import criar_tabelas
from routes import resposta
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp

app = Flask(__name__)

# Configuração do JWT (a chave pode vir de uma variável de ambiente)
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "chave-secreta-da-biblioteca-maria-eduarda-2026"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
app.json.ensure_ascii = False  # mostra acentos corretamente no JSON

jwt = JWTManager(app)

# Registro dos Blueprints
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


# ---------------- Erros do JWT ----------------

@jwt.unauthorized_loader
def token_ausente(motivo):
    return resposta("Token de acesso não informado", 401)


@jwt.invalid_token_loader
def token_invalido(motivo):
    return resposta("Token de acesso inválido", 401)


@jwt.expired_token_loader
def token_expirado(cabecalho, conteudo):
    return resposta("Token de acesso expirado", 401)


# ---------------- Erros gerais ----------------

@app.errorhandler(400)
def requisicao_invalida(erro):
    return resposta("Requisição inválida", 400)


@app.errorhandler(404)
def rota_nao_encontrada(erro):
    return resposta("Rota não encontrada", 404)


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return resposta("Método não permitido para esta rota", 405)


@app.errorhandler(500)
def erro_interno(erro):
    return resposta("Erro interno no servidor", 500)


# ---------------- Rota inicial ----------------

@app.route("/", methods=["GET"])
def inicio():
    return resposta("API da Biblioteca", 200, {
        "versao": "1.0",
        "modulos": ["autores", "livros", "autenticacao"]
    })


criar_tabelas()

if __name__ == "__main__":
    app.run(debug=True)