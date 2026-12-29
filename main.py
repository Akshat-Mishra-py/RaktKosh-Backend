from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from typing import Annotated
from auth.schemas import User
from auth.router import router, get_current_user
app = FastAPI()

@app.get("/", 
         responses={401: {"description":"Unauthorized Access"}})
async def index(user:Annotated[User, Depends(get_current_user)]):
    print(user)
    if user is None:
        return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Try logging in")
    return user

app.include_router(router)