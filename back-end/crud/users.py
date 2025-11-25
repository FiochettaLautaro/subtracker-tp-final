from sqlalchemy.orm import Session
import models, schemas 

def get_user_by_uid(db: Session, uid: str):
    return db.query(models.User).filter(models.User.uid == uid).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        uid=user.uid,
        email=user.email,
        nombre=user.nombre,
        apellido=user.apellido,
        fecha_nacimiento=user.fecha_nacimiento
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user