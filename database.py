from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Date, DateTime
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, scoped_session, DeclarativeBase
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

engine = create_engine("mysql+pymysql://candy:senaisp@10.135.232.12:3306/mycandygaby")

db_session = scoped_session(sessionmaker(bind=engine))

# Base = declarative_base()
class Base(DeclarativeBase):
    pass

class Usuario(Base, UserMixin):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(50), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    papel = Column(String(20), default="usuario", nullable=False)
    senha_hash = Column(String(255), nullable=False)
    genero = Column(String(20), nullable=True)
    pele = Column(String(20), nullable=True)
    cabelo = Column(String(30), nullable=True)
    cor_cabelo = Column(String(20), nullable=True)
    roupa = Column(String(30), nullable=True)
    cena_atual = Column(Integer, default=1, nullable=False)
    criado_em = Column(DateTime, server_default=func.now())
    atualizado_em = Column(DateTime, onupdate=func.now())

    # Senha
    def set_password(self, password):
        self.senha_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.senha_hash, password)

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)