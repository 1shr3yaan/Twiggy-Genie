import asyncio

from dataclasses import dataclass, field


@dataclass
class Conversation:

    messages: list = field(default_factory=list)

    confirmation_id: str | None = None

    last_order_id: str | None = None

    lock: asyncio.Lock = field(
        default_factory=asyncio.Lock
    )


conversations = {}


def get_conversation(user_id):

    if user_id not in conversations:
        conversations[user_id] = Conversation()

    return conversations[user_id]


def remember(conversation, role, content):

    conversation.messages.append({
        "role": role,
        "content": content
    })

    conversation.messages = conversation.messages[-12:]