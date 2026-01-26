from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from database import get_db
from sqlalchemy.orm import Session
from models_db import User
from fastapi import Depends, HTTPException, status

security = HTTPBearer()

SECRET_KEY = "your_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def get_user(id: str, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == id).first()
    return user

def get_user_by_username(username: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    return user

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Поддержка схемы авторизации
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# Проверка пароля
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


# Авторизацияи пользователь, якъе ба юзернему пароль мефахмем кияй и одам
def authenticate_user(username: str, password: str, db: Session = Depends(get_db)):
    user = get_user_by_username(username, db)
    if not user or not verify_password(password, user.password):
        return None
    return user


# Сохтани аксес токен
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# Юзера ба токен гирифтан
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # токена ай запрос мегирем
    token = credentials.credentials
    try:
        # Дешифровкаи токен
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # user.id мегирем
        username = payload.get("sub")
        
        if username is None:
            raise credentials_exception
        
        # юзера ай бд ба айди мегирем
        user = get_user(int(username), db)
        if user is None:
            raise credentials_exception
        # юзера баргардонем
        return user
    except:
        raise credentials_exception

    
