from uuid import UUID
from datetime import date
from collections import defaultdict

from schemes.room import RoomAvailabilityResponse
from schemes.slot import SlotAvailabilityResponse
from repositories import BookingRepository, SlotRepository, UserRepository
from schemes import BookingCreate
from models import UserRole


class BookingService:
    def __init__(self, 
                 booking_repository: BookingRepository,
                 slot_repository: SlotRepository,
                 user_repository: UserRepository):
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
            room = booking.slot.room
            room_name = room.name

            booking_data = {
                'booking_id': booking.id,
                'user_id': booking.user_id,
                'user_name': booking.user.username,
                'booking_date': booking.booking_time,
                'slot_date': booking.slot.day,
                'start_time': booking.slot.start_time,
                'end_time': booking.slot.end_time,
                'room_id': room.id,
                'room_name': room_name,
        }
            result.setdefault(room_name, []).append(booking_data)

        return result
    
    async def get_my_bookings_with_room_and_slot(self, user_id: UUID):
        bookings = await self.booking_repository.get_by_user_id_with_room_and_slot(user_id)
        result = {}

        for booking in bookings:
            room = booking.slot.room
            room_name = room.name

            booking_data = {
                'booking_id': booking.id,
                'user_id': booking.user_id,
                'user_name': booking.user.username,
                'booking_date': booking.booking_time,
                'slot_date': booking.slot.day,
                'start_time': booking.slot.start_time,
                'end_time': booking.slot.end_time,
                'room_id': room.id,
                'room_name': room_name,
        }
            result.setdefault(room_name, []).append(booking_data)

        return result
    
    async def book_slot(self, slot_id: UUID, user_id: UUID, booking_time: date):
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            return None
        slot = await self.slot_repository.get_by_id(slot_id)
        if not slot:
            return None
        if not slot.is_active:
            return None

        bookings_count = await self.booking_repository.count_bookings_for_slot(slot_id)
        if bookings_count > 0:
            return None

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

    async def get_room_availability(self, target_date: date, user_role: UserRole):
        slots = await self.slot_repository.get_by_day_with_room(target_date)

        rooms_dict = defaultdict(lambda: {
            "room_name": "",
            "capacity": 0,
            "slots": []
        })

        for slot in slots:
            room = slot.room
            rid = room.id
            rooms_dict[rid]["room_name"] = room.name
            rooms_dict[rid]["capacity"] = room.capacity

            booking = await self.booking_repository.get_by_slot_id(slot.id)
            is_booked = booking is not None

            booked_by_user_id = booking.user_id if booking and user_role == UserRole.ADMIN else None

            slot_avail = SlotAvailabilityResponse(
                slot_id=slot.id,
                start_time=slot.start_time,
                end_time=slot.end_time,
                is_booked=is_booked,
                booked_by_user_id=booked_by_user_id
            )
            rooms_dict[rid]["slots"].append(slot_avail)

        result = [
            RoomAvailabilityResponse(
                room_id=rid,
                room_name=data["room_name"],
                capacity=data["capacity"],
                slots=data["slots"]
            )
            for rid, data in rooms_dict.items()
        ]
        return result
