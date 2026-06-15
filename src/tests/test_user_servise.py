import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from app.service.user import UserService
from app.auth import verify_token
from app.schemes import UserRequest

@pytest.fixture
def mock_user_repo():
    repo = AsyncMock()
    repo.create = AsyncMock()
    repo.get_by_username = AsyncMock()
    return repo


@pytest.fixture
def user_service(mock_user_repo):
    return UserService(user_repository=mock_user_repo)


@pytest.mark.asyncio
async def test_create_user_success(user_service, mock_user_repo):
    user_data = UserRequest(
        username="testuser",
        password="plain_password",
    )
    expected_user_dict = user_data.model_dump()
    expected_user_dict.pop("password")
    expected_user_dict["hashed_password"] = "hashed_password_mock"

    mock_hashed = "hashed_password_mock"
    mock_user = MagicMock()
    mock_user_repo.create.return_value = mock_user

    with patch("app.service.user.get_password_hash", return_value=mock_hashed) as mock_hash:
        result = await user_service.create_user(user_data)

    mock_hash.assert_called_once_with("plain_password")
    call_args = mock_user_repo.create.call_args[0][0]
    assert call_args["username"] == "testuser"
    assert call_args["hashed_password"] == mock_hashed
    assert "password" not in call_args
    mock_user_repo.create.assert_awaited_once()
    assert result == mock_user


@pytest.mark.asyncio
async def test_authorization_user_success(user_service, mock_user_repo):
    user_mock = MagicMock()
    user_mock.hashed_password = "hashed_pwd"
    mock_user_repo.get_by_username.return_value = user_mock

    result = await user_service.authorization_user("testuser", "any_password")

    mock_user_repo.get_by_username.assert_awaited_once_with("testuser")
    assert result == user_mock


@pytest.mark.asyncio
async def test_authorization_user_not_found(user_service, mock_user_repo):
    mock_user_repo.get_by_username.return_value = None

    result = await user_service.authorization_user("unknown", "pass")
    assert result is None


@pytest.mark.asyncio
async def test_authorization_user_no_hashed_password(user_service, mock_user_repo):
    user_mock = MagicMock()
    user_mock.hashed_password = None
    mock_user_repo.get_by_username.return_value = user_mock

    result = await user_service.authorization_user("testuser", "pass")
    assert result is None


@pytest.mark.asyncio
async def test_get_current_user_success(user_service, mock_user_repo):
    token = "valid_token"
    username = "testuser"
    user_mock = MagicMock()

    mock_user_repo.get_by_username.return_value = user_mock

    with patch("app.service.user.verify_token") as mock_verify:
        mock_verify.return_value = {"sub": username}
        result = await user_service.get_current_user(token)

    mock_verify.assert_called_once_with(token)
    mock_user_repo.get_by_username.assert_awaited_once_with(username)
    assert result == user_mock


@pytest.mark.asyncio
async def test_get_current_user_invalid_token(user_service, mock_user_repo):
    with patch("app.service.user.verify_token") as mock_verify:
        mock_verify.return_value = None
        result = await user_service.get_current_user("invalid_token")

    assert result is None
    mock_user_repo.get_by_username.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_no_username_in_payload(user_service, mock_user_repo):
    with patch("app.service.user.verify_token") as mock_verify:
        mock_verify.return_value = {"other": "data"}
        result = await user_service.get_current_user("token")

    assert result is None
    mock_user_repo.get_by_username.assert_not_awaited()
