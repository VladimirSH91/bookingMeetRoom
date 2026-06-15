from typing import Dict, List
from datetime import date, time
from repositories import SlotRepository, RoomRepository
from schemes import SlotBulkCreate


class SlotService:
    def __init__(self, 
                 slot_repository: SlotRepository, 
                 room_repository: RoomRepository):
        self.slot_repository = slot_repository
        self.room_repository = room_repository

    async def create_slots_bulk(self, data: SlotBulkCreate) -> int:
        room_ids = data.room_ids
        if not room_ids:
            room_ids = await self.room_repository.get_all_ids()
            if not room_ids:
                return 0

        return await self.slot_repository.create_slots_bulk(
            room_ids=room_ids,
            time_intervals=data.time_intervals,
            start_date=data.start_date,
            end_date=data.end_date,
            is_active=data.is_active,
            skip_existing=data.skip_existing,
        )

    async def create_default_slots(self, start_date: date, end_date: date, is_active: bool = True) -> int:
        intervals = [(time(9, 0), time(11, 0)), (time(13, 0), time(16, 0))]
        bulk = SlotBulkCreate(
            room_ids=[],
            time_intervals=intervals,
            start_date=start_date,
            end_date=end_date,
            is_active=is_active,
            skip_existing=True,
        )
        return await self.create_slots_bulk(bulk)

    async def get_slots_with_booking_info(self) -> Dict[str, List[dict]]:
        slots = await self.slot_repository.get_all_slots_with_bookings()
        
        result = {}
        for slot in slots:
            room_name = slot.room.name
            
            bookings_info = []
            for booking in slot.bookings:
                bookings_info.append({
                    'booking_id': str(booking.id),
                    'user_id': str(booking.user_id),
                    'user_name': booking.user.username,
                    'booking_date': booking.booking_time.isoformat(),
                })
            
            slot_info = {
                'slot_id': str(slot.id),
                'date': slot.day.isoformat(),
                'start_time': slot.start_time.isoformat(),
                'end_time': slot.end_time.isoformat(),
                'is_active': slot.is_active,
                'bookings': bookings_info,
            }
            
            result.setdefault(room_name, []).append(slot_info)
        
        return result
    