from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from database import engine, SessionLocal, Base
import models, schemas, crud, worker
import crud
# 1. Crear tablas en BD al iniciar (si no existen)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SubTracker API - Examen")

# --- CORS ---
# Permite que el Frontend (index.html) hable con el Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- STARTUP EVENT (LO NUEVO) ---
@app.on_event("startup")
def startup_event():
    """
    Se ejecuta una sola vez cuando levantás el servidor.
    1. Arranca el hilo del Dólar.
    2. Crea la categoría por defecto si no existe (Seeding).
    """
    # 1. Arrancar Worker en segundo plano
    worker.start_background_worker()

    # 2. Verificar/Crear Categoría ID 1 (General)
    db = SessionLocal()
    try:
        # Buscamos si existe la categoría con ID 1
        cat_default = db.query(models.Category).filter(models.Category.id == 1).first()
        
        if not cat_default:
            print("🌱 [STARTUP] La categoría 'General' no existe. Creándola...")
            # Forzamos id=1 para que coincida con lo que espera el Frontend
            nueva_cat = models.Category(id=1, nombre="General", icon="🏠")
            db.add(nueva_cat)
            db.commit()
            print("✅ [STARTUP] Categoría 'General' creada exitosamente.")
        else:
            print("👌 [STARTUP] La categoría 'General' ya existe.")
            
    except Exception as e:
        print(f"⚠️ [STARTUP ERROR] Hubo un lío creando la categoría base: {e}")
    finally:
        db.close() # Importante cerrar la sesión

# --- DEPENDENCIA DB ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- RUTAS ---

@app.get("/")
def home():
    # Leemos la variable compartida del worker (protegida por Lock)
    with worker.dolar_lock:
        valor_actual = worker.dolar_blue_venta
        
    return {
        "estado": "API Online 🚀", 
        "dolar_blue_actual": valor_actual,
        "mensaje": "Andá a /docs para ver la documentación automática"
    }

# LOGIN CON GOOGLE
@app.post("/auth/google-login", response_model=schemas.UserResponse)
def login_google(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    # Buscamos si existe
    db_user = crud.get_user_by_uid(db, uid=user_data.uid)
    if db_user:
        return db_user
    
    # Si no existe, registro automático
    return crud.create_user(db=db, user=user_data)

# CREAR SUSCRIPCIÓN
@app.post("/suscripciones/", response_model=schemas.SubscriptionResponse)
def crear_suscripcion(
    suscripcion: schemas.SubscriptionCreate, 
    uid_google: str, # Recibimos el UID por Query Param
    db: Session = Depends(get_db)
):
    # Validamos usuario
    user = crud.get_user_by_uid(db, uid=uid_google)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado. ¿Hiciste login?")
    
    # Creamos la suscripción asociada a ese usuario
    # NOTA: Acá es donde fallaría si no tuviéramos la categoría ID 1 creada en el startup
    return crud.create_subscription(db=db, subscription=suscripcion, user_id=user.id)

# LISTAR SUSCRIPCIONES
@app.get("/suscripciones/{uid_google}", response_model=List[schemas.SubscriptionResponse])
def ver_suscripciones(uid_google: str, db: Session = Depends(get_db)):
    user = crud.get_user_by_uid(db, uid=uid_google)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return crud.get_user_subscriptions(db=db, user_id=user.id)

# CREAR CATEGORÍA MANUAL (Endpoint opcional para test)
@app.post("/categorias/")
def crear_categoria(categoria: schemas.CategoryCreate, db: Session = Depends(get_db)):
    return crud.create_category(db=db, category=categoria)

# --- AGREGAR AL FINAL DE main.py ---

# BORRAR SUSCRIPCIÓN
@app.delete("/suscripciones/{sub_id}")
def borrar_suscripcion(sub_id: int, db: Session = Depends(get_db)):
    sub = crud.delete_subscription(db=db, sub_id=sub_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Suscripción no encontrada")
    return {"mensaje": "Eliminado correctamente"}

# EDITAR SUSCRIPCIÓN
@app.put("/suscripciones/{sub_id}", response_model=schemas.SubscriptionResponse)
def editar_suscripcion(sub_id: int, sub_update: schemas.SubscriptionCreate, db: Session = Depends(get_db)):
    sub = crud.update_subscription(db=db, sub_id=sub_id, sub_update=sub_update)
    if not sub:
        raise HTTPException(status_code=404, detail="Suscripción no encontrada")
    return sub

@app.post("/suscripciones/{sub_id}/pagar")
def pagar_cuota(sub_id: int, db: Session = Depends(get_db)):
    try:
        # Llamamos a la función del CRUD que hace la magia
        sub_actualizada = crud.registrar_pago(db=db, sub_id=sub_id)
        
        # Devolvemos info útil para el frontend
        return {
            "mensaje": "Pago registrado exitosamente", 
            "estado_cuotas": f"{sub_actualizada.cuotas_pagadas}/{sub_actualizada.cant_cuotas or 'Inf'}"
        }
    except Exception as e:
        # Si ya pagó o hay error, devolvemos un 400 (Bad Request)
        raise HTTPException(status_code=400, detail=str(e))
    
