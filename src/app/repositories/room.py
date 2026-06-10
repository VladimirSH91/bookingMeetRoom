import uuid
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models import Room
from .base import BaseRepository

class RoomRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Room)

    async def get_all_ids(self) -> List[uuid.UUID]:
        result = await self.db_session.execute(select(Room.id))
        return [row[0] for row in result.all()]
        