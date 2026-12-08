# API REST - Biblioteca

<!-- Autor: Maria Eduarda Marques dos Santos -->

**Autora:** Maria Eduarda Marques dos Santos

API REST para gerenciar uma biblioteca (autores, livros e usuários), feita com **Python**, **Flask**, **SQLite** e autenticação **JWT** (Flask-JWT-Extended).

## Estrutura do projeto

```
biblioteca_api/
├── app.py              # cria a aplicação, registra Blueprints, JWT e tratamento de erros
├── database.py         # conexão com o SQLite e criação das tabelas
├── biblioteca.db       # banco SQLite (criado automaticamente)
├── requirements.txt
├── README.md
└── routes/
    ├── __init__.py     # resposta padronizada e verificação de administrador
    ├── autores.py      # CRUD de autores
    ├── livros.py       # CRUD de livros (com JOIN em autores)
    └── auth.py         # cadastro, login e perfil (JWT)
```

## Instalação e execução

```bash
# 1. Clonar o repositório
git clone <link-do-repositorio>
cd biblioteca_api

# 2. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Executar a API
python app.py
```

A API sobe em `http://127.0.0.1:5000`. As tabelas são criadas automaticamente ao iniciar.

### Administrador padrão

Ao criar o banco, é cadastrado um administrador para testes:

| E-mail | Senha |
|---|---|
| admin@biblioteca.com | admin123 |

Usuários cadastrados pela rota `/cadastro` recebem sempre o perfil `usuario`.

## Banco de dados

| Tabela | Campos |
|---|---|
| autores | id (PK), nome (NOT NULL), nacionalidade (opcional) |
| livros | id (PK), titulo (NOT NULL), ano (opcional), autor_id (FK → autores.id) |
| usuarios | id (PK), nome (NOT NULL), email (UNIQUE), senha (hash, NOT NULL), perfil (`usuario` ou `administrador`) |

## Rotas

| Método | Endpoint | Descrição | Acesso |
|---|---|---|---|
| GET | `/autores` | Listar autores | Público |
| GET | `/autores/<id>` | Consultar autor | Público |
| POST | `/autores` | Cadastrar autor | Administrador |
| PUT | `/autores/<id>` | Atualizar autor | Administrador |
| DELETE | `/autores/<id>` | Excluir autor | Administrador |
| GET | `/livros` | Listar livros com dados do autor (JOIN) | Público |
| GET | `/livros/<id>` | Consultar livro com dados do autor (JOIN) | Público |
| POST | `/livros` | Cadastrar livro | Administrador |
| PUT | `/livros/<id>` | Atualizar livro | Administrador |
| DELETE | `/livros/<id>` | Excluir livro | Administrador |
| POST | `/cadastro` | Cadastrar usuário | Público |
| POST | `/login` | Login, retorna o JWT | Público |
| GET | `/perfil` | Dados do usuário autenticado | Token JWT |

Nas rotas protegidas, envie o cabeçalho:

```
Authorization: Bearer <token>
```

## Padrão das respostas

Todas as respostas seguem o mesmo formato:

```json
{
  "sucesso": true,
  "mensagem": "Livro encontrado",
  "dados": { }
}
```

| Código | Quando ocorre |
|---|---|
| 200 | Consulta, atualização ou exclusão com sucesso |
| 201 | Registro criado |
| 400 | Campos obrigatórios ausentes ou inválidos |
| 401 | Token ausente, inválido ou expirado / login incorreto |
| 403 | Usuário sem perfil de administrador |
| 404 | Registro ou rota inexistente |
| 405 | Método não permitido |
| 409 | E-mail já cadastrado / autor com livros vinculados |
| 500 | Erro interno |

## Testes (Postman / Thunder Client)

| # | Cenário | Requisição | Status esperado |
|---|---|---|---|
| 1 | Cadastrar um autor | `POST /autores` (token admin) `{"nome": "Machado de Assis", "nacionalidade": "Brasileira"}` | 201 |
| 2 | Consultar todos os autores | `GET /autores` | 200 |
| 3 | Consultar autor pelo id | `GET /autores/1` | 200 |
| 4 | Atualizar um autor | `PUT /autores/1` (token admin) `{"nome": "Machado de Assis", "nacionalidade": "Brasil"}` | 200 |
| 5 | Excluir um autor | `DELETE /autores/2` (token admin) | 200 |
| 6 | Cadastrar livro relacionado a autor | `POST /livros` (token admin) `{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}` | 201 |
| 7 | Consultar livros com autores | `GET /livros` | 200 |
| 8 | Atualizar um livro | `PUT /livros/1` (token admin) `{"titulo": "Dom Casmurro", "ano": 1900, "autor_id": 1}` | 200 |
| 9 | Excluir um livro | `DELETE /livros/1` (token admin) | 200 |
| 10 | Cadastrar um usuário | `POST /cadastro` `{"nome": "Maria Eduarda", "email": "maria@email.com", "senha": "123456"}` | 201 |
| 11 | Login e obter o JWT | `POST /login` `{"email": "maria@email.com", "senha": "123456"}` | 200 |
| 12 | `/perfil` com token válido | `GET /perfil` (token do usuário) | 200 |
| 13 | `/perfil` sem token | `GET /perfil` sem cabeçalho | 401 |
| 14 | Cadastrar livro como usuário comum | `POST /livros` (token do usuário) | 403 |
| 15 | Cadastrar livro como administrador | `POST /livros` (token admin) | 201 |
| 16 | Consultar registro inexistente | `GET /livros/999` | 404 |

Para obter o token do administrador: `POST /login` com `{"email": "admin@biblioteca.com", "senha": "admin123"}`.

### Evidências

#### 1. Cadastrar um autor (201)
![Cadastrar autor](evidencias/cadastrar_autor.png)

#### 2. Consultar todos os autores (200)
![Listar autores](evidencias/listar_autores.png)

#### 3. Consultar autor pelo identificador (200)
![Autor pelo ID](evidencias/autor_pelo_ID.png)

#### 4. Atualizar um autor (200)
![Atualizar autor](evidencias/atualizar_autor.png)

#### 5. Excluir um autor (200)
![Deletar autor](evidencias/deletar_autor.png)

#### 6. Cadastrar um livro relacionado a um autor (201)
![Cadastrar livro](evidencias/cadastrar_livro.png)

#### 7. Consultar livros com informações dos autores (200)
![Listar livros com autores](evidencias/listar_livros_com_autores.png)

#### 8. Atualizar um livro (200)
![Atualizar livro](evidencias/atualizar_livro.png)

#### 9. Excluir um livro (200)
![Excluir livro](evidencias/excluir_livro.png)

#### 10. Cadastrar um usuário (201)
![Cadastrar usuário](evidencias/cadastrar_usuario.png)

#### 11. Realizar login e obter o JWT (200)
![Login JWT](evidencias/login_JWT.png)

#### 12. Acessar /perfil com token válido (200)
![Perfil com token](evidencias/perfil_com_token.png)

#### 13. Tentar acessar /perfil sem token (401)
![Perfil sem token](evidencias/perfil_sem_token.png)

#### 14. Tentar cadastrar um livro como usuário comum (403)
![Livro como usuário comum](evidencias/livro_como_usuario_comum.png)

#### 15. Cadastrar um livro como administrador (201)
![Livro como admin](evidencias/livro_como_admin.png)

#### 16. Tentar consultar um registro inexistente (404)
![Registro inexistente](evidencias/registro_inexistente.png)

