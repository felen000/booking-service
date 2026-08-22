import asyncio
from datetime import UTC, datetime, timedelta

from fastapi import status
from httpx import AsyncClient
from pytest import fixture

from app.schemas.rooms import RoomInSchema
from app.tests.conftest import BaseModel, test_engine


@fixture
async def room_id(get_authorized_client) -> int:
    client = await get_authorized_client("user12@mail.ru", "pass")

    room_data = RoomInSchema(name="room", description="cool room", seats_count=3)

    response = await client.post("/api/rooms", json=room_data.model_dump())
    return response.json().get("id")


@fixture
async def room_id_race(get_authorized_race_client) -> int:
    client = await get_authorized_race_client("user12@mail.ru", "pass")

    room_data = RoomInSchema(name="room", description="cool room", seats_count=3)

    response = await client.post("/api/rooms", json=room_data.model_dump())
    return response.json().get("id")


def get_booking_data(room_id: int) -> dict:
    return {
        'room_id':room_id,
        'guests_count':2,
        'check_in_time':datetime.now(tz=UTC).isoformat(),
        'check_out_time':(datetime.now(tz=UTC) + timedelta(days=2)).isoformat(),
    }


class TestBookingRouter:
    async def test_create_booking(self, room_id: int, get_authorized_client):
        booking_data = get_booking_data(room_id)
        client = await get_authorized_client("user1@mail.ru", "pass")

        response = await client.post("/api/bookings", json=booking_data)

        assert response.status_code == status.HTTP_200_OK

    async def test_create_booking_overlaps(self, room_id: int, get_authorized_client):
        booking_data = get_booking_data(room_id)
        client = await get_authorized_client("user1@mail.ru", "pass")
        client2 = await get_authorized_client("user2@mail.ru", "pass")
        await client.post("/api/bookings", json=booking_data)
        booking_data["check_in_time"] = (datetime.now(tz=UTC) + timedelta(days=1)).isoformat()
        booking_data["check_out_time"] = (
            datetime.now(tz=UTC) + timedelta(days=3)
        ).isoformat()

        response = await client2.post("/api/bookings", json=booking_data)

        assert response.status_code == status.HTTP_409_CONFLICT

    async def test_create_booking_unauth(self, room_id: int, client: AsyncClient):
        booking_data = get_booking_data(room_id)
        response = await client.post("/api/bookings", json=booking_data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_create_booking_race(
        self, room_id_race: int, get_authorized_race_client
    ):
        booking_data = get_booking_data(room_id_race)
        client1 = await get_authorized_race_client("userr@mail.ru", "passs")
        client2 = await get_authorized_race_client("userr2@mail.ru", "passs")

        results = await asyncio.gather(
            client1.post("/api/bookings", json=booking_data),
            client2.post("/api/bookings", json=booking_data),
        )
        codes = [r.status_code for r in results]

        assert sorted(codes) == [status.HTTP_200_OK, status.HTTP_409_CONFLICT]

        async with test_engine.begin() as conn:
            await conn.run_sync(BaseModel.metadata.drop_all)
            await conn.run_sync(BaseModel.metadata.create_all)

    async def test_delete_booking(self, room_id: int, authorized_client_2: AsyncClient):
        booking_data = get_booking_data(room_id)
        response_create = await authorized_client_2.post(
            "/api/bookings", json=booking_data
        )
        booking_id = response_create.json().get("id")

        response_delete = await authorized_client_2.delete(
            f"/api/bookings/{booking_id}"
        )

        assert response_delete.status_code == status.HTTP_204_NO_CONTENT

    async def test_delete_forbidden(
        self,
        room_id: int,
        authorized_client_1: AsyncClient,
        authorized_client_2: AsyncClient,
    ):
        booking_data = get_booking_data(room_id)
        response_create = await authorized_client_2.post(
            "/api/bookings", json=booking_data
        )
        booking_id = response_create.json().get("id")

        response_delete = await authorized_client_1.delete(
            f"/api/bookings/{booking_id}"
        )

        assert response_delete.status_code == status.HTTP_403_FORBIDDEN
