from uuid import UUID
from typing import List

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
    
    async def get_room_by_id(self, room_id: UUID):
        room = await self.room_repository.get_by_id(room_id)
        return room
    
    async def room_update(self, room_id: UUID, room_data: RoomUpdate):
        room_dict = room_data.model_dump()
        room = await self.room_repository.update(room_id, room_dict)
        return room
    
    async def generate_default_rooms(self) -> List[RoomResponce]:
        """Генерирует стандартные комнаты, если их ещё нет."""
        existing = await self.room_repository.get_all()
        if existing:
            return [RoomResponce.model_validate(room) for room in existing]

        rooms_data = [
            RoomCreate(name="Конференц-зал «Альфа»", capacity=20),
            RoomCreate(name="Переговорная «Бета»", capacity=8),
            RoomCreate(name="Лекционный зал", capacity=50),
            RoomCreate(name="Комната для брифингов", capacity=15),
            RoomCreate(name="Малый переговорный зал", capacity=6),
        ]
        created_rooms = []
        for rd in rooms_data:
            room = await self.room_repository.create(rd)
            created_rooms.append(RoomResponce.model_validate(room))
        return created_rooms

    async def get_all_rooms(self) -> List[RoomResponce]:
        rooms = await self.room_repository.get_all()
        return [RoomResponce.model_validate(r) for r in rooms]
    