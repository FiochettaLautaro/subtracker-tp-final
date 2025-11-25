from sqlalchemy.orm import Session
# OJO ACÁ: Que no diga "from .. import models"
import models, schemas 

def create_category(db: Session, category: schemas.CategoryCreate):
    db_cat = models.Category(nombre=category.nombre, icon=category.icon)
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat