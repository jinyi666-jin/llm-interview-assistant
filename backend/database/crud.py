import uuid
import datetime
from sqlalchemy.orm import Session
from database.models import Conversation, FileIndex


def create_session_id() -> str:
    return uuid.uuid4().hex[:16]


def save_message(db: Session, session_id: str, role: str, content: str) -> Conversation:
    msg = Conversation(
        session_id=session_id,
        role=role,
        content=content,
        created_at=datetime.datetime.now(),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def get_conversation_history(db: Session, session_id: str, limit: int = 50):
    return (
        db.query(Conversation)
        .filter(Conversation.session_id == session_id)
        .order_by(Conversation.created_at.asc())
        .limit(limit)
        .all()
    )


def clear_conversation(db: Session, session_id: str):
    db.query(Conversation).filter(Conversation.session_id == session_id).delete()
    db.commit()


def add_file_record(db: Session, filename: str, filepath: str, status: str = "pending") -> FileIndex:
    record = FileIndex(
        filename=filename,
        filepath=filepath,
        upload_time=datetime.datetime.now(),
        compile_status=status,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_all_files(db: Session):
    return db.query(FileIndex).order_by(FileIndex.upload_time.desc()).all()


def update_file_status(db: Session, file_id: int, status: str):
    record = db.query(FileIndex).filter(FileIndex.id == file_id).first()
    if record:
        record.compile_status = status
        db.commit()


def delete_file_record(db: Session, file_id: int):
    record = db.query(FileIndex).filter(FileIndex.id == file_id).first()
    if record:
        db.delete(record)
        db.commit()


def clear_all_files(db: Session):
    db.query(FileIndex).delete()
    db.commit()


def get_file_by_id(db: Session, file_id: int):
    return db.query(FileIndex).filter(FileIndex.id == file_id).first()


def get_pending_files(db: Session):
    return db.query(FileIndex).filter(FileIndex.compile_status == "pending").all()


def get_all_sessions(db: Session):
    sessions = (
        db.query(Conversation.session_id, Conversation.created_at)
        .group_by(Conversation.session_id)
        .order_by(Conversation.created_at.desc())
        .all()
    )
    
    session_list = []
    for session in sessions:
        last_message = (
            db.query(Conversation.content)
            .filter(Conversation.session_id == session.session_id)
            .order_by(Conversation.created_at.desc())
            .first()
        )
        session_list.append({
            "session_id": session.session_id,
            "created_at": session.created_at,
            "last_message": last_message[0][:50] + "..." if last_message and len(last_message[0]) > 50 else (last_message[0] if last_message else ""),
        })
    return session_list