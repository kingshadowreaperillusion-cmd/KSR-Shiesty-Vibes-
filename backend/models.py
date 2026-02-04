from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

# User Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    password_hash: str
    email: Optional[str] = None
    email_verified: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    invite_code: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    created_at: datetime
    email: Optional[str] = None
    email_verified: Optional[bool] = None
    is_admin: Optional[bool] = False
    role: Optional[str] = "user"

# File Models
class File(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: Optional[str] = None  # For database storage
    name: str
    type: str = "file"  # "file" or "folder" - default to file
    content: Optional[str] = None
    children: Optional[List['File']] = None
    parent_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class FileCreate(BaseModel):
    name: str
    type: str = "file"  # Default to file
    content: Optional[str] = None

class FileUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[str] = None

# Project Models
class Project(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    name: str
    language: str
    description: Optional[str] = None
    files: List[File] = []
    share_token: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ProjectCreate(BaseModel):
    name: str
    language: str
    description: Optional[str] = None

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    files: Optional[List[File]] = None

# Code Execution Models
class CodeExecute(BaseModel):
    language: str
    code: str
    stdin: Optional[str] = None

class ExecutionResult(BaseModel):
    output: str
    error: Optional[str] = None
    exitCode: int
    executionTime: float

# AI Models
class AIMessage(BaseModel):
    role: str
    content: str

class AIChatRequest(BaseModel):
    provider: str
    messages: List[AIMessage]
    code: Optional[str] = None
    language: Optional[str] = None

class AISettings(BaseModel):
    user_id: str
    providers: dict  # { "openai": { "apiKey": "..." }, ... }
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Token Response
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# Phase 3 & 4: AI Team Chat Request
class AITeamChatRequest(BaseModel):
    ai_type: str = "dooski"  # dooski, drewski, king, emperor, or 'auto' for smart routing
    message: str
    code_context: Optional[str] = None
    language: str = "javascript"
    session_id: Optional[str] = None

# GitHub Sync Models
class GitHubConfig(BaseModel):
    repo_url: str
    token: str

class GitHubPushRequest(BaseModel):
    project_id: str
    repo_url: str
    token: str
    commit_message: Optional[str] = "Update from KSR Shiesty Vibes IDE"

class GitHubPullRequest(BaseModel):
    project_id: str
    repo_url: str
    token: str

class GitHubSyncResponse(BaseModel):
    success: bool
    message: str
    commit_sha: Optional[str] = None
    synced_files: Optional[List[str]] = None