import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from datetime import date, time
from app.service import BookingService
from app.schemes import BookingCreate

@pytest.fixture
def mock_booking_repo():
    return AsyncMock()

@pytest.fixture
def mock_slot_repo():
    return AsyncMock()

@pytest.fixture
def mock_user_repo():
    return AsyncMock()

@pytest.fixture
def sample_booking_data():
    return BookingCreate(
        room_id=uuid4(),
        slot_id=uuid4(),
        booking_time=date(2026, 6, 12)
    )

@pytest.fixture
def mock_user():
    user = MagicMock()
    user.id = uuid4()
    user.username = "testuser"
    return user

@pytest.fixture
def mock_room():
    room = MagicMock()
    room.id = uuid4()
    room.name = "Conference Room A"
    room.capacity = 10
    return room

@pytest.fixture
def mock_slot(mock_room):
    slot = MagicMock()
    slot.id = uuid4()
    slot.day = date(2026, 6, 12)
    slot.start_time = time(10, 0)
    slot.end_time = time(11, 0)
    slot.is_active = True
    slot.room = mock_room
    return slot

@pytest.fixture
def mock_booking(mock_slot, mock_user):
    booking = MagicMock()
    booking.id = uuid4()
    booking.user_id = mock_user.id
    booking.user = mock_user
    booking.booking_time = date(2026, 6, 12)
    booking.slot = mock_slot
    return booking

@pytest.fixture
def booking_service(mock_booking_repo, mock_slot_repo, mock_user_repo):
    return BookingService(
        booking_repository=mock_booking_repo,
        slot_repository=mock_slot_repo,
        user_repository=mock_user_repo
    )

@pytest.mark.asyncio
async def test_create_booking_success(booking_service, mock_booking_repo, sample_booking_data):
    expected_result = {
        "id": uuid4(),
        "room_id": sample_booking_data.room_id,
        "slot_id": sample_booking_data.slot_id,
        "booking_time": sample_booking_data.booking_time,
    }
    mock_booking_repo.create.return_value = expected_result
    result = await booking_service.create_booking(sample_booking_data)
    mock_booking_repo.create.assert_awaited_once_with(sample_booking_data.model_dump())
    assert result == expected_result

@pytest.mark.asyncio
async def test_create_booking_repository_raises(booking_service, mock_booking_repo, sample_booking_data):
    mock_booking_repo.create.side_effect = Exception("DB error")
    with pytest.raises(Exception, match="DB error"):
        await booking_service.create_booking(sample_booking_data)

@pytest.mark.asyncio
async def test_calls_expected_once(booking_service, mock_booking_repo, sample_booking_data):
    await booking_service.create_booking(sample_booking_data)
    mock_booking_repo.create.assert_awaited_once()

@pytest.mark.asyncio
async def test_get_all_booking_success(booking_service, mock_booking_repo):
    expected_bookings = [
        {"id": uuid4(), "room_id": uuid4(), "slot_id": uuid4(), "booking_time": date(2026, 6, 12)},
        {"id": uuid4(), "room_id": uuid4(), "slot_id": uuid4(), "booking_time": date(2026, 6, 13)},
    ]
    mock_booking_repo.get_all.return_value = expected_bookings

    result = await booking_service.get_all_booking()

    mock_booking_repo.get_all.assert_awaited_once_with()
    assert result == expected_bookings

@pytest.mark.asyncio
async def test_get_all_booking_empty(booking_service, mock_booking_repo):
    mock_booking_repo.get_all.return_value = []

    result = await booking_service.get_all_booking()

    mock_booking_repo.get_all.assert_awaited_once_with()
    assert result == []

@pytest.mark.asyncio
async def test_get_all_booking_repository_error(booking_service, mock_booking_repo):
    mock_booking_repo.get_all.side_effect = Exception("DB connection error")

    with pytest.raises(Exception, match="DB connection error"):
        await booking_service.get_all_booking()

    mock_booking_repo.get_all.assert_awaited_once_with()

@pytest.mark.asyncio
async def test_get_all_booking_called_once(booking_service, mock_booking_repo):
    mock_booking_repo.get_all.return_value = []
    await booking_service.get_all_booking()
    mock_booking_repo.get_all.assert_awaited_once()
    

@pytest.mark.asyncio
async def test_get_all_with_room_and_slot_success(booking_service, mock_booking_repo, mock_booking):
    mock_booking_repo.get_all_with_room_and_slot.return_value = [mock_booking]
    result = await booking_service.get_all_with_room_and_slot()
    
    expected_room_name = mock_booking.slot.room.name
    assert expected_room_name in result
    assert len(result[expected_room_name]) == 1
    booking_data = result[expected_room_name][0]
    assert booking_data['booking_id'] == mock_booking.id
    assert booking_data['user_name'] == mock_booking.user.username
    assert booking_data['room_name'] == expected_room_name

@pytest.mark.asyncio
async def test_get_all_with_room_and_slot_empty(booking_service, mock_booking_repo):
    mock_booking_repo.get_all_with_room_and_slot.return_value = []
    result = await booking_service.get_all_with_room_and_slot()
    assert result == {}

@pytest.mark.asyncio
async def test_get_all_with_room_and_slot_repository_error(booking_service, mock_booking_repo):
    mock_booking_repo.get_all_with_room_and_slot.side_effect = Exception("DB error")
    with pytest.raises(Exception, match="DB error"):
        await booking_service.get_all_with_room_and_slot()

@pytest.mark.asyncio
async def test_get_my_bookings_success(booking_service, mock_booking_repo, mock_booking):
    user_id = mock_booking.user_id
    mock_booking_repo.get_by_user_id_with_room_and_slot.return_value = [mock_booking]
    result = await booking_service.get_my_bookings_with_room_and_slot(user_id)
    
    mock_booking_repo.get_by_user_id_with_room_and_slot.assert_awaited_once_with(user_id)
    expected_room_name = mock_booking.slot.room.name
    assert result[expected_room_name][0]['booking_id'] == mock_booking.id

@pytest.mark.asyncio
async def test_get_my_bookings_empty(booking_service, mock_booking_repo):
    user_id = uuid4()
    mock_booking_repo.get_by_user_id_with_room_and_slot.return_value = []
    result = await booking_service.get_my_bookings_with_room_and_slot(user_id)
    assert result == {}

@pytest.mark.asyncio
async def test_get_my_bookings_repository_error(booking_service, mock_booking_repo):
    user_id = uuid4()
    mock_booking_repo.get_by_user_id_with_room_and_slot.side_effect = Exception("DB error")
    with pytest.raises(Exception):
        await booking_service.get_my_bookings_with_room_and_slot(user_id)

@pytest.mark.asyncio
async def test_book_slot_success(booking_service, mock_user_repo, mock_slot_repo, mock_booking_repo):
    slot_id = uuid4()
    user_id = uuid4()
    booking_time = date(2026, 6, 12)
    
    mock_user = MagicMock()
    mock_user_repo.get_by_id.return_value = mock_user
    mock_slot = MagicMock()
    mock_slot.is_active = True
    mock_slot_repo.get_by_id.return_value = mock_slot
    mock_booking_repo.count_bookings_for_slot.return_value = 0
    
    expected_booking = {"id": uuid4(), "slot_id": slot_id, "user_id": user_id}
    mock_booking_repo.create.return_value = expected_booking
    
    result = await booking_service.book_slot(slot_id, user_id, booking_time)
    
    mock_user_repo.get_by_id.assert_awaited_once_with(user_id)
    mock_slot_repo.get_by_id.assert_awaited_once_with(slot_id)
    mock_booking_repo.count_bookings_for_slot.assert_awaited_once_with(slot_id)
    mock_booking_repo.create.assert_awaited_once_with({
        "slot_id": slot_id,
        "user_id": user_id,
        "booking_time": booking_time
    })
    assert result == expected_booking

@pytest.mark.asyncio
async def test_book_slot_user_not_found(booking_service, mock_user_repo, mock_slot_repo, mock_booking_repo):
    mock_user_repo.get_by_id.return_value = None
    result = await booking_service.book_slot(uuid4(), uuid4(), date.today())
    assert result is None
    mock_slot_repo.get_by_id.assert_not_awaited()

@pytest.mark.asyncio
async def test_book_slot_slot_not_found(booking_service, mock_user_repo, mock_slot_repo):
    mock_user_repo.get_by_id.return_value = MagicMock()
    mock_slot_repo.get_by_id.return_value = None
    result = await booking_service.book_slot(uuid4(), uuid4(), date.today())
    assert result is None

@pytest.mark.asyncio
async def test_book_slot_slot_inactive(booking_service, mock_user_repo, mock_slot_repo):
    mock_user_repo.get_by_id.return_value = MagicMock()
    mock_slot = MagicMock()
    mock_slot.is_active = False
    mock_slot_repo.get_by_id.return_value = mock_slot
    result = await booking_service.book_slot(uuid4(), uuid4(), date.today())
    assert result is None

@pytest.mark.asyncio
async def test_book_slot_already_booked(booking_service, mock_user_repo, mock_slot_repo, mock_booking_repo):
    mock_user_repo.get_by_id.return_value = MagicMock()
    mock_slot = MagicMock()
    mock_slot.is_active = True
    mock_slot_repo.get_by_id.return_value = mock_slot
    mock_booking_repo.count_bookings_for_slot.return_value = 1  # уже есть бронь
    result = await booking_service.book_slot(uuid4(), uuid4(), date.today())
    assert result is None
    mock_booking_repo.create.assert_not_awaited()

@pytest.mark.asyncio
async def test_delete_booking(booking_service, mock_booking_repo):
    booking_id = uuid4()
    await booking_service.delete_booking(booking_id)
    mock_booking_repo.delete.assert_awaited_once_with(booking_id)

@pytest.mark.asyncio
async def test_delete_booking_repository_error(booking_service, mock_booking_repo):
    booking_id = uuid4()
    mock_booking_repo.delete.side_effect = Exception("Delete failed")
    with pytest.raises(Exception):
        await booking_service.delete_booking(booking_id)

