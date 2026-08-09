from webbrowser import get
from fastapi import FastAPI,Request,Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_404_NOT_FOUND
from fastapi import HTTPException,status
from fastapi.exceptions import RequestValidationError 
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException 

from sqlalchemy import select
from sqlalchemy.orm import Session
import models
from database import Base,engine,get_db
from schemas import PostCreate, PostResponse ,UserCreate,UserResponse

from typing import Annotated


Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")

templates=Jinja2Templates(directory="templates")

# posts:list[dict]=[

#     {
#         "id": 1,
#         "author": "Alice Spacey",
#         "title": "Getting Started with Flask",
#         "content": "Flask is a lightweight Python web framework that makes it easy to build web applications quickly. It is perfect for beginners and small to medium-sized projects.",
#         "date_posted": "2026-07-15"
#     },
#     {
#         "id": 2,
#         "author": "Rahul",
#         "title": "Why Learn SQL?",
#         "content": "SQL remains one of the most valuable skills for developers and data professionals because almost every application relies on databases.",
#         "date_posted": "2026-07-17"
#     },
#     {
#         "id": 3,
#         "author": "Joseph Lee",
#         "title": "Machine Learning Basics",
#         "content": "Machine learning allows computers to learn patterns from data without being explicitly programmed for every possible scenario.",
#         "date_posted": "2026-07-20"
#     },
#     {
#         "id": 4,
#         "author": "Aarav Mehta",
#         "title": "Tips for Better Coding",
#         "content": "Write clean, readable code, use meaningful variable names, and practice solving problems regularly to improve your programming skills.",
#         "date_posted": "2026-07-22"
#     },
#     {
#         "id": 5,
#         "author": "Geetanjali ",
#         "title": "Understanding APIs",
#         "content": "APIs allow different software systems to communicate with each other by sending requests and receiving structured responses.",
#         "date_posted": "2026-07-24"
#     },
#     {
#         "id": 6,
#         "author": "Mohit Verma",
#         "title": "Learning Python Effectively",
#         "content": "Focus on building small projects instead of only watching tutorials. Practical experience helps concepts stick much better.",
#         "date_posted": "2026-07-26"
#     },
#     {
#         "id": 7,
#         "author": "Olivia Davis",
#         "title": "Introduction to Git",
#         "content": "Git helps developers track code changes, collaborate with teams, and safely manage multiple versions of a project.",
#         "date_posted": "2026-07-28"
#     },
#     {
#         "id": 8,
#         "author": "Karan Banerjee",
#         "title": "Deploying Web Apps",
#         "content": "Platforms like Render, Railway, and Fly.io make deploying Python web applications much easier than traditional servers.",
#         "date_posted": "2026-07-30"
#     },
#     {
#         "id": 9,
#         "author": "Isabella Martinez",
#         "title": "Responsive Web Design",
#         "content": "A responsive website adapts to different screen sizes, providing a better user experience on desktops, tablets, and mobile devices.",
#         "date_posted": "2026-08-01"
#     },
#     {
#         "id": 10,
#         "author": "Daniel",
#         "title": "The Importance of Testing",
#         "content": "Writing unit tests helps catch bugs early, improves code reliability, and makes future refactoring much safer.",
#         "date_posted": "2026-08-02"
#     },
#     ]





## home
@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post))
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "home.html",
        {"posts": posts, "title": "Home"},
    )




@app.get("/posts/{post_id}", include_in_schema=False)
def post_page(request: Request, post_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if post:
        title = post.title[:50]
        return templates.TemplateResponse(
            request,
            "post.html",
            {"post": post, "title": title},
        )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")


@app.get("/users/{user_id}/posts", include_in_schema=False, name="user_posts")
def user_posts_page(
    request: Request,
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    result = db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    result = db.execute(select(models.Post).where(models.Post.user_id == user_id))
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "user_posts.html",
        {"posts": posts, "user": user, "title": f"{user.username}'s Posts"},
    )





@app.post("/api/Users",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user:UserCreate,db:Annotated[Session,Depends(get_db)]):
    result=db.execute(select(models.User).where(models.User.username==user.username),
                      
     )
    existing_user=result.scalars().first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Username already exists")

    
    result=db.execute(select(models.User).where(models.User.email==user.email),
                          
         )
    existing_email=result.scalars().first()
    if existing_email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="email already exists")
    user=models.User(username=user.username,email=user.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user






@app.get("/api/users/{user_id}",response_model=list[UserResponse])
def get_user(user_id:int,db:Annotated[Session,Depends(get_db)]):  

    result=db.execute(select(models.User).where(models.User.id==user_id))
    user=result.scalars().first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
    return user

 

#get user posts
@app.get("/api/users/{user_id}/posts", response_model=list[PostResponse])
def get_user_posts(user_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    result = db.execute(select(models.Post).where(models.Post.user_id == user_id))
    posts = result.scalars().all()
    return posts




## get_posts
@app.get("/api/posts", response_model=list[PostResponse])
def get_posts(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post))
    posts = result.scalars().all()
    return posts


## create_post
@app.post(
    "/api/posts",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(post: PostCreate, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.id == post.user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    new_post = models.Post(
        title=post.title,
        content=post.content,
        user_id=post.user_id,
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post








## get_post
@app.get("/api/posts/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if post:
        return post
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")


## StarletteHTTPException Handler
@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again."
    )

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail": message},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code,
            "title": exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )


### RequestValidationError Handler
@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": exception.errors()},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
