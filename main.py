from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, func
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel, EmailStr
import bcrypt
import aiosmtplib
from jose import jwt
from email.message import EmailMessage
from datetime import datetime, timedelta
import random
import os
import multiprocessing  # Added to prevent .exe crashing

# ==========================================
# CONFIGURATION
# ==========================================
EMAIL_SENDER = "adkcom2114@gmail.com"
EMAIL_PASSWORD = "hkprmavadoanagkj" 

SECRET_KEY = "adk-enterprise-secret-key-99"
ALGORITHM = "HS256"

DATABASE_URL = "sqlite:///./adk_database.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
otp_storage = {}

# ==========================================
# MODELS
# ==========================================
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String); email = Column(String, unique=True, index=True)
    mobile_number = Column(String); username = Column(String, unique=True, index=True)
    hashed_password = Column(String); role = Column(String, default="cashier")

class MenuItem(Base):
    __tablename__ = "menu_items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True); category = Column(String)
    price = Column(Float); stock_quantity = Column(Integer, default=0)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, index=True)
    item_name = Column(String); price = Column(Float)
    quantity = Column(Integer); timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# ==========================================
# SCHEMAS
# ==========================================
class OTPRequest(BaseModel): email: EmailStr
class UserRegister(BaseModel): first_name: str; email: EmailStr; mobile_number: str; username: str; password: str; otp: str
class UserLogin(BaseModel): username: str; password: str
class PasswordUpdate(BaseModel): username: str; old_password: str; new_password: str
class MenuItemCreate(BaseModel): name: str; category: str; price: float; stock_quantity: int
class MenuItemUpdate(BaseModel): category: str; price: float; stock_quantity: int
class OrderItem(BaseModel): item_name: str; price: float; quantity: int
class OrderCreate(BaseModel): items: list[OrderItem]

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=8)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

app = FastAPI(title="ADK POS Enterprise", version="6.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# --- AUTH SYSTEM ---
async def send_email_async(receiver: str, subject: str, body: str):
    message = EmailMessage()
    message["From"] = EMAIL_SENDER
    message["To"] = receiver
    message["Subject"] = subject
    message.set_content(body)
    try: 
        await aiosmtplib.send(message, hostname="smtp.gmail.com", port=587, start_tls=True, username=EMAIL_SENDER, password=EMAIL_PASSWORD)
    except Exception as e: 
        print(f"Email failed: {e}")

@app.post("/api/auth/send-otp")
async def send_otp(req: OTPRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # OTP is now generated for everyone, admin bypass removed
    otp = str(random.randint(100000, 999999))
    otp_storage[req.email] = otp
    background_tasks.add_task(send_email_async, req.email, "ADK POS - Code", f"Your OTP: {otp}")
    return {"message": "OTP sent", "bypass": False}

@app.post("/api/auth/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    admin_exists = db.query(User).count() > 0
    
    # Strictly require real OTP from storage for all accounts
    if user.email not in otp_storage or otp_storage[user.email] != user.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
        
    hashed = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    new_user = User(
        first_name=user.first_name, 
        email=user.email, 
        mobile_number=user.mobile_number, 
        username=user.username, 
        hashed_password=hashed.decode('utf-8'), 
        role="admin" if not admin_exists else "cashier"
    )
    db.add(new_user); db.commit()
    return {"message": "Registered"}

@app.post("/api/auth/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or not bcrypt.checkpw(user.password.encode('utf-8'), db_user.hashed_password.encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid Credentials")
    token = create_access_token({"sub": db_user.username, "role": db_user.role})
    return {"access_token": token, "role": db_user.role, "first_name": db_user.first_name, "username": db_user.username}

@app.put("/api/settings/password")
def update_password(data: PasswordUpdate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == data.username).first()
    if not db_user or not bcrypt.checkpw(data.old_password.encode('utf-8'), db_user.hashed_password.encode('utf-8')):
        raise HTTPException(status_code=400, detail="Invalid Old Password")
    db_user.hashed_password = bcrypt.hashpw(data.new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db.commit()
    return {"message": "Password updated securely"}

# --- INVENTORY ---
@app.get("/api/menu")
def get_menu(db: Session = Depends(get_db)): return db.query(MenuItem).all()

@app.post("/api/menu/add")
def add_menu_item(item: MenuItemCreate, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(func.lower(MenuItem.name) == item.name.lower()).first()
    if db_item:
        db_item.stock_quantity += item.stock_quantity; db_item.price = item.price; db_item.category = item.category
    else:
        db_item = MenuItem(name=item.name, category=item.category, price=item.price, stock_quantity=item.stock_quantity)
        db.add(db_item)
    db.commit(); return {"message": "Inventory updated"}

@app.put("/api/menu/{item_id}")
def update_menu_item(item_id: int, item: MenuItemUpdate, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    db_item.category = item.category; db_item.price = item.price; db_item.stock_quantity = item.stock_quantity
    db.commit(); return {"message": "Updated"}

@app.delete("/api/menu/{item_id}")
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    db.delete(db_item); db.commit(); return {"message": "Deleted"}

# --- INTELLIGENCE ---
@app.get("/api/analytics/summary")
def get_summary(db: Session = Depends(get_db)):
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    orders = db.query(Order).filter(Order.timestamp >= today).all()
    revenue = sum(o.price * o.quantity for o in orders)
    unique_bills = len(set(o.order_id for o in orders))
    
    best_item_row = db.query(Order.item_name, func.sum(Order.quantity).label('total')).group_by(Order.item_name).order_by(func.sum(Order.quantity).desc()).first()
    best_item = best_item_row[0] if best_item_row else "N/A"

    cat_data = db.query(MenuItem.category, func.sum(Order.quantity)).join(Order, Order.item_name == MenuItem.name).group_by(MenuItem.category).all()
    
    return {
        "revenue": round(revenue, 2),
        "order_count": unique_bills,
        "best_seller": best_item,
        "categories": {c: q for c, q in cat_data if c}
    }

@app.get("/api/orders/history")
def get_history(db: Session = Depends(get_db)):
    return db.query(Order).order_by(Order.timestamp.desc()).all()

@app.post("/api/orders/create")
def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    batch_id = f"ADK-{random.randint(10000, 99999)}"
    for item in order_data.items:
        db_m = db.query(MenuItem).filter(MenuItem.name == item.item_name).first()
        if db_m: db_m.stock_quantity -= item.quantity
        db.add(Order(order_id=batch_id, item_name=item.item_name, price=item.price, quantity=item.quantity))
    db.commit(); return {"status": "success", "order_id": batch_id}

if __name__ == "__main__":
    import uvicorn
    # Updated launch sequence for PyInstaller compatibility
    multiprocessing.freeze_support()
    uvicorn.run(app, host="127.0.0.1", port=8000)