from sqlalchemy import Column, Integer, String, Boolean, DECIMAL, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import datetime

# 1. USUARIOS (Padre de todos) -> Definir primero
class User(Base):
    __tablename__ = "usuarios"  
    
    id = Column(Integer, primary_key=True, index=True)
    uid = Column(String, unique=True, index=True, nullable=False) # ID de Google
    email = Column(String, unique=True, index=True)
    nombre = Column(String)
    apellido = Column(String)
    fecha_nacimiento = Column(Date)
    
    # Relación inversa
    suscripciones = relationship("Subscription", back_populates="usuario", cascade="all, delete-orphan")

# 2. CATEGORIAS (Independiente) -> Definir segundo
class Category(Base):
    __tablename__ = "categorias"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    icon = Column(String)
    
    # Relación inversa
    suscripciones = relationship("Subscription", back_populates="categoria")

# 3. SUSCRIPCIONES (Depende de Usuario y Categoría) -> Definir tercero
class Subscription(Base):
    __tablename__ = "suscripciones"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Claves Foráneas (Apuntan a las tablas de arriba)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"))
    id_categoria = Column(Integer, ForeignKey("categorias.id"))
    
    nombre = Column(String, index=True)
    monto_original = Column(DECIMAL(10, 2)) 
    moneda = Column(String, default="ARS")
    
    frecuencia = Column(String, default="MENSUAL")
    
    # --- LÓGICA DE CUOTAS ---
    cant_cuotas = Column(Integer, nullable=True)     # Total de cuotas (ej: 12)
    cuotas_pagadas = Column(Integer, default=0)      # Cuotas pagadas (ej: 3)
    # ------------------------
    
    fecha_inicio = Column(Date)
    dia_pago = Column(Integer)
    
    activo = Column(Boolean, default=True)
    
    # Relaciones (Objetos Python)
    usuario = relationship("User", back_populates="suscripciones")
    categoria = relationship("Category", back_populates="suscripciones")
    
    # Relación con Pagos (Hijo)
    pagos = relationship("Payment", back_populates="suscripcion", cascade="all, delete-orphan")

    @property
    def pagado_este_mes(self):
        """Devuelve True si existe un pago registrado en el mes y año actual."""
        hoy = datetime.date.today()
        for pago in self.pagos:
            if pago.fecha_pago.month == hoy.month and pago.fecha_pago.year == hoy.year:
                return True
        return False

# 4. PAGOS (Depende de Suscripción) -> Definir último
class Payment(Base):
    __tablename__ = "pagos"
    
    id = Column(Integer, primary_key=True, index=True)
    id_suscripcion = Column(Integer, ForeignKey("suscripciones.id"))
    
    fecha_pago = Column(Date, default=datetime.date.today)
    monto = Column(DECIMAL(10, 2))
    
    # Relación inversa
    suscripcion = relationship("Subscription", back_populates="pagos")