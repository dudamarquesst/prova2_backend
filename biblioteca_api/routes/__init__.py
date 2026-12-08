# Autor: Maria Eduarda Marques dos Santos
# routes/__init__.py - funções compartilhadas pelos Blueprints

from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def resposta(mensagem, status=200, dados=None):
    """Padroniza todas as respostas da API."""
    corpo = {
        "sucesso": status < 400,
        "mensagem": mensagem
    }
    if dados is not None:
        corpo["dados"] = dados
    return jsonify(corpo), status


def admin_obrigatorio(funcao):
    """Só deixa passar quem tem token válido E perfil administrador."""
    @wraps(funcao)
    def verificar(*args, **kwargs):
        verify_jwt_in_request()
        if get_jwt().get("perfil") != "administrador":
            return resposta("Acesso negado: apenas administradores", 403)
        return funcao(*args, **kwargs)
    return verificar