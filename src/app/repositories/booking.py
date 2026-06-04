from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Booking
from .base import BaseRepository


class BookingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Booking)
        