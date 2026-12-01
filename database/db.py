from database.connection import SessionLocal
from database.models import Messages, Conversations


def save_message(message, role: str, content: str, username: str = None):
  with SessionLocal() as db:
    conversation = db.query(Conversations).filter(Conversations.channel_id == message.channel.id).first()

    if not conversation:
      conversation = Conversations(
        server_id = message.guild.id,
        channel_id = message.channel.id
      )
      db.add(conversation)
      db.flush()

    message = Messages(
      conversation_id = conversation.id,
      role = role,
      content = content,
      username = username
    )

    db.add(message)
    db.commit()

    return conversation.id

def get_channel_history(conversation_id: int):
  history = []
  with SessionLocal() as db:
    for message in db.query(Messages).filter(Messages.conversation_id == conversation_id).order_by(Messages.id.desc()).limit(20).all():
      history.append({
        "role": message.role,
        "content": f"[User: {message.username}] (message: {message.content})" if message.role == "user" and message.username != None else message.content
      })
  return history[::-1]

