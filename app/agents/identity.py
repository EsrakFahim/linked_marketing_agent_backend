from contextvars import ContextVar

authenticated_user_id: ContextVar[int] = ContextVar(
    "authenticated_user_id", default=None
)


def get_agent_user_id() -> int:
    user_id = authenticated_user_id.get()

    if user_id is None:
        raise ValueError("No authenticated user ID found in context")

    return user_id
