from fastapi import FastAPI, Depends #for dependency injection
from fastapi.middleware.cors import CORSMiddleware #to allow cross-origin requests
from models import products # Pydantic model for request body
from database import SessionLocal, engine # SQLAlchemy session and engine
import database_models # SQLAlchemy models for database tables
from sqlalchemy.orm import Session # for type hinting the database session

app = FastAPI() # create FastAPI instance
app.add_middleware( 
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"] # allow all HTTP methods (GET, POST, PUT, DELETE, etc.
)
# create tables
database_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def greet():
    return "welcome to adi world"

# initial data (Pydantic)
products_list = [
    products(id=1, name="laptop", description="this is a laptop", price=50000, quantity=10),
    products(id=2, name="mobile", description="this is a mobile", price=20000, quantity=20),
    products(id=3, name="tablet", description="this is a tablet", price=30000, quantity=15),
    products(id=4, name="monitor", description="this is a monitor", price=10000, quantity=5),
]

# dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# initialize DB
def init_db():
    db = SessionLocal()
    count = db.query(database_models.product).count()
    if count == 0:
        for p in products_list:
            db.add(database_models.product(**p.model_dump())) # unpacking the Pydantic model to create SQLAlchemy model instances
        db.commit()
    db.close()

init_db()

# ---------------- CRUD APIs ----------------

# GET all products
@app.get("/products")
def get_all_products(db: Session = Depends(get_db)): # dependency injection
    return db.query(database_models.product).all() # fetch all products from the database

# GET product by id
@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    product_db = db.query(database_models.product).filter(database_models.product.id == id).first()
    if product_db:
        return product_db
    return {"error": "product not found"}

# CREATE product
@app.post("/products")
def create_product(product: products, db: Session = Depends(get_db)):
    db_product = database_models.product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return {"message": "product created successfully"}

# UPDATE product
@app.put("/products/{id}")
def update_product(id: int, product: products, db: Session = Depends(get_db)):
    db_product = db.query(database_models.product).filter(database_models.product.id == id).first()
    if not db_product:
        return {"error": "product not found"}

    db_product.name = product.name
    db_product.description = product.description
    db_product.price = product.price
    db_product.quantity = product.quantity

    db.commit()
    return {"message": "product updated successfully"}

# DELETE product
@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.product).filter(database_models.product.id == id).first()
    if not db_product:
        return {"error": "product not found"}

    db.delete(db_product)
    db.commit()
    return {"message": "product deleted successfully"}
