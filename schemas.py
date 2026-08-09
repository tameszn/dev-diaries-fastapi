from pydantic import BaseModel,ConfigDict,EmailStr,Field
from datetime import datetime




class UserBase(BaseModel):
    username: str = Field(min_Length=1,max_length=50)  #setting constraints 
    email: EmailStr = Field(max_length=70)




class UserCreate(UserBase):
    pass



class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    image_path: str
    image_file: str | None


class PostBase (BaseModel):
    
    title: str=Field (min_length=1,max_length=100) #setting constraints because the fields can accept any string including empty as well
    content: str = Field(min_length=1)
    author: str= Field(min_length=1,max_length=100)


class PostCreate(PostBase):
    user_id: int


class PostResponse(PostBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int 
    user_id: int
    date_posted: datetime
    author: UserResponse

