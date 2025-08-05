from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional

app = FastAPI(title="Space Run Backend")

# In-memory 'database'
users = {}

class RegisterRequest(BaseModel):
    username: str


class SaveScoreRequest(BaseModel):
    username: str
    score: int

class PurchaseRequest(BaseModel):
    username: str
    item_type: str  # "character" or "powerup"
    item_name: str

class UserDataResponse(BaseModel):
    username: str
    high_score: int
    unlocked_characters: List[str]
    purchased_powerups: List[str]
    stars: int

@app.post("/register", response_model=UserDataResponse)
def register_user(req: RegisterRequest):
    if req.username in users:
        user = users[req.username]
    else:
        user = {
            "username": req.username,
            "high_score": 0,
            "unlocked_characters": ["Astronaut"],
            "purchased_powerups": [],
            "stars": 0
        }
        users[req.username] = user
    return user

@app.post("/save_score", response_model=UserDataResponse)
def save_score(req: SaveScoreRequest):
    if req.username not in users:
        raise HTTPException(status_code=404, detail="User not found")
    user = users[req.username]
    user["stars"] += req.score  # Add collected stars to total
    if req.score > user["high_score"]:
        user["high_score"] = req.score
    return user

@app.get("/user/{username}", response_model=UserDataResponse)
def get_user(username: str):
    if username not in users:
        raise HTTPException(status_code=404, detail="User not found")
    return users[username]

@app.post("/purchase", response_model=UserDataResponse)
def purchase_item(req: PurchaseRequest):
    if req.username not in users:
        raise HTTPException(status_code=404, detail="User not found")
    user = users[req.username]
    # Example prices - sync with your app's frontend
    prices = {
        "character": {"Alien": 20, "Robot": 30},
        "powerup": {"Shield": 100, "Double Jump": 150, "Speed Boost": 200, "Magnet": 250}
    }
    if req.item_type not in prices or req.item_name not in prices[req.item_type]:
        raise HTTPException(status_code=400, detail="Unknown item")
    cost = prices[req.item_type][req.item_name]
    if user["stars"] < cost:
        raise HTTPException(status_code=400, detail="Not enough stars")
    user["stars"] -= cost
    if req.item_type == "character" and req.item_name not in user["unlocked_characters"]:
        user["unlocked_characters"].append(req.item_name)
    if req.item_type == "powerup":
        user["purchased_powerups"].append(req.item_name)
    return user

@app.get("/leaderboard", response_model=List[UserDataResponse])
def leaderboard():
    # Top 10 users by high_score
    sorted_users = sorted(users.values(), key=lambda u: u["high_score"], reverse=True)
    return sorted_users[:10]
  