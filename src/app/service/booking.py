from uuid import UUID
from datetime import date

from repositories import BookingRepository, SlotRepository, UserRepository
from schemes import BookingCreate, BookingResponse


class BookingService:
    def __init__(self, 
                 booking_repository: BookingRepository,
                 slot_repository: SlotRepository,
                 user_repository: UserRepository):   # ← добавить третий параметр
        self.booking_repository = booking_repository
        self.slot_repository = slot_repository
        self.user_repository = user_repository

    async def create_booking(self, booking_data: BookingCreate):
        booking_dict = booking_data.model_dump()
        booking = await self.booking_repository.create(booking_dict)
        return booking

    async def get_all_booking(self):
        booking = await self.booking_repository.get_all()
        return booking
    
    async def get_all_with_room_and_slot(self):
        bookings = await self.booking_repository.get_all_with_room_and_slot()
        result = {}

        for booking in bookings:
            room = bookings.slot.room
            room_name = room.name

            booking_data = {
                'booking_id': booking.id,
                'user_id': booking.user_id,
                'user_name': booking.user.name,
                'booking_date': booking.booking_time,
                'slot_date': booking.slot.day,
                'start_name': booking.slot.start_time,
                'end_time': booking.slot.end_time,
                'room_id': room.id,
                'room_name': room_name,
        }
            result.setdefault(room_name, []).append(booking_data)

        return result
    
    async def book_slot(self, slot_id:UUID, user_id: UUID, booking_time: date):
        # 1. Проверка существования пользователя
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            return None
        # 2. Проверка существования слота
        slot = await self.slot_repository.get_by_id(slot_id)
        if not slot:
            return None
        # 3. Проверка активности слота
        if not slot.is_active:
            return None

        # 4. Проверка, не забронирован ли уже
        bookings_count = await self.booking_repository.count_bookings_for_slot(slot_id)
        if bookings_count > 0:
            return None

        # 5. Создание бронирования через базовый метод create (передаём словарь)
        booking_data = {
            "slot_id": slot_id,
            "user_id": user_id,
            "booking_time": booking_time
        }
        booking = await self.booking_repository.create(booking_data)
        return booking


    async def get_booking_by_id(self, booking_id: UUID):
        booking = await self.booking_repository.get_by_id(booking_id)
        return booking

    async def update_booking(self, booking_id: UUID, booking_data: BookingCreate):
        booking = await self.booking_repository.update(booking_id, booking_data)
        return booking

    async def delete_booking(self, booking_id: UUID):
        await self.booking_repository.delete(booking_id)
