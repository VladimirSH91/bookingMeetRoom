from typing import List, Tuple, Set, Iterable
from datetime import date, time, timedelta
from uuid import UUID, uuid4
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from models import Slot, Booking
from schemes import SlotBulkCreate
from .base import BaseRepository

class SlotRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Slot)

    async def add_all(self, slots: Iterable[Slot]) -> None:
        """Добавить несколько объектов Slot в сессию."""
        self.db_session.add_all(slots)

    async def flush(self) -> None:
        """Сбросить ожидающие изменения в БД."""
        await self.db_session.flush()

    async def get_existing_slots_keys(
        self,
        room_ids: List[UUID],
        days: List[date],
    ) -> Set[Tuple[UUID, date, time, time]]:
        stmt = select(
            Slot.room_id, Slot.day, Slot.start_time, Slot.end_time
        ).where(
            Slot.room_id.in_(room_ids),
            Slot.day.in_(days)
        )
        result = await self.db_session.execute(stmt)
        rows = result.all()
        return {(row.room_id, row.day, row.start_time, row.end_time) for row in rows}

    async def create_slots_bulk(
        self,
        room_ids: List[UUID],
        time_intervals: List[Tuple[time, time]],
        start_date: date,
        end_date: date,
        is_active: bool = True,
        skip_existing: bool = True,
    ) -> int:
        days = []
        current = start_date
        while current <= end_date:
            days.append(current)
            current += timedelta(days=1)

        existing_keys = set()
        if skip_existing:
            existing_keys = await self.get_existing_slots_keys(room_ids, days)

        slots_to_create: List[Slot] = []
        for room_id in room_ids:
            for day in days:
                for start_t, end_t in time_intervals:
                    key = (room_id, day, start_t, end_t)
                    if key in existing_keys:
                        continue
                    slots_to_create.append(
                        Slot(
                            id=uuid4(),
                            room_id=room_id,
                            day=day,
                            start_time=start_t,
                            end_time=end_t,
                            is_active=is_active,
                        )
                    )
        if slots_to_create:
            await self.add_all(slots_to_create)
            await self.flush()
        return len(slots_to_create)
    
    async def create_default_slots(
        self,
        start_date: date,
        end_date: date,
        is_active: bool = True
    ) -> int:
        """Удобный метод, использующий стандартные интервалы и все комнаты."""
        intervals = [(time(9, 0), time(11, 0)), (time(13, 0), time(16, 0))]
        bulk = SlotBulkCreate(
            room_ids=[],   # пустой → все комнаты
            time_intervals=intervals,
            start_date=start_date,
            end_date=end_date,
            is_active=is_active,
            skip_existing=True,
        )
        return await self.create_slots_bulk(bulk)
    
    async def get_all_slots_with_bookings(self) -> List[Slot]:
        """
        Возвращает все слоты с предзагруженными:
        - комнатой (room)
        - бронированиями (bookings)
        - пользователями (user) внутри каждого бронирования
        """
        stmt = select(self.model).options(
            selectinload(self.model.room),
            selectinload(self.model.bookings).selectinload(Booking.user)
        ).order_by(self.model.day, self.model.start_time)

        result = await self.db_session.execute(stmt)
        return result.scalars().all()


    async def get_by_day_with_room(self, day: date):
        """Возвращает все слоты на указанную дату с подгрузкой комнаты."""
        stmt = select(Slot).where(Slot.day == day).options(selectinload(Slot.room))
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
