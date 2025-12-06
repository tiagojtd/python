from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from database import Base

class Emitente(Base):
    __tablename__ = 'EMITENTE'

    EMI_CODIGO = Column(Integer, primary_key=True)
    EMI_RAZAO = Column(String)
    EMI_FANTASIA = Column(String)
    EMI_COL_OS_LOGIN = Column(String)
    EMI_COL_OS_SENHA = Column(String)
    EMI_COL_OS_LIBERADO = Column(Integer)  # use 0/1 in DB
    EMI_COL_TECNICO = Column(Integer)     # 0/1 or technician id depending on your DB

class OrdemServicoProjetoTecnico(Base):
    __tablename__ = 'ORDEM_SERVICO_PROJETO_TECNICO'

    # Você mencionou chave primária composta: OSPU_OSP_ID + OSPU_TECNICO
    OSPU_OSP_ID = Column(Integer, primary_key=True)
    OSPU_TECNICO = Column(Integer, ForeignKey("EMITENTE.EMI_CODIGO"), primary_key=True)
    OSPU_TECNICO_NIVEL = Column(Integer)             # 1=ADMINISTRADOR,2=GERENTE,3=PUBLICO
    OSPU_TECNICO_PROJETO_PADRAO = Column(Integer)    # 1 = PADRAO
