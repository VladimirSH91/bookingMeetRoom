import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import date, time, datetime
from uuid import uuid4

from app.service.slot import SlotService


@pytest.fixture
def mock_room():
    room = MagicMock()
    room.name = "Конференц-зал А"
    return room


@pytest.fixture
def mock_user():
    user = MagicMock()
    user.username = "test_user"
    user.id = uuid4()
    return user


@pytest.fixture
def mock_booking(mock_user):
    booking = MagicMock()
    booking.id = uuid4()
    booking.user_id = mock_user.id
    booking.user = mock_user
    booking.booking_time = datetime(2025, 6, 15, 10, 0, 0)
    return booking


@pytest.fixture
def mock_slot(mock_room):
    slot = MagicMock()
    slot.id = uuid4()
    slot.room = mock_room
    slot.day = date(2025, 6, 15)
    slot.start_time = time(9, 0)
    slot.end_time = time(10, 0)
    slot.is_active = True
    slot.bookings = []
    return slot


@pytest.fixture
def slot_repo_mock():
    return AsyncMock()


@pytest.fixture
def room_repo_mock():
    return AsyncMock()


@pytest.fixture
def slot_service(slot_repo_mock, room_repo_mock):
    service = SlotService(slot_repository=slot_repo_mock, room_repository=room_repo_mock)
    service.slot_repo = slot_repo_mock
    return service


@pytest.mark.asyncio
async def test_get_slots_with_booking_info_empty(slot_service, slot_repo_mock):
    slot_repo_mock.get_all_slots_with_bookings.return_value = []
    result = await slot_service.get_slots_with_booking_info()
    assert result == {}
    slot_repo_mock.get_all_slots_with_bookings.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_slots_with_booking_info_one_slot_no_bookings(slot_service, slot_repo_mock, mock_slot):
    slot_repo_mock.get_all_slots_with_bookings.return_value = [mock_slot]
    result = await slot_service.get_slots_with_booking_info()
    room_name = mock_slot.room.name
    assert room_name in result
    assert len(result[room_name]) == 1
    slot_info = result[room_name][0]
    assert slot_info['slot_id'] == str(mock_slot.id)
    assert slot_info['date'] == mock_slot.day.isoformat()
    assert slot_info['start_time'] == mock_slot.start_time.isoformat()
    assert slot_info['end_time'] == mock_slot.end_time.isoformat()
    assert slot_info['is_active'] == mock_slot.is_active
    assert slot_info['bookings'] == []


@pytest.mark.asyncio
async def test_get_slots_with_booking_info_one_slot_with_bookings(slot_service, slot_repo_mock, mock_slot, mock_booking):
    mock_slot.bookings = [mock_booking]
    slot_repo_mock.get_all_slots_with_bookings.return_value = [mock_slot]
    result = await slot_service.get_slots_with_booking_info()
    room_name = mock_slot.room.name
    slot_info = result[room_name][0]
    bookings = slot_info['bookings']
    assert len(bookings) == 1
    booking_info = bookings[0]
    assert booking_info['booking_id'] == str(mock_booking.id)
    assert booking_info['user_id'] == str(mock_booking.user_id)
    assert booking_info['user_name'] == mock_booking.user.username
    assert booking_info['booking_date'] == mock_booking.booking_time.isoformat()


@pytest.mark.asyncio
async def test_get_slots_with_booking_info_multiple_slots_same_room(slot_service, slot_repo_mock, mock_room, mock_slot):
    slot2 = MagicMock()
    slot2.id = uuid4()
    slot2.room = mock_room
    slot2.day = date(2025, 6, 16)
    slot2.start_time = time(11, 0)
    slot2.end_time = time(12, 0)
    slot2.is_active = True
    slot2.bookings = []
    slot_repo_mock.get_all_slots_with_bookings.return_value = [mock_slot, slot2]
    result = await slot_service.get_slots_with_booking_info()
    room_name = mock_room.name
    assert room_name in result
    assert len(result[room_name]) == 2
    assert result[room_name][0]['slot_id'] == str(mock_slot.id)
    assert result[room_name][1]['slot_id'] == str(slot2.id)


@pytest.mark.asyncio
async def test_get_slots_with_booking_info_different_rooms(slot_service, slot_repo_mock, mock_room, mock_slot):
    another_room = MagicMock()
    another_room.name = "Переговорная Б"
    slot2 = MagicMock()
    slot2.id = uuid4()
    slot2.room = another_room
    slot2.day = date(2025, 6, 16)
    slot2.start_time = time(10, 0)
    slot2.end_time = time(11, 0)
    slot2.is_active = True
    slot2.bookings = []
    slot_repo_mock.get_all_slots_with_bookings.return_value = [mock_slot, slot2]
    result = await slot_service.get_slots_with_booking_info()
    assert mock_room.name in result
    assert another_room.name in result
    assert len(result[mock_room.name]) == 1
    assert len(result[another_room.name]) == 1
    assert result[mock_room.name][0]['slot_id'] == str(mock_slot.id)
    assert result[another_room.name][0]['slot_id'] == str(slot2.id)


@pytest.mark.asyncio
async def test_get_slots_with_booking_info_multiple_bookings(slot_service, slot_repo_mock, mock_slot, mock_user):
    booking1 = MagicMock()
    booking1.id = uuid4()
    booking1.user_id = mock_user.id
    booking1.user = mock_user
    booking1.booking_time = datetime(2025, 6, 15, 9, 30)
    user2 = MagicMock()
    user2.username = "another_user"
    user2.id = uuid4()
    booking2 = MagicMock()
    booking2.id = uuid4()
    booking2.user_id = user2.id
    booking2.user = user2
    booking2.booking_time = datetime(2025, 6, 15, 9, 45)
    mock_slot.bookings = [booking1, booking2]
    slot_repo_mock.get_all_slots_with_bookings.return_value = [mock_slot]
    result = await slot_service.get_slots_with_booking_info()
    bookings = result[mock_slot.room.name][0]['bookings']
    assert len(bookings) == 2
    assert bookings[0]['booking_id'] == str(booking1.id)
    assert bookings[0]['user_name'] == mock_user.username
    assert bookings[1]['booking_id'] == str(booking2.id)
    assert bookings[1]['user_name'] == user2.username
    