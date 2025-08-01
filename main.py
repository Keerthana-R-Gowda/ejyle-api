from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import engine, SessionLocal
from models import Base, Employee
from schemas import EmployeeCreate

app = FastAPI()

Base.metadata.create_all(bind=engine)

# Dependency to get a database session per request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Hello, world!"}

@app.post("/users")
def create_user(user: EmployeeCreate, db: Session = Depends(get_db)):
    # Check if mobile number is already taken (optional logic)
    existing = db.query(Employee).filter(Employee.mobile == user.mobile).first()
    if existing:
        raise HTTPException(status_code=400, detail="Mobile number already exists")

    # Create new user
    new_user = Employee(
        name=user.name,
        age=user.age,
        gender=user.gender,
        mobile=user.mobile
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User created successfully",
        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "age": new_user.age,
            "gender": new_user.gender,
            "mobile": new_user.mobile,
            "available_leave": new_user.available_leave
        }
    }


#Get user by ID
@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(Employee).filter(Employee.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User ID not found")
    return {
        "id": user.id,
        "name": user.name,
        "age": user.age,
        "gender": user.gender,
        "mobile": user.mobile,
        "available_leave": user.available_leave
    }


#Get all users
@app.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(Employee).order_by(Employee.id).all()
    if not users:
        return {"message": "No user is present"}
    
    result = []
    for user in users:
        result.append({
            "id": user.id,
            "name": user.name,
            "age": user.age,
            "gender": user.gender,
            "mobile": user.mobile,
            "available_leave": user.available_leave
        })

    return {"users": result}


#Delete user by ID
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(Employee).filter(Employee.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User ID not found")
    db.delete(user)
    db.commit()
    return {
        "message": "User deleted successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "age": user.age,
            "gender": user.gender,
            "mobile": user.mobile,
            "available_leave": user.available_leave
        }
    }


#Apply leave
from datetime import datetime

@app.post("/users/{user_id}/apply_leave")
def apply_leave(user_id: int, date: str, db: Session = Depends(get_db)):
    user = db.query(Employee).filter(Employee.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User ID not found")
    try:
        leave_date = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format, expected YYYY-MM-DD")
    if leave_date.weekday() >= 5:
        return {"message": "You can't apply leave for weekend"}
    if user.available_leave <= 0:
        return {"message": "No available leave left"}
    user.available_leave -= 1
    db.commit()
    db.refresh(user)
    return {
        "message": "Leave applied successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "age": user.age,
            "gender": user.gender,
            "mobile": user.mobile,
            "available_leave": user.available_leave
        }
    }