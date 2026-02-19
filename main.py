from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models.schemas import LikeRequest, CommentRequest
from agent.linkedin_agent import LinkedInAgent

import os
from dotenv import load_dotenv
from loguru import logger


# Load environment variables
load_dotenv()

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Create agent instance
agent = LinkedInAgent()


# Load allowed users from .env
ALLOWED_USERS = os.getenv("ALLOWED_USERS", "")

if ALLOWED_USERS:
    ALLOWED_USERS = [
        user.strip()
        for user in ALLOWED_USERS.split(",")
    ]
else:
    ALLOWED_USERS = []


# STARTUP EVENT
@app.on_event("startup")
async def startup_event():
    try:
        await agent.start()
        logger.info("Browser started successfully")

    except Exception as e:
        logger.error(f"Failed to start browser: {e}")


# SHUTDOWN EVENT
@app.on_event("shutdown")
async def shutdown_event():
    try:
        await agent.stop()
        logger.info("Browser closed successfully")

    except Exception as e:
        logger.error(f"Error closing browser: {e}")


# ROOT
@app.get("/")
async def root():
    return {
        "status": "Agent running"
    }


# GET FEED
@app.get("/feed")
async def get_feed():
    try:

        posts = await agent.get_feed(ALLOWED_USERS)
        return {
            "posts": posts
        }

    except Exception as e:

        logger.error(f"Error fetching feed: {e}")

        return {
            "posts": []
        }


# LIKE POST
@app.post("/like-post")
async def like_post(request: LikeRequest):

    try:

        await agent.like_post(request.post_url)

        return {
            "status": "liked"
        }

    except Exception as e:

        logger.error(f"Error liking post: {e}")

        return {
            "status": "error"
        }


# COMMENT POST
@app.post("/comment-post")
async def comment_post(request: CommentRequest):
    try:

        await agent.comment_post(
            request.post_url,
            request.comment
        )

        return {
            "status": "commented"
        }

    except Exception as e:

        logger.error(f"Error commenting: {e}")

        return {
            "status": "error"
        }
