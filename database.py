from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./blog.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)    #factory for creating new Session objects, which are used to interact with the database.


class Base(DeclarativeBase): #a base class for all SQLAlchemy models, providing common functionality 
    pass


def get_db():
    with SessionLocal() as db:
        yield db #generator function that yields a database session object. 