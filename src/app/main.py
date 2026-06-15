from contextlib import asynccontextmanager
from datetime import date, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from sqlalchemy.ext.asyncio import AsyncSession

from api.v1.routes import router
from db.database import init_db, async_database_session_maker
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
            existing_rooms = await room_repo.get_all()
            if not existing_rooms:
                rooms = await room_service.generate_default_rooms()

            slot_service = SlotService(slot_repo, room_repo)
            start_date = date.today()
            end_date = start_date + timedelta(days=30)
            created = await slot_service.create_default_slots(start_date, end_date)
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
    uvicorn.run(app="main:app", host="0.0.0.0", port=8000, reload=True)
