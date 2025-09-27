from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
from dataclasses import dataclass
from flask_cors import CORS
from sqlalchemy.orm import joinedload

# ==========================
# Inicialização do Flask
# ==========================
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///estoque.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'sua_chave_secreta_aqui_mude_em_producao'

# ==========================
# Extensões
# ==========================
db = SQLAlchemy(app)
CORS(app)

# ==========================
# Flask-Login
# ==========================
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==========================
# Modelos de dados
# ==========================
class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='user')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@dataclass
class Medicamento(db.Model):
    id: int = db.Column(db.Integer, primary_key=True)
    nome: str = db.Column(db.String(100), nullable=False)
    principio_ativo: str = db.Column(db.String(100))
    lote: str = db.Column(db.String(50))
    quantidade: int = db.Column(db.Integer)
    data_validade: date = db.Column(db.Date)

@dataclass
class Movimentacao(db.Model):
    id: int = db.Column(db.Integer, primary_key=True)
    data: datetime = db.Column(db.DateTime, default=datetime.utcnow)
    medicamento_id: int = db.Column(db.Integer, db.ForeignKey('medicamento.id'))
    tipo: str = db.Column(db.String(10))
    quantidade: int = db.Column(db.Integer)
    usuario: str = db.Column(db.String(50))

    medicamento = db.relationship('Medicamento', backref=db.backref('movimentacoes', lazy=True))

# ==========================
# Carregador de usuários
# ==========================
@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ==========================
# Inicialização do banco
# ==========================
with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Usuário admin
    admin = Usuario(username='admin', nome='Administrador', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Medicamentos
    m1 = Medicamento(nome="Dipirona", principio_ativo="Dipirona Sódica", lote="L001", quantidade=100, data_validade=date(2025,12,31))
    m2 = Medicamento(nome="Paracetamol", principio_ativo="Paracetamol", lote="L002", quantidade=50, data_validade=date(2025,11,30))
    db.session.add_all([m1, m2])
    db.session.commit()  # commit para gerar IDs
    
    # Movimentações
    mov1 = Movimentacao(medicamento_id=m1.id, tipo="entrada", quantidade=m1.quantidade, usuario="admin")
    mov2 = Movimentacao(medicamento_id=m2.id, tipo="entrada", quantidade=m2.quantidade, usuario="admin")
    db.session.add_all([mov1, mov2])
    db.session.commit()

# ==========================
# Rota padrão para redirecionar para login
# ==========================
@app.route('/')
def index():
    return redirect(url_for('login'))

# ==========================
# Rotas de autenticação
# ==========================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = Usuario.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        return render_template('login.html', error='Usuário ou senha inválidos')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ==========================
# Rotas HTML (Dashboard e páginas)
# ==========================
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/medicamentos')
@login_required
def medicamentos_page():
    medicamentos = Medicamento.query.all()
    return render_template('medicamentos.html', medicamentos=medicamentos)

@app.route('/movimentacoes')
@login_required
def movimentacoes_page():
    # Busca todas as movimentações com os medicamentos carregados
    movimentacoes = (
        Movimentacao.query
        .options(joinedload(Movimentacao.medicamento))
        .order_by(Movimentacao.data.desc())
        .all()
    )
    return render_template('movimentacoes.html', movimentacoes=movimentacoes)



@app.route('/usuarios')
@login_required
def usuarios_page():
    usuarios = Usuario.query.all()
    return render_template('usuarios.html', usuarios=usuarios)

# ==========================
# API Endpoints
# ==========================
@app.route('/api/medicamentos', methods=['GET'])
@login_required
def get_medicamentos():
    return jsonify(Medicamento.query.all())

@app.route('/api/medicamentos', methods=['POST'])
@login_required
def add_medicamento():
    dados = request.get_json()
    if not all([dados.get('nome'), dados.get('lote'), dados.get('quantidade'), dados.get('data_validade')]):
        return jsonify({"error": "Dados incompletos"}), 400
    existente = Medicamento.query.filter_by(lote=dados['lote']).first()
    if existente:
        return jsonify({"error": "Já existe um medicamento com este lote"}), 400
    data_validade = datetime.strptime(dados['data_validade'], '%Y-%m-%d').date()
    novo = Medicamento(
        nome=dados['nome'],
        principio_ativo=dados.get('principio_ativo', ''),
        lote=dados['lote'],
        quantidade=dados['quantidade'],
        data_validade=data_validade
    )
    db.session.add(novo)
    db.session.commit()
    return jsonify({"message": "Medicamento adicionado com sucesso", "id": novo.id}), 201

@app.route('/api/movimentacoes', methods=['GET'])
@login_required
def get_movimentacoes():
    return jsonify(Movimentacao.query.all())

@app.route('/api/movimentacoes', methods=['POST'])
@login_required
def add_movimentacao():
    dados = request.get_json()
    if not all([dados.get('medicamento_id'), dados.get('tipo'), dados.get('quantidade')]):
        return jsonify({"error": "Dados incompletos"}), 400
    if dados['tipo'] not in ['entrada', 'saida']:
        return jsonify({"error": "Tipo deve ser 'entrada' ou 'saida'"}), 400
    med = Medicamento.query.get(dados['medicamento_id'])
    if not med:
        return jsonify({"error": "Medicamento não encontrado"}), 404
    if dados['tipo'] == 'saida' and dados['quantidade'] > med.quantidade:
        return jsonify({"error": "Quantidade indisponível em estoque"}), 400
    if dados['tipo'] == 'entrada':
        med.quantidade += dados['quantidade']
    else:
        med.quantidade -= dados['quantidade']
    nova = Movimentacao(
        medicamento_id=dados['medicamento_id'],
        tipo=dados['tipo'],
        quantidade=dados['quantidade'],
        usuario=dados.get('usuario', current_user.username)
    )
    db.session.add(nova)
    db.session.commit()
    return jsonify({"message": "Movimentação registrada com sucesso"}), 201

@app.route('/api/alertas', methods=['GET'])
@login_required
def get_alertas():
    hoje = date.today()
    trinta_dias = hoje + timedelta(days=30)
    alertas = []
    for med in Medicamento.query.all():
        if med.data_validade < hoje:
            alertas.append({"tipo": "VENCIDO", "medicamento": med.nome, "lote": med.lote, "data_validade": str(med.data_validade), "quantidade": med.quantidade})
        elif med.data_validade <= trinta_dias:
            alertas.append({"tipo": "PRÓXIMO DO VENCIMENTO", "medicamento": med.nome, "lote": med.lote, "data_validade": str(med.data_validade), "dias_para_vencer": (med.data_validade-hoje).days, "quantidade": med.quantidade})
        if med.quantidade <= 10:
            alertas.append({"tipo": "ESTOQUE BAIXO", "medicamento": med.nome, "lote": med.lote, "quantidade": med.quantidade})
    return jsonify(alertas)

# ==========================
# Context processor
# ==========================
@app.context_processor
def inject_today():
    # Retorna a data atual para o template
    return {'today': date.today}

# ==========================
# Execução
# ==========================
if __name__ == '__main__':
    app.run(debug=True)
