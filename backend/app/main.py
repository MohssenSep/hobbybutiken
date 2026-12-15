from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .auth import create_access_token, get_current_user, hash_password, require_admin, verify_password
from .config import settings
from .database import Base, engine, get_db
from .models import Order, OrderItem, Product, User
from .schemas import (
    AuthRequest,
    OrderCreate,
    OrderResponse,
    ProductCreate,
    ProductResponse,
    ProductUpdate,
    TokenResponse,
    UserResponse,
)

app = FastAPI(title="Hobbybutik API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(engine)
    db = get_db().__next__()
    try:
        if not db.scalar(select(User).where(User.role == "admin")):
            db.add(User(
                email=settings.admin_email.lower(),
                password_hash=hash_password(settings.admin_password),
                role="admin",
            ))
        if db.scalar(select(Product.id).limit(1)) is None:
            db.add_all([
                Product(name="Akrylfärg, havsblå", description="Lättflytande syntetisk akrylfärg för pennor, duk och DIY.", price=Decimal("89.00"), active=True),
                Product(name="Pysselkit – pärlhalsband", description="Syntetiskt pysselkit med färgglada pärlor och elastiskt tråd.", price=Decimal("149.00"), active=True),
                Product(name="Garnpaket, sommar", description="Femma mjuka garnnystan i rosa, grönt och gult.", price=Decimal("199.00"), active=True),
                Product(name="Modellera, 12 färger", description="Lättformbar modellera för skolpyssel och små figurer.", price=Decimal("119.00"), active=False),
            ])
        db.commit()
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: AuthRequest, db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="E-postadressen är redan registrerad")
    user = User(email=email, password_hash=hash_password(payload.password), role="customer")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/api/auth/login", response_model=TokenResponse)
def login(payload: AuthRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Fel e-postadress eller lösenord")
    return TokenResponse(access_token=create_access_token(user))


@app.get("/api/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user


@app.get("/api/products", response_model=list[ProductResponse])
def list_products(db: Session = Depends(get_db)):
    return list(db.scalars(select(Product).where(Product.active.is_(True)).order_by(Product.id)))


@app.get("/api/admin/products", response_model=list[ProductResponse])
def list_all_products(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    return list(db.scalars(select(Product).order_by(Product.id)))


@app.post("/api/products", response_model=ProductResponse, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.patch("/api/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Produkten hittades inte")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@app.delete("/api/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Produkten hittades inte")
    db.execute(update(OrderItem).where(OrderItem.product_id == product_id).values(product_id=None))
    db.delete(product)
    db.commit()
    return None


@app.post("/api/orders", response_model=OrderResponse, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        order = Order(owner_id=user.id, status="received")
        db.add(order)
        db.flush()
        seen: dict[int, int] = {}
        for requested in payload.items:
            seen[requested.product_id] = seen.get(requested.product_id, 0) + requested.quantity
        for product_id, quantity in seen.items():
            product = db.get(Product, product_id)
            if not product or not product.active:
                raise HTTPException(400, f"Produkten {product_id} är inte tillgänglig")
            db.add(OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                quantity=quantity,
                unit_price=product.price,
            ))
        db.commit()
        db.refresh(order)
        return order
    except Exception:
        db.rollback()
        raise


@app.get("/api/orders", response_model=list[OrderResponse])
def list_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    statement = select(Order).order_by(Order.created_at.desc())
    if user.role != "admin":
        statement = statement.where(Order.owner_id == user.id)
    return list(db.scalars(statement))


@app.get("/api/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(404, "Beställningen hittades inte")
    if user.role != "admin" and order.owner_id != user.id:
        raise HTTPException(404, "Beställningen hittades inte")
    return order
