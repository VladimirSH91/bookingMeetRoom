from uuid import UUID

from repositories import BookingRepository
from schemes import BookingCreate, BookingResponse


class BookingServise:
    def __init__(self, booking_repository: BookingRepository):
        self.room_repository = booking_repository

    async def create_booking(self, booking_data: BookingCreate):
        pass

    async def get_all_booking():
        pass

    async def delete_booking(self, booking_id: UUID):
        pass

