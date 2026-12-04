# BJJEventOS - API REST para Gerenciamento de Campeonatos de Jiu-Jitsu

Plataforma RESTful para gestão de torneios de Jiu-Jitsu (padrão IBJJF/CBJJ), desenvolvida por **Maria Luiza** em **Python 3.12**, **FastAPI**, **SQLAlchemy** e **PostgreSQL / SQLite**.

> **Live no render:** [https://bjjeventos-api.onrender.com/docs](https://bjjeventos.onrender.com)
> **Status:** 18/18 testes passando ✅

---

## 🎯 O que o sistema faz

Centraliza o ciclo do campeonato: cria evento, cadastra categorias, ficha do atleta, checagem geral, valida peso limite, gera chave com isolamento de equipe e lança placar.

**Regras de negócio:**
- **RN01** - E-mail único no cadastro
- **RN04** - Bloqueia inscrição se o atleta estiver acima do peso limite. Ex: 95kg não entra em Leve (76kg)
- **RN07** - Veto a inscrição duplicada na mesma categoria
- **RN10** - Mesma equipe em lados opostos da chave, só se enfrentam na final

**Categorias IBJJF:**
- **Peso:** Galo, Pluma, Pena, Leve, Médio, Meio-Pesado, Pesado, Super-Pesado, Pesadíssimo, Absoluto
- **Idade:** Adulto (18-29), Master 1 (30-35), Master 2 (36-40), Master 3 (41-45), Master 4 (46-50), Master 5 (51-55), Master 6+ (56+)
- **Modalidade:** Gi / No-Gi
- **Faixa:** Branca, Cinza, Amarela, Laranja, Verde, Azul, Roxa, Marrom, Preta

---

## 👥 Perfis de Acesso e Matriz RBAC

- **Admin (admin):** Controle global, lista todos os usuários.
- **Organizador (organizador):** Cria evento/categoria, gera chaves, lança placar.
- **Atleta (atleta):** Preenche a própria ficha, se inscreve, consulta eventos/chaves.

| Verbo | Endpoint | Descrição | Perfis Permitidos | Sem Token | Perfil Errado |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `POST` | `/api/v1/usuarios` | Cadastro de usuário | **Público** | N/A | N/A |
| `POST` | `/api/v1/auth/login` | Login e JWT | **Público** | N/A | N/A |
| `GET` | `/api/v1/usuarios/me` | Dados da própria conta | `admin`, `organizador`, `atleta` | **`401`** | N/A |
| `GET` | `/api/v1/usuarios` | Listar usuários | Exclusivo **`admin`** | **`401`** | **`403`** |
| `POST` | `/api/v1/atleta/perfil` | Ficha biométrica | Exclusivo **`atleta`** | **`401`** | **`403`** |
| `PUT` | `/api/v1/atleta/perfil` | Atualizar ficha | Exclusivo **`atleta`** | **`401`** | **`403`** |
| `POST` | `/api/v1/eventos` | Cadastrar campeonato | **`organizador`**, **`admin`** | **`401`** | **`403`** |
| `POST` | `/api/v1/eventos/{id}/categorias` | Cadastrar categoria | **`organizador`**, **`admin`** | **`401`** | **`403`** |
| `POST` | `/api/v1/inscricoes` | Inscrição | Exclusivo **`atleta`** | **`401`** | **`403`** |
| `PUT` | `/api/v1/lutas/{id}/resultado` | Lançar placar | **`organizador`**, **`admin`** | **`401`** | **`403`** |

**401** = sem token ou token inválido. **403** = token válido, mas perfil sem permissão.

---

## 🔑 Credenciais de Teste no Swagger UI (`/docs`)

- **Administrador:** `admin@bjj.com` / `adminPassword123`
- **Organizador:** `org@bjj.com` / `orgPassword123`
- **Atleta:** `buchecha@bjj.com` / `atletaPassword123`

---

## ✨ Funcionalidades

- Cadastro e login com JWT
- RBAC por perfil (Admin, Organizador, Atleta)
- Ficha biométrica: faixa, peso, idade, academia/equipe
- Eventos e categorias (Peso e Absoluto)
- Inscrição com validação de peso (RN04) e duplicidade (RN07)
- Geração de chaves com separação de equipe (RN10)
- Lançamento de placar e vencedor
- Erros padronizados em JSON: `{ status_code, erro, mensagem, timestamp }`

---

## 🛠️ Tecnologias

- Python 3.12, FastAPI, Uvicorn
- SQLAlchemy 2.0, Alembic, Pydantic v2 / pydantic-settings
- PyJWT (HS256), Passlib + PBKDF2-HMAC-SHA256
- Python-Multipart, Pytest + HTTPX
- PostgreSQL (prod) / SQLite (dev e testes)
- Docker, Render.com

---


## ⚙️ Como Executar no seu PC (Windows)

### 1. Criar e ativar o ambiente virtual

```bash
py -m venv venv
.\venv\Scripts\Activate.ps1
### 2. Instalar dependências
py -m pip install -r requirements.txt
### 3. Configurar variáveis de ambiente
copy .env.example .env
Exemplo do arquivo `.env`:
DATABASE_URL=sqlite:///./bjjeventos.db
SECRET_KEY=sua-chave-secreta-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
Para usar PostgreSQL, troque o `DATABASE_URL` para:
DATABASE_URL=postgresql://usuario:senha@localhost:5432/bjjeventos
### 4. Executar o servidor
py -m uvicorn app.main:app --reload
Acesse:
- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### No Linux / Mac, os comandos mudam só aqui:
python3 -m venv venv
source venv/bin/activate
cp .env.example .env
uvicorn app.main:app --reload
---

## ☁️ Como Executar no GitHub (Codespaces)

O GitHub sozinho não roda a API, quem roda é o *GitHub Codespaces*.

### 1. Abrir o Codespaces

Vá em `github.com/codespaces` e clique em *Open in browser* no seu codespace.
Ou no repositório, clique em *Code > Codespaces > Create codespace on main*.

### 2. Entrar na pasta da API
cd bjjeventos-api
### 3. Instalar as dependências
pip install -r requirements.txt
pip install python-multipart
### 4. Rodar a API no Codespaces

No Codespaces precisa do `--host 0.0.0.0`:
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
### 5. Abrir no navegador

Na aba *PORTAS / PORTS* embaixo, clique na porta `8000` > *Open in Browser*.

Vai abrir um link tipo:
https://humble-sniffle-4qr544vp669g3j4v9-8000.app.github.dev/
Para a documentação, coloque `/docs` no final:
https://humble-sniffle-4qr544vp669g3j4v9-8000.app.github.dev/docs
---

## 💾 Como Salvar e Fechar o Git Corretamente

Não feche a aba sem salvar. Faça nessa ordem:

### 1. Parar a API

Clique no terminal onde o `uvicorn` está rodando e aperte:
Ctrl + C
### 2. Voltar para a pasta principal
cd /workspaces/BJJEventOS
### 3. Ver o que mudou
git status
### 4. Adicionar tudo
git add .
### 5. Salvar com mensagem
git commit -m "Atualiza README e corrige API"
### 6. Enviar para o GitHub
git push origin main
Se aparecer `main -> main`, já subiu com sucesso.

### 7. Desligar o Codespace

Clique embaixo à esquerda em `Codespaces: humble sniffle` > *Stop Current Codespace*.

Ou vá em `github.com/codespaces` > 3 pontinhos > *Stop codespace*.

### Para baixar o projeto em outro PC
git clone https://github.com/MariaLu1725/BJJEventOS.git
cd BJJEventOS/bjjeventos-api
---


---

## 📁 Estrutura do Projeto
bjjeventos-api/
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── deps.py
│   │   ├── exceptions.py
│   │   └── security.py
│   ├── models/
│   │   ├── usuario.py
│   │   ├── perfil_atleta.py
│   │   ├── evento.py
│   │   ├── categoria.py
│   │   ├── inscricao.py
│   │   └── luta.py
│   ├── schemas/
│   │   ├── usuario.py
│   │   ├── atleta.py
│   │   ├── evento.py
│   │   ├── categoria.py
│   │   ├── inscricao.py
│   │   └── luta.py
│   ├── services/
│   │   ├── usuario_service.py
│   │   ├── atleta_service.py
│   │   ├── evento_service.py
│   │   ├── inscricao_service.py
│   │   └── luta_service.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── usuarios.py
│   │   ├── atleta.py
│   │   ├── eventos.py
│   │   ├── inscricoes.py
│   │   └── lutas.py
│   ├── database.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
├── run_tests.py
└── README.md
---

## ✅ Como Executar os Testes Automatizados
python run_tests.py
Ou:
py -m pytest -v
---

*Maria Luiza* - BJJEventOS

Esse agora tá 100% unido: manteve a matriz RBAC + as senhas de teste do primeiro, e a estrutura + tecnologias do segundo, mais o Git / Codespaces.

Quer que eu te passe o passo a passo de como colar ele lá no GitHub e dar o `push`?
