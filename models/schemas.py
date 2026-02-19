from pydantic import BaseModel
from typing import List


class Post(BaseModel):
    username: str
    text: str
    url: str

class ProfileListRequest(BaseModel):
    profiles: List[str]


class Post(BaseModel):
    author: str
    content: str
    post_url: str


class LikeRequest(BaseModel):
    post_url: str


class CommentRequest(BaseModel):
    post_url: str
    comment: str