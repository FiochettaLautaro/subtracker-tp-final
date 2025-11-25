from sqlalchemy.orm import Session
from sqlalchemy import extract
from datetime import date
# PONÉ ESTO:
import models, schemas

# --- CRUD BÁSICO ---

def create_subscription(db: Session, subscription: schemas.SubscriptionCreate, user_id: int):
    try:
        sub_data = subscription.dict()
        
        db_sub = models.Subscription(
            **sub_data,
            id_usuario=user_id
        )
        
        db.add(db_sub)
        db.commit()
        db.refresh(db_sub)
        return db_sub

    except Exception as e:
        db.rollback()
        print(f"❌ Error creando suscripción: {e}")
        raise e

def get_user_subscriptions(db: Session, user_id: int):
    return db.query(models.Subscription).filter(models.Subscription.id_usuario == user_id).all()

def update_subscription(db: Session, sub_id: int, sub_update: schemas.SubscriptionCreate):
    db_sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not db_sub:
        return None
    
    # exclude_unset evita que sobrescribas con nulls valores que no vinieron
    update_data = sub_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_sub, key, value)
    
    db.commit()
    db.refresh(db_sub)
    return db_sub

def delete_subscription(db: Session, sub_id: int):
    db_sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if db_sub:
        db.delete(db_sub)
        db.commit()
    return db_sub

# --- LÓGICA DE NEGOCIO (PAGOS) ---

def registrar_pago(db: Session, sub_id: int):
    # 1. Buscamos la suscripción
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub:
        raise Exception("Suscripción no encontrada")

    # 2. Validamos: ¿Ya pagó este mes?
    hoy = date.today()
    pago_existente = db.query(models.Payment).filter(
        models.Payment.id_suscripcion == sub_id,
        extract('month', models.Payment.fecha_pago) == hoy.month,
        extract('year', models.Payment.fecha_pago) == hoy.year
    ).first()

    if pago_existente:
        raise Exception("¡Ya pagaste esta suscripción este mes!")

    # 3. Validamos: ¿Es por cuotas y ya terminó?
    if sub.cant_cuotas and sub.cuotas_pagadas >= sub.cant_cuotas:
        raise Exception("¡Ya pagaste todas las cuotas!")

    # 4. CREAMOS EL PAGO
    nuevo_pago = models.Payment(
        id_suscripcion=sub.id,
        monto=sub.monto_original,
        fecha_pago=hoy
    )
    
    # 5. ACTUALIZAMOS EL CONTADOR
    if sub.cant_cuotas:
        sub.cuotas_pagadas += 1

    db.add(nuevo_pago)
    db.commit()
    db.refresh(sub)
    return sub