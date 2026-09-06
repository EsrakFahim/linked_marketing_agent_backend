from sqlalchemy.ext.asyncio import AsyncSession 

async def create_oauth_state(
            db:AsyncSession,
            user_id:int,
            state:str,
            expires_at:datetime
) -> LinkedinOAuthState: