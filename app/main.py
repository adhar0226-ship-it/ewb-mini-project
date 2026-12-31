import requests
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import ai, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Local AI-Powered CRUD API")


def _get_note_or_404(db: Session, note_id: int) -> models.Note:
    """Fetch a note by ID or raise a 404 HTTPException."""
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/notes", status_code=201, response_model=schemas.NoteOut)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    """Create a new note in the database."""
    note = models.Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes", response_model=list[schemas.NoteOut])
def list_notes(db: Session = Depends(get_db)):
    """Return all saved notes."""
    return db.query(models.Note).all()


@app.get("/notes/{note_id}", response_model=schemas.NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    """Return a single note by ID."""
    return _get_note_or_404(db, note_id)


@app.put("/notes/{note_id}", response_model=schemas.NoteOut)
def update_note(
    note_id: int,
    data: schemas.NoteIn,
    db: Session = Depends(get_db),
):
    """Replace the title and content of an existing note."""
    note = _get_note_or_404(db, note_id)
    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note


@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note by ID."""
    note = _get_note_or_404(db, note_id)
    db.delete(note)
    db.commit()
    return {"detail": "Note deleted"}


@app.post("/ai/ask", response_model=schemas.QAOut)
def ask_ai(data: schemas.Question, db: Session = Depends(get_db)):
    """Send a question to the local Llama model via Ollama and save the Q&A."""
    try:
        answer = ai.ask_model(data.question)
    except requests.exceptions.RequestException as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Local AI service (Ollama) is unavailable: {exc}",
        ) from exc

    qa_entry = models.QAHistory(question=data.question, answer=answer)
    db.add(qa_entry)
    db.commit()
    db.refresh(qa_entry)
    return qa_entry


@app.get("/ai/history", response_model=list[schemas.QAOut])
def get_ai_history(db: Session = Depends(get_db)):
    """Return all saved AI questions and answers."""
    return db.query(models.QAHistory).all()
