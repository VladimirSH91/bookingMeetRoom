from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Slot
from .base import BaseRepository

class SlotRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Slot)
