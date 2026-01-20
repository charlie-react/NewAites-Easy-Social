from fastapi import FastAPI,File,UploadFile,HTTPException,Form,Depends
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import PostCreate,PostResponse,UserCreate,UserRead,UserUpdate
from app.db import Post, create_db_and_tables, get_async_session,User
from contextlib import asynccontextmanager
from sqlalchemy import select
from app.image import imagekit
import os
import tempfile
import uuid
import shutil
from app.users import auth_backend,current_active_user,fastapi_users

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(fastapi_users.get_auth_router(auth_backend),prefix="/auth/jwt",tags=["auth"])
app.include_router(fastapi_users.get_register_router(UserRead,UserCreate),prefix="/auth",tags=["auth"])
app.include_router(
    fastapi_users.get_reset_password_router(),
    prefix="/auth",
    tags=["auth"],
)
app.include_router(fastapi_users.get_verify_router(UserRead),prefix="/auth",tags=["auth"])
app.include_router(fastapi_users.get_users_router(UserRead,UserUpdate),prefix="/users",tags=["users"])

# test_posts ={
#   1: {"title": "announcement", "context": "we are trying beta"},
#   2: {"title": "update", "context": "new features have been added"},
#   3: {"title": "maintenance", "context": "scheduled downtime tonight"},
#   4: {"title": "release", "context": "version 1.0 is now live"},
#   5: {"title": "alert", "context": "system performance improvement ongoing"},
#   6: {"title": "news", "context": "partnership announcement coming soon"},
#   7: {"title": "notice", "context": "terms and conditions have been updated"},
#   8: {"title": "reminder", "context": "beta feedback is highly appreciated"},
#   9: {"title": "info", "context": "user dashboard redesign in progress"},
#   10: {"title": "announcement", "context": "public launch planned soon"}
# }
#
# print(test_posts[10])
# print((test_posts.keys()))
#
#
# @app.get("/posts")
# def get_all_posts(limit: int = None):
#     if limit:
#         return list(test_posts.values())[:limit]
#     return test_posts
#
# @app.get("/posts/{id}")
# def get_one_post(id: int)->PostResponse:
#     return test_posts.get(id)
#
# @app.post("/posts")
# def create_new_post(post: PostCreate)->PostResponse:
#     new_post ={"title": post.title, "content": post.content}
#     test_posts[max(test_posts.keys()) + 1] = new_post
#     return new_post

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    user:User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    try:
        upload_result = imagekit.files.upload(
            file=file.file,
            file_name=file.filename,
            folder="/uploads",
            tags=["feed"]
        )

        post = Post(
            user_id=user.id,
            caption=caption,
            url=upload_result.url,
            file_type="video" if file.content_type.startswith("video/") else "image",
            file_name=upload_result.name
        )

        session.add(post)
        await session.commit()
        await session.refresh(post)
        return post

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        file.file.close()

@app.get("/feed")
async def get_feed(session:AsyncSession=Depends(get_async_session),user:User = Depends(current_active_user),):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts =[row[0] for row in result.all()]
    print(posts[0].__dict__)

    result = await session.execute(select(User))
    users = [row[0] for row in result.all()]
    user_dict = {u.id:u.email for u in users}

    posts_data = []
    for post in posts:
        posts_data.append({
            "id": str(post.id),
            "user_id": str(post.user_id),
            "caption": post.caption,
            "url": post.url,
            "file_name": post.file_name,
            "file_type": post.file_type,
            "created_at": post.created_at.isoformat(),
            "is_owner":post.user_id==user.id,
            "email": user_dict.get(post.user_id,"Unknown"),
        })

    return {"user_posts":posts_data}


@app.delete("/posts/{post_id}")
async def delete_post(post_id:str,session:AsyncSession=Depends(get_async_session),
                      user:User = Depends(current_active_user),):
    try:
        post_id = uuid.UUID(post_id)

        result = await session.execute(
            select(Post).where(Post.id == post_id)
        )
        post = result.scalars().first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        if post.user_id != user.id:
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to delete this post"
            )

        await session.delete(post)
        await session.commit()

        return {"success": True, "message": "Post deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

