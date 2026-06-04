from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User
from .base import BaseRepository

class UserRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=User)
        