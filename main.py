from models import Product

from fastapi import FastAPI, Depends

from database import SessionLocal, engine

import database_models

from sqlalchemy.orm import Session

app = FastAPI()

database_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def greet():
    return "Welcome to Telusko Trac"


products = [Product(id=1, name="Laptop", description="A high performance laptop", price=1200.00),
            Product(id=2, name="Smartphone", description="A latest model smartphone", price=800.00),
            Product(id=3, name="Headphones", description="Noise cancelling headphones", price=150.00),
            Product(id=4, name="Monitor", description="4K UHD Monitor", price=400.00)]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    
    db = SessionLocal()

    count = db.query(database_models.Product).count

    if count==0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))

        db.commit()

init_db()

@app.get("/products")
def get_products(db:Session = Depends(get_db)):
    
    db_products = db.query(database_models.Product).all()
    return db_products


@app.get("/product/{product_id}")
def get_product(product_id: int, db:Session = Depends(get_db)):
    db_product = db.get(database_models.Product,1)
    if db_product:
            return db_product
        
    return "Product is not found"    

@app.post("/products")
def add_product(product: Product, db:Session = Depends(get_db)):
    db_product = database_models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    return db_product


@app.put("/product")
def update_product(id: int, product: Product, db:Session = Depends(get_db)):
    db_product = db.get(database_models.Product, id)
    if id!=product.id:
            return "You cant change the id!!!"
    if db_product:
        for key, value in product.dict(exclude_unset=True).items():
            if key!="id":
                setattr(db_product, key, value)

        db.commit()
        return "Product is updated."
        
    return "Product id in invalid"

@app.delete("/product")
def delete_product(id: int, db:Session = Depends(get_db)):
    db_product = db.get(database_models.Product, id)
    if db_product:
        db.delete(db_product)
        db.commit()
        return "Product is deleted"
        

    return "Product is not found."    
