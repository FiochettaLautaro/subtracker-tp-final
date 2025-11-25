from pydantic import BaseModel
from typing import Optional
from datetime import date
from decimal import Decimal

# --- USUARIOS ---
class UserCreate(BaseModel):
    uid: str        # ID de Google
    email: str
    nombre: str
    apellido: str
    fecha_nacimiento: Optional[date] = None

class UserResponse(UserCreate):
    id: int
    class Config:
        from_attributes = True

# --- SUSCRIPCIONES ---
class SubscriptionCreate(BaseModel):
    id_categoria: int
    nombre: str
    monto_original: Decimal
    moneda: str = "ARS"
    frecuencia: str = "MENSUAL"
    cant_cuotas: Optional[int] = None
    fecha_inicio: date
    dia_pago: int


class SubscriptionResponse(SubscriptionCreate):
    id: int
    id_usuario: int
    activo: bool
    cuotas_pagadas: int = 0
    
    # --- LO NUEVO ---
    pagado_este_mes: bool       # Viene del @property del modelo
    categoria: CategoryCreate   # Pydantic va a leer la relación y traer nombre e icono
    # ----------------
    
    class Config:
        from_attributes = True

class CategoryCreate(BaseModel):
    nombre: str
    icon: str
