
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="User Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class User(BaseModel):
    id: int
    name: str
    email: str
    phone: str


users = {
    1: User(
        id=1,
        name="Ahmad Bahrami",
        email="ahmadb@gmail.com",
        phone="09020000001"
    ),
    2: User(
        id=2,
        name="Faezeh Naeij",
        email="faeze@gmail.com",
        phone="09110000002"
    )
}


@app.get("/")
def home():
    return {"message": "Welcome to User Service"}


@app.get("/users")
def get_users():
    return list(users.values())


@app.get("/users/{user_id}")
def get_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    return users[user_id]


@app.post("/users")
def add_user(user: User):
    if user.id in users:
        raise HTTPException(status_code=409, detail="User already exists")

    users[user.id] = user
    return {"message": "User added successfully", "user": user}


@app.put("/users/{user_id}")
def update_user(user_id: int, updated_user: User):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    if updated_user.id != user_id:
        raise HTTPException(status_code=400, detail="ID mismatch")

    users[user_id] = updated_user
    return {"message": "User updated successfully", "user": updated_user}


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    del users[user_id]
    return {"message": "User deleted successfully"}


@app.get("/users/search")
def search_users(query: str):
    result = [
        user for user in users.values()
        if query.lower() in user.name.lower()
        or query.lower() in user.email.lower()
    ]
    return result
