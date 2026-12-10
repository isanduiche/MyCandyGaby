import random

from sqlalchemy.orm import Session

from database import *
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, g, app, session
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from flask_login import LoginManager, login_required, login_user, logout_user, current_user

app = Flask(__name__)
app.secret_key = "chave-secreta-mycandygaby"

# Configuração do flask_login
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Faça login para acessar'

# Prevenir gargalo "too many connections"
@app.teardown_appcontext
def shutdown_session(exception=None):
    db_session.remove()

# Carregar informações do usuário logado
@login_manager.user_loader
def load_user(user_id):
    return db_session.get(Usuario, int(user_id))

def roles_required(*papeis_permitidos):
     def decorator(f):
         @wraps(f)
         @login_required
         def decorated_function(*args, **kwargs):
             if current_user.papel not in papeis_permitidos:
                 flash('Acesso negado: Você não tem permissão para acessar essa página!', 'danger')
                 return redirect(url_for('dashboard'))
             return f(*args, **kwargs)
         return decorated_function
     return decorator
#Interface de autenticação
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')

        usuario_sql = select(Usuario).where(Usuario.email == email)
        usuario_resultado = db_session.execute(usuario_sql).scalar()
        print(usuario_resultado)
        if not usuario_resultado:
            flash('Falha na autenticação: Email não encontrado!', 'error')
            return redirect(url_for('login'))

        if usuario_resultado and usuario_resultado.check_password(senha):
            login_user(usuario_resultado)
            return redirect(url_for('jogo'))
        else:
            flash('Falha na autenticação: Email e senha inválidos!', 'error')

    return render_template(
        "login.html",
        registro=request.args.get('registro') == 'True'
    )

# Fazer logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        senha = request.form.get('senha')
        print(f"dados:{nome}, {email}, {senha}")

        if not nome and not email and not senha:
            flash('Preencha o campo!', 'error')
            return redirect(url_for('registro'))

        usuario_sql = select(Usuario).where(Usuario.email == email)
        usuario_email = db_session.execute(usuario_sql).scalar_one_or_none()
        print(f"existe?{usuario_email}")

        if usuario_email:
            flash('Email já cadastrado!', 'error')
            return redirect(url_for('registro'))
        try:
            novo_usuario = Usuario(
                nome=nome,
                email=email,
            )
            novo_usuario.set_password(senha)
            db_session.add(novo_usuario)
            db_session.commit()
            flash('Usuário cadastrado com sucesso!', 'success')
            return redirect(url_for('login'))
        except SQLAlchemyError as e:
            print(f'SQLAlchemyError: {e}')
            flash('Falha no banco de dados!', 'error')
            return redirect(url_for('registro'))
        except Exception as e:
            print(f'Ocorreu um erro ao registrar: {e}')
            flash('Ocorreu um erro ao registrar!', 'error')
            return redirect(url_for('registro'))


    return render_template('login.html')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/inicio')
def inicio():
    return render_template('inicio.html')


@app.route("/jogar")
@login_required
def jogar():
  if current_user.genero is None:
    return redirect(url_for("criar_personagem"))
  return redirect(url_for("jogo"))


@app.route("/criar_personagem", methods=["GET", "POST"])
@login_required
def criar_personagem():
  if current_user.genero is not None:
    return redirect(url_for("jogo"))

  if request.method == "POST":
    genero = request.form["genero"]
    pele = request.form["pele"]
    cabelo = request.form.get("cabelo")
    cor_cabelo = request.form.get("cor_cabelo")
    roupa = request.form["roupa"]

    cabelos_fem = ["longo_ondulado", "curto_chanel", "rabo_cavalo"]
    cabelos_masc = ["curto_baguncado", "cacheado", "topete"]
    cores_disponiveis = ["preto", "castanho", "loiro", "ruivo"]

    if genero == "aleatorio":
      genero = random.choice(["feminino", "masculino"])
      cabelo = random.choice(
          cabelos_fem if genero == "feminino" else cabelos_masc
      )
      cor_cabelo = random.choice(cores_disponiveis)
    elif genero == "masculino" and cabelo not in cabelos_masc:
      cabelo = "curto_baguncado"
    elif genero == "feminino" and cabelo not in cabelos_fem:
      cabelo = "longo_ondulado"

    from sqlalchemy import update
    from sqlalchemy.orm import Session

    with Session(engine) as session:
        comando = (
            update(Usuario)
            .where(Usuario.id == current_user.id)
            .values(
                genero=genero,
                pele=pele,
                cabelo=cabelo,
                cor_cabelo=cor_cabelo,
                roupa=roupa,
                cena_atual=1,
            )
        )
        session.execute(comando)
        session.commit()

    return redirect(url_for("jogo"))

  return render_template("criar_personagem.html")


@app.route("/jogo")
@login_required
def jogo():
  if current_user.genero is None:
    return redirect(url_for("criar_personagem"))

  return render_template("jogo.html", jogador=current_user)


if __name__ == "__main__":
    app.run(debug=True)