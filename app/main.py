from itertools import count

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="notes", version="0.2.0")


class NoteIn(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class Note(NoteIn):
    id: int


notes: dict[int, Note] = {}
ids = count(1)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/notes")
def list_notes() -> list[Note]:
    return list(notes.values())


@app.post("/notes", status_code=201)
def create_note(data: NoteIn) -> Note:
    note = Note(id=next(ids), text=data.text)
    notes[note.id] = note
    return note


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int) -> None:
    if notes.pop(note_id, None) is None:
        raise HTTPException(status_code=404, detail="note not found")
