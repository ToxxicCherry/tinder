from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import IntegrityError
from sqlalchemy import Column, Integer, String, Boolean
from config import settings



DB_URL = settings.db.url
engine = create_engine(DB_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class Lady(Base):
    __tablename__ = 'ladies'

    id = Column(Integer, primary_key=True, index=True)
    photo = Column(String, unique=True, nullable=False)
    like = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)

def add_lady(session: SessionLocal, photo: str, like: bool=True):
    lady = Lady(
        photo=photo,
        like=like
    )
    session.add(lady)
    try:
        session.commit()
        return  True
    except IntegrityError:
        session.rollback()
        return False
    except Exception as e:
        session.rollback()
        print('Ошибка при добавлении записи в БД', e, sep='\n')
        return False



