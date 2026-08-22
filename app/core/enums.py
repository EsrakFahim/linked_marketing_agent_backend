from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"
    Agent = "agent"
    Manager = "manager"
    ChatBot = "chatbot"