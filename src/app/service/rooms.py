from repositories import RoomRepository
from schemes import RoomCreate, RoomUpdate, RoomResponce


class RoomService:
    def __init__(self, room_repository: RoomRepository):
        self.room_repository = room_repository

    async def create_room(self, room_data: RoomCreate):
        room_dict = room_data.model_dump()
        room = await self.room_repository.create(room_dict)
        return room
    
    async def get_all_rooms(self):
        rooms = await self.room_repository.get_all()
        return rooms
    
    async def room_update(self, room_id: str, room_data: RoomUpdate):
        room_dict = room_data.model_dump()
        room = await self.room_repository.update(room_id, room_dict)
        return room
    