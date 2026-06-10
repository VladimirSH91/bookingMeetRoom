from contextlib import asynccontextmanager
from datetime import date, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from api.v1.routes import router
from db.database import get_async_session, init_db, async_database_session_maker
from service import RoomService, SlotService
from repositories import RoomRepository, SlotRepository


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with async_database_session_maker() as session:
        async with session.begin():
            room_repo = RoomRepository(session)
            slot_repo = SlotRepository(session)

            room_service = RoomService(room_repo)
            existing_rooms = await room_repo.get_all()  # или room_repo.count()
            if not existing_rooms:
                rooms = await room_service.generate_default_rooms()
                print(f"[Init] Комнат создано: {len(rooms)}")
            else:
                print(f"[Init] Комнаты уже существуют (найдено {len(existing_rooms)}), пропускаем создание")

            slot_service = SlotService(slot_repo, room_repo)
            start_date = date.today()
            end_date = start_date + timedelta(days=30)
            created = await slot_service.create_default_slots(start_date, end_date)
            print(f"[Init] Слотов создано: {created}")
    yield
    
app = FastAPI(
    title='Api для бронирования переговорок',
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app="main:app", host="127.0.0.1", port=8000, reload=True)
