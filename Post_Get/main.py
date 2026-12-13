from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

app = FastAPI(
    title="Quest Backend API",
    description="Small FastAPI backend for creating and retrieving quests with hearts validation (1-3).",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


class QuestCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120, description="Quest title")
    description: Optional[str] = Field(
        default="", max_length=500, description="Optional quest description"
    )
    hearts: int = Field(
        ..., ge=1, le=3, description="Quest difficulty/hearts rating (must be 1 to 3)"
    )

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be empty or whitespace")
        return stripped


class QuestResponse(BaseModel):
    id: int
    title: str
    description: str
    hearts: int
    message: str


# In-memory storage for quests
quests_db: dict[int, dict] = {}
next_quest_id: int = 1


@app.get("/", include_in_schema=False)
def serve_frontend() -> FileResponse:
    """Serve the interactive frontend test page."""
    return FileResponse(STATIC_DIR / "index.html")


@app.post(
    "/quests",
    response_model=QuestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new quest",
)
def create_quest(quest: QuestCreate) -> QuestResponse:
    """Create a quest with hearts validated between 1 and 3."""
    global next_quest_id

    quest_id = next_quest_id
    next_quest_id += 1

    record = {
        "id": quest_id,
        "title": quest.title.strip(),
        "description": (quest.description or "").strip(),
        "hearts": quest.hearts,
    }
    quests_db[quest_id] = record

    return QuestResponse(**record, message="Quest created successfully")


@app.get(
    "/quests",
    response_model=list[QuestResponse],
    status_code=status.HTTP_200_OK,
    summary="List all quests",
)
def list_quests() -> list[QuestResponse]:
    """Return all currently stored quests."""
    return [
        QuestResponse(**record, message="Quest retrieved successfully")
        for record in quests_db.values()
    ]


@app.get(
    "/quests/{quest_id}",
    response_model=QuestResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a quest by ID",
)
def get_quest(quest_id: int) -> QuestResponse:
    """Return a quest by ID or 404 if the quest ID does not exist."""
    record = quests_db.get(quest_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quest with id {quest_id} not found",
        )
    return QuestResponse(**record, message="Quest retrieved successfully")
