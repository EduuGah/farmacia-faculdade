# 💊 Sistema de Gestão de Medicamentos e Movimentações

Aplicação web em **Flask** para controle de medicamentos, movimentações de estoque e usuários, com login e autenticação.  
Interface responsiva feita em **Bootstrap 5**.

---

## 🚀 Funcionalidades

- **Autenticação de Usuário**
  - Login seguro com senha hash.
  - Conta admin criada automaticamente no primeiro uso (`admin / admin123`).
- **Dashboard**
  - Acesso rápido a **Medicamentos**, **Movimentações** e **Usuários**.
- **Medicamentos**
  - Cadastro e listagem de medicamentos com:
    - Nome
    - Princípio Ativo
    - Lote
    - Quantidade
    - Validade
  - Destaque em **amarelo** se a quantidade ≤ 10.
  - Destaque em **vermelho** se a validade estiver vencida.
- **Movimentações**
  - Registro automático de entradas e saídas de estoque.
  - Lista detalhada com medicamento, lote, tipo, quantidade, data e usuário.
- **Interface**
  - Design limpo e responsivo (Bootstrap).
  - Páginas separadas e estilizadas (`dashboard`, `medicamentos`, `movimentacoes`, `login`).

---

## 🗂 Estrutura do Projeto

.
├─ app.py                  # Arquivo principal Flask
├─ models.py               # Modelos SQLAlchemy (separado ou no app.py)
├─ requirements.txt        # Dependências do projeto
├─ templates/
│  ├─ base.html
│  ├─ dashboard.html
│  ├─ medicamentos.html
│  ├─ movimentacoes.html
│  └─ login.html
└─ static/
   └─ (css/js se necessário)

---

## ⚙️ Pré-Requisitos

- Python 3.9 ou superior
- pip (gerenciador de pacotes)

---

## 🔧 Instalação

1. **Clone o repositório:**
   git clone https://github.com/seu-usuario/seu-repo.git
   cd seu-repo

2. **Crie e ative um ambiente virtual (opcional, mas recomendado):**
   python -m venv venv
   # Linux/Mac
   source venv/bin/activate
   # Windows
   venv\Scripts\activate

3. **Instale as dependências:**
   pip install -r requirements.txt

---

## 🏁 Execução

1. **Rodar a aplicação:**
   flask run
   # ou
   python app.py

2. **Acesse no navegador:**
   http://127.0.0.1:5000

---

## 🗃 Banco de Dados

- O projeto usa **SQLite** por padrão.
- Ao iniciar, ele cria:
  - Tabela de **usuários** (com admin padrão).
  - Tabela de **medicamentos** com exemplos.
  - Tabela de **movimentações** com exemplos.

> Para resetar o banco: apague o arquivo `estoque.db` e reinicie o app.

---

## 👤 Conta Padrão

- **Usuário:** admin
- **Senha:** admin123
---

## 📂 Principais Arquivos

### app.py
- Configuração do Flask, SQLAlchemy e rotas.
- Criação inicial do banco e inserção de dados de exemplo.
- Rotas:
  - /login
  - /dashboard
  - /medicamentos
  - /movimentacoes

### templates/
- base.html: layout base (navbar, CSS do Bootstrap).
- login.html: página de login com formulário detalhado.
- dashboard.html: botões para cada seção.
- medicamentos.html: tabela de medicamentos com alertas de quantidade/validade.
- movimentacoes.html: histórico de movimentações.
