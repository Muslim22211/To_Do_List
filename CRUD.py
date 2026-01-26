from datetime import timedelta
from fastapi import APIRouter,Depends,HTTPException
from auth.core import ACCESS_TOKEN_EXPIRE_MINUTES, authenticate_user, create_access_token, get_current_user, pwd_context
from database import *
from sqlalchemy.orm import Session
from models_db import *
from schemas import *
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

router = APIRouter()

# Authorization endpoints
@router.post('/login', tags=["Auth"])
def login(user_model: UserLoginModel, db: Session = Depends(get_db)):
    """
    Login endpoint to authenticate user and return access token
    """
    user = authenticate_user(user_model.username, user_model.password, db)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, 
            "token_type": "bearer", 
            "user_id": user.id, 
            "username": user.username}

@router.post('/register', tags=["Auth"])
def register(user_model: UserLoginModel, db: Session = Depends(get_db)):
    """
    Register endpoint to create a new user account
    """
    # Check if user already exists
    existing_user = db.query(User).filter(User.username == user_model.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Hash password
    hashed_password = pwd_context.hash(user_model.password)
    
    # Create new user
    new_user = User(username=user_model.username, password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {"id": new_user.id, "username": new_user.username, "message": "User registered successfully"}

@router.get('/user',tags=['User'])
def get_user(db:Session = Depends(get_db)):
    user = db.query(User).all()
    return user


@router.post('/user',tags=["User"])
def create_user(user_model:UserLoginModel,db:Session=Depends(get_db),):
    # Check if user already exists
    existing_user = db.query(User).filter(User.username == user_model.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Hash password
    hashed_password = pwd_context.hash(user_model.password)
    new_user = User(username = user_model.username, password = hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
    
@router.get('/user/{user_id}',tags=['User'])
def get_id_user(user_id:int,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    return user

@router.put('/user/{user_id}',tags=['User']) 
def update_user(user_model:UserLoginModel, user_id:int,db:Session=Depends(get_db),):
    update_user = db.query(User).filter(User.id == user_id).first()
    if update_user is None:
        raise HTTPException(status_code=404, detail='user not found')
    update_user.username = user_model.username
    update_user.password = user_model.password
    db.commit()
    db.refresh(update_user)
    return update_user

@router.delete('/user/{user_id}',tags=['User'])
def delete_user(user_id:int,db:Session = Depends(get_db)):
    delete_user = db.query(User).filter(User.id == user_id).first()
    if delete_user is None:
        raise HTTPException(status_code=404, detail='user not found')
    db.delete(delete_user)
    db.commit()
    return {'message':'user deleted successfully'}
  
 
    
@router.post("/token")
async def login(form_data: UserLoginModel = Depends(), db:Session = Depends(get_db)):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": str(user.id)},
                                       expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    return {"access_token": access_token, "token_type": "bearer"}  


@router.get("/me")
async def read_users_me(db:Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return {"username": current_user.username,}
