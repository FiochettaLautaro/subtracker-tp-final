from sqlalchemy import create_engine
# Importante: En versiones modernas de SQLAlchemy (1.4+), esto viene de .orm
from sqlalchemy.orm import sessionmaker, declarative_base 

#CONEXIÓN

SQLALCHEMY_DATABASE_URL = "postgresql+psycopg2://postgres:Giuli2022@localhost/subtracker_db"

# Mantiene conexiones abiertas para que la API responda rápido.
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 3. FÁBRICA DE SESIONES (SESSION LOCAL)
# cream una sesión nueva para CADA petición que llega a la API.

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# CLASE BASE (ORM)
# modelos (User, Subscription) heredan de esta clase.
Base = declarative_base() 

# --- BLOQUE DE DEBUG (SOLO PARA TESTEAR) ---
if __name__ == "__main__":
    try:
        print("🔌 Intentando conectar a PostgreSQL...")
        with engine.connect() as connection:
            print("✅ ¡CONEXIÓN EXITOSA! La contraseña y la BD están joya.")
    except Exception as e:
        print("\n❌ ERROR CRÍTICO DE CONEXIÓN:")
        print("Revisá usuario, contraseña o si el servicio de Postgres está prendido.")
        print(f"Detalle del error: {e}")