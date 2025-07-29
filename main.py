import time
from sqlalchemy import create_engine, Column, Integer, String, MetaData, Table, insert, select
from sqlalchemy.orm import declarative_base, sessionmaker

# Setup
DATABASE_URL = "sqlite:///test.db"
engine = create_engine(DATABASE_URL, echo=False)
Base = declarative_base()
Session = sessionmaker(bind=engine)

# ORM Model
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)

# Raw Table
metadata = MetaData()

users_table = Table(
    'users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String),
    Column('age', Integer)
)

def setup_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

def insert_orm(n):
    session = Session()
    for i in range(n):
        user = User(name=f"User{i}", age=20 + (i % 10))
        session.add(user)
    session.commit()
    session.close()

def insert_raw(n):
    with engine.connect() as conn:
        conn.execute("DELETE FROM users")  # Clear table
        for i in range(n):
            name = f"User{i}"
            age = 20 + (i % 10)
            conn.execute(
                "INSERT INTO users (name, age) VALUES (?, ?)",
                (name, age)
            )

def query_orm():
    session = Session()
    users = session.query(User).filter(User.age > 25).all()
    session.close()
    return users

def query_raw():
    with engine.connect() as conn:
        result = conn.execute(select(users_table).where(users_table.c.age > 25))
        return result.fetchall()

def main():
    N = 10000  # Number of records

    print("Setting up database...")
    setup_database()

    # ORM Insert
    start = time.time()
    insert_orm(N)
    orm_insert_time = time.time() - start
    print(f"ORM Insert: {orm_insert_time:.4f} seconds")

    # ORM Query
    start = time.time()
    users_orm = query_orm()
    orm_query_time = time.time() - start
    print(f"ORM Query: {orm_query_time:.4f} seconds, {len(users_orm)} results")

    # Raw Insert
    start = time.time()
    insert_raw(N)
    raw_insert_time = time.time() - start
    print(f"Raw Insert: {raw_insert_time:.4f} seconds")

    # Raw Query
    start = time.time()
    users_raw = query_raw()
    raw_query_time = time.time() - start
    print(f"Raw Query: {raw_query_time:.4f} seconds, {len(users_raw)} results")

    print("\nSummary:")
    print(f"ORM Insert Time: {orm_insert_time:.4f}s, ORM Query Time: {orm_query_time:.4f}s")
    print(f"Raw Insert Time: {raw_insert_time:.4f}s, Raw Query Time: {raw_query_time:.4f}s")

if __name__ == "__main__":
    main()