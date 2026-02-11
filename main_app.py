from fastapi import FastAPI,Depends,HTTPException,Response, status
from auth.core import get_current_user
from database import *
from sqlalchemy.orm import Session
from models_db import *
from contextlib import asynccontextmanager
from authx import AuthX, AuthXConfig
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from CRUD import router
from fastapi.openapi.utils import get_openapi
from schemas import *
from fastapi.staticfiles import StaticFiles
import os

# Создание таблиц
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api", tags=["API"])

# Serve static files (templates)
if os.path.exists("templates"):
    app.mount("/static", StaticFiles(directory="templates"), name="static")

# Authorization routes
@app.get("/login")
def login_page():
    return FileResponse("templates/login.html")

@app.get("/signup")
def signup_page():
    return FileResponse("templates/signup.html")

@app.get("/")
def root():
    return FileResponse("templates/home.html")

config = AuthXConfig()
config.JWT_SECRET_KEY = "SECRET_KEY"

security = AuthX(config=config)


# @app.post("/register/")
# def register_user(user: User, db: Session = Depends(get_db)):
#     existing_user = db.query(User).filter(
#         (User.username == user.username) | (User.email == user.email)
#     ).first()
#     if existing_user:
#         raise HTTPException(status_code=400, detail="Username or email already exists.")

#     new_user = User(
#         username=user.username,
#         email=user.email,
#         password=user.password
#     )
#     db.add(new_user)
#     db.commit()
#     db.refresh(new_user)
#     return {"message": "User registered successfully", "user_id": new_user.id}

    
    
# @app.post(path= "/protected",dependencies=[Depends(security.access_token_required)])
# def protected():
#     return {"data":'nishtyak'}



@app.get('/task')
def get_task(db:Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Tasks).filter(Tasks.user_id == current_user.id).all()


@app.get('/task/{task_id}')
def get_id_task(task_id:int, db:Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Tasks).filter(Tasks.id == task_id, Tasks.user_id == current_user.id).first()
    return task

@app.post('/task')
def create_task(task:TasksModel,db:Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_task = Tasks(name = task.name, description = task.description, user_id = current_user.id) 
    db.add(new_task)
    db.commit()
    return new_task


@app.put('/task/{task_id}')
def update_task(task:TasksModel,task_id:int,db:Session=Depends(get_db), current_user: User = Depends(get_current_user)):
    update_task = db.query(Tasks).filter(Tasks.id == task_id, Tasks.user_id == current_user.id).first()
    if update_task is None:
         raise HTTPException(status_code=404, detail='task not found')
    update_task.name = task.name
    update_task.description = task.description
    db.commit()
    db.refresh(update_task)
    return update_task


@app.delete('/task/{task_id}')
def delete_task(task_id:int,db:Session=Depends(get_db), current_user: User = Depends(get_current_user)):
    delete_task = db.query(Tasks).filter(Tasks.id == task_id, Tasks.user_id == current_user.id).first()
    if delete_task is None:
        raise HTTPException(status_code=404,detail='task not found')
    db.delete(delete_task)
    db.commit()
    return {"message": f"{task_id} udalit shud"}
    
    

     
    

    


