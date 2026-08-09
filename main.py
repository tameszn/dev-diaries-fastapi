from webbrowser import get
from fastapi import FastAPI,Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_404_NOT_FOUND
from fastapi import HTTPException,status
from fastapi.exceptions import RequestValidationError 
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException 

from schemas import PostCreate, PostResponse 


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates=Jinja2Templates(directory="templates")
posts:list[dict]=[

    {
        "id": 1,
        "author": "Alice Spacey",
        "title": "Getting Started with Flask",
        "content": "Flask is a lightweight Python web framework that makes it easy to build web applications quickly. It is perfect for beginners and small to medium-sized projects.",
        "date_posted": "2026-07-15"
    },
    {
        "id": 2,
        "author": "Rahul",
        "title": "Why Learn SQL?",
        "content": "SQL remains one of the most valuable skills for developers and data professionals because almost every application relies on databases.",
        "date_posted": "2026-07-17"
    },
    {
        "id": 3,
        "author": "Joseph Lee",
        "title": "Machine Learning Basics",
        "content": "Machine learning allows computers to learn patterns from data without being explicitly programmed for every possible scenario.",
        "date_posted": "2026-07-20"
    },
    {
        "id": 4,
        "author": "Aarav Mehta",
        "title": "Tips for Better Coding",
        "content": "Write clean, readable code, use meaningful variable names, and practice solving problems regularly to improve your programming skills.",
        "date_posted": "2026-07-22"
    },
    {
        "id": 5,
        "author": "Geetanjali ",
        "title": "Understanding APIs",
        "content": "APIs allow different software systems to communicate with each other by sending requests and receiving structured responses.",
        "date_posted": "2026-07-24"
    },
    {
        "id": 6,
        "author": "Mohit Verma",
        "title": "Learning Python Effectively",
        "content": "Focus on building small projects instead of only watching tutorials. Practical experience helps concepts stick much better.",
        "date_posted": "2026-07-26"
    },
    {
        "id": 7,
        "author": "Olivia Davis",
        "title": "Introduction to Git",
        "content": "Git helps developers track code changes, collaborate with teams, and safely manage multiple versions of a project.",
        "date_posted": "2026-07-28"
    },
    {
        "id": 8,
        "author": "Karan Banerjee",
        "title": "Deploying Web Apps",
        "content": "Platforms like Render, Railway, and Fly.io make deploying Python web applications much easier than traditional servers.",
        "date_posted": "2026-07-30"
    },
    {
        "id": 9,
        "author": "Isabella Martinez",
        "title": "Responsive Web Design",
        "content": "A responsive website adapts to different screen sizes, providing a better user experience on desktops, tablets, and mobile devices.",
        "date_posted": "2026-08-01"
    },
    {
        "id": 10,
        "author": "Daniel",
        "title": "The Importance of Testing",
        "content": "Writing unit tests helps catch bugs early, improves code reliability, and makes future refactoring much safer.",
        "date_posted": "2026-08-02"
    },
    ]





@app.get("/",include_in_schema=False,name="home")
@app.get("/posts",include_in_schema=False,name="posts")
def home(request:Request):
    return templates.TemplateResponse(request,"home.html",{"posts":posts,"title":"Home"})



@app.get("/posts/{post_id}",include_in_schema=False)
def post_page(request: Request , post_id: int):
    for post in posts:
             if post.get("id")== post_id:
                title=post["title"][:50]
                return templates.TemplateResponse(
                      request,
                      "post.html",{"post":post,"title":title}

                )

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="post not found")


@app.get("/api/posts",response_model=list[PostResponse])
def get_posts():
    return posts


@app.get("/api/posts",response_model=list[PostResponse],status_code=status.HTTP_201_CREATED,)
def create_post(post: PostCreate):
    new_id = max(p["id"] for p in posts) + 1 if posts else 1
    new_post = {
        "id": new_id,
        "author": post.author,
        "title": post.title,
        "content": post.content,
        "date_posted": "April 23, 2025",
    }
    posts.append(new_post)
    return new_post   








@app.get("/api/posts/{post_id}",response_model=list[PostResponse])
def get_post(post_id:int):
    for post in posts:
        if post.get("id") == post_id:
          return post 
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="post not found")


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
