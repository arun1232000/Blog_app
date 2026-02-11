from fastapi import FastAPI, Response, status, HTTPException,Depends,Request
from fastapi.params import Body
from pydantic import BaseModel          #used for data validation
from typing import Optional             #used for optional values
import random
from . import models
from .database import engine,SessionLocal
from .database import Base
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext


SECRET_KEY = "873yt9yvfeb764rug3bf7643r9u1b3276tr443ufbchw98hbibr864638rfg38rbc9h43rf918e749" 
ALGORITHM ="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 300


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def hash(password: str):
    return pwd_context.hash(password)

def verify(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta or None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    # If encoded_jwt is bytes, decode it to a string immediately
    return str(encoded_jwt)

app = FastAPI()

models.Base.metadata.create_all(engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


origins = [
    "http://localhost:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Hello, python FastAPI!"}


my_posts = [{"id":1,"title":"post1","content":"content1"},
            {"id":2,"title":"post2","content":"content2"}]



class Post(BaseModel):
    title:str
    content:str

class UserCreate(BaseModel):
    user_name: str
    full_name: str
    password: str  


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print(f"Decoded Payload: {payload}")
        user_id: str = payload.get("user_id") 
        if user_id is None:
            raise credentials_exception
    except JWTError as e:
        print(f"JWT Error: {e}")
        raise credentials_exception
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user



@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # 1. Hash the password
    hashed_password = hash(user.password)
    user.password = hashed_password
    
    # 2. Save to DB
    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user



@app.post("/login")
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2PasswordRequestForm stores username in .username (even if it's an email)
    user = db.query(models.User).filter(models.User.user_name == user_credentials.username).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")
    if not verify(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")
    access_token = create_access_token(data={"user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}



@app.post("/add_post")
def create_post(payload : Post,db:Session = Depends(get_db),current_user: models.User = Depends(get_current_user)):
    new_post = models.Post(title = payload.title,content= payload.content,user_id = current_user.id)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post



@app.get("/posts")
def get_posts(db:Session=Depends(get_db),current_user: models.User = Depends(get_current_user)):
    my_posts = db.query(models.Post).filter(models.Post.user_id == current_user.id).all()
    return {"posts":my_posts}

@app.get("/all_posts")
def get_posts(db:Session=Depends(get_db)):
    my_posts = db.query(models.Post).all()
    return {"posts":my_posts}


# @app.get("/get_post/{id}")
# def get_post_by_id(id :int):
#     for post in my_posts:
#         if post['id'] == id:
#             return {f"searching post is {post}"}
#     else:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with {id} not exists...!")

@app.get("/get_post/{id}")
def get_post(id,db:Session= Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"data with {id} not exists...!")
    return post
    

@app.delete("/delete_post/{id}")
def destroy(id,db :Session = Depends(get_db)):
    db.query(models.Post).filter(models.Post.id == id).delete(synchronize_session = False)
    db.commit()
    return {"message":f"data with {id} deleted successfully"}
        


@app.put("/update_post/{id}")
def update(id :int, payload : Post, db:Session=Depends(get_db),current_user: models.User = Depends(get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == id)
    if not post.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"data with {id} not exists...!")
    else:
        data = payload.model_dump()
        post.update(data)
        db.commit()
    return {'message':f"data with {id} is updated......."}

# @app.get("/session")
# def get_dashboard_data(current_user: models.User = Depends(get_current_user)):
#     # This is effectively "getting the session"
#     return {"welcome": current_user.full_name}

@app.post("/signup")
def signUp(payload: UserCreate,db:Session=Depends(get_db)):
    hashed_password = hash(payload.password)
    user = models.User(full_name = payload.full_name, password = hashed_password, user_name = payload.user_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


        

