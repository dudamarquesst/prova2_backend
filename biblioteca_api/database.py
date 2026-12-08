# Autor: Maria Eduarda Marques dos Santos
# database.py - conexão com o SQLite e criação das tabelas

import os
import sqlite3

from werkzeug.security import generate_password_hash

# Caminho do banco ao lado deste arquivo (funciona de qualquer pasta)
CAMINHO_BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biblioteca.db")


def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabelas():
    conexao = conectar_banco()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS autores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            nacionalidade TEXT
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            ano INTEGER,
            autor_id INTEGER NOT NULL,
            FOREIGN KEY (autor_id) REFERENCES autores(id)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            perfil TEXT NOT NULL DEFAULT 'usuario'
                CHECK (perfil IN ('usuario', 'administrador'))
        )
    """)

    # Cria um administrador padrão (se ainda não existir) para os testes
    conexao.execute("""
        INSERT INTO usuarios (nome, email, senha, perfil)
        SELECT ?, ?, ?, 'administrador'
        WHERE NOT EXISTS (SELECT 1 FROM usuarios WHERE email = ?)
    """, (
        "Administrador",
        "admin@biblioteca.com",
        generate_password_hash("admin123"),
        "admin@biblioteca.com"
    ))

    conexao.commit()
    conexao.close()


if __name__ == "__main__":
    criar_tabelas()
    print("Banco de dados criado com sucesso!")