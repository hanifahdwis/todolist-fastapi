from pydantic import BaseModel

# ── Auth ──────────────────────────────────────────────────────────────────────

class SignUpRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# ── User ──────────────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    id: int
    username: str
    role: str

    model_config = {"from_attributes": True}

# ── Todo ──────────────────────────────────────────────────────────────────────

class TodoCreate(BaseModel):
    title: str

class TodoOut(BaseModel):
    id: int
    title: str
    done: bool
    owner_id: int

    model_config = {"from_attributes": True}