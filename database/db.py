from database.connection import SessionLocal
from database.models import Messages

def save_message(conversation_id: int, role: str, content: str, username: str = None):
  with SessionLocal() as db:
    message = Messages(
      conversation_id = conversation_id,
      role = role,
      content = content,
      username = username
    )
    db.add(message)
    db.commit()

    return message.id

def get_channel_history(conversation_id: int):
  history = []
  with SessionLocal() as db:
    for message in db.query(Messages).filter(Messages.conversation_id == conversation_id).order_by(Messages.id.asc()).all():
      history.append({
        "role": message.role,
        "content": f"[User: {message.username}] {message.content}" if message.role == "user" and message.username != None else message.content
      })
  return history[-20:]

