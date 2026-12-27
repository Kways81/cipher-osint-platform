from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.note import Note
from app.models.user import User
from app.ownership import get_owned_case
from app.schemas.note import NoteCreate, NoteOut
from app.services.crypto import decrypt_note, encrypt_note

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("")
def create_note(
    payload: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, payload.case_id, current_user)
    encrypted_content, iv = encrypt_note(payload.body)
    note = Note(
        case_id=payload.case_id,
        encrypted_content=encrypted_content,
        iv=iv,
        created_by=current_user.id,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return {"data": NoteOut.model_validate(note), "message": "Note saved", "success": True}


@router.get("")
def list_notes(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    notes = (
        db.query(Note)
        .filter(Note.case_id == case_id, Note.created_by == current_user.id)
        .all()
    )
    results = []
    for note in notes:
        try:
            body = decrypt_note(note.encrypted_content, note.iv)
        except Exception:  # noqa: BLE001 — degrade gracefully
            # Catch any decryption failure (bad IV, corrupt ciphertext, etc.)
            body = "[decryption error]"
        results.append(
            NoteOut(
                id=note.id,
                case_id=note.case_id,
                body=body,
                created_at=note.created_at,
                updated_at=note.updated_at,
            )
        )
    return {"data": results, "message": "Notes retrieved", "success": True}
