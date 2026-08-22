from datetime import UTC, datetime, timedelta

from fastapi import status
from httpx import AsyncClient

from app.schemas.rooms import RoomInSchema

room_data = RoomInSchema(
    name="cool room", description="cool room description", seats_count=5
)


class TestRoomRouter:
    async def test_create(self, authorized_client_1: AsyncClient):
        response = await authorized_client_1.post(
            "/api/rooms", json={**room_data.model_dump()}
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json().get("id", None) is not None

    async def test_create_unauth(self, client: AsyncClient):
        response = await client.post("/api/rooms", json={**room_data.model_dump()})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_get_all(self, authorized_client_1: AsyncClient):
        for i in range(1, 4):
            await authorized_client_1.post(
                "/api/rooms",
                json={
                    **room_data.model_dump(),
                    "seats_count": i,
                },
            )

        response_no_filter = await authorized_client_1.get("/api/rooms")
        response_seats_count = await authorized_client_1.get(
            "/api/rooms", params={"seats_count": 2}
        )

        assert response_no_filter.status_code == status.HTTP_200_OK
        assert len(response_no_filter.json()) == 3
        assert response_seats_count.status_code == status.HTTP_200_OK
        assert len(response_seats_count.json()) == 2

    async def test_get_by_id(self, authorized_client_1: AsyncClient):
        response_create = await authorized_client_1.post(
            "/api/rooms", json={**room_data.model_dump()}
        )

        room_id = response_create.json().get("id", None)

        response_get = await authorized_client_1.get(f"/api/rooms/{room_id}")

        assert response_get.status_code == status.HTTP_200_OK
        assert response_get.json().get("name") == room_data.name

    async def test_update(self, authorized_client_1: AsyncClient):
        response_create = await authorized_client_1.post(
            "/api/rooms", json={**room_data.model_dump()}
        )
        room_id = response_create.json().get("id", None)

        room_data.name = "updated name"
        response_update = await authorized_client_1.patch(
            f"/api/rooms/{room_id}", json={**room_data.model_dump()}
        )

        assert response_update.status_code == status.HTTP_200_OK
        assert response_update.json().get("name") == room_data.name

    async def test_update_forbidden(
        self, authorized_client_1: AsyncClient, authorized_client_2: AsyncClient
    ):
        response_create = await authorized_client_1.post(
            "/api/rooms", json={**room_data.model_dump()}
        )
        room_id = response_create.json().get("id", None)

        room_data.name = "updated name"
        response_update = await authorized_client_2.patch(
            f"/api/rooms/{room_id}", json={**room_data.model_dump()}
        )

        assert response_update.status_code == status.HTTP_403_FORBIDDEN

    async def test_delete(self, authorized_client_1: AsyncClient):
        response_create = await authorized_client_1.post(
            "/api/rooms", json={**room_data.model_dump()}
        )
        room_id = response_create.json().get("id", None)

        response_delete = await authorized_client_1.delete(
            f"/api/rooms/{room_id}",
        )

        assert response_delete.status_code == status.HTTP_204_NO_CONTENT

    async def test_get_all_with_datefilter(self, authorized_client_1: AsyncClient):
        room_ids = []
        for i in range(1, 4):
            response_create = await authorized_client_1.post(
                "/api/rooms",
                json={
                    **room_data.model_dump(),
                    "seats_count": i,
                },
            )
            room_id = response_create.json().get("id", None)
            room_ids.append(room_id)

        check_in_time = datetime.now(tz=UTC).isoformat()
        check_out_time = (datetime.now(tz=UTC) + timedelta(days=2)).isoformat()
        booking_data = {
            "room_id": room_ids[0],
            "guests_count": 1,
            "check_in_time": check_in_time,
            "check_out_time": check_out_time,
        }

        res_booking = await authorized_client_1.post("/api/bookings", json=booking_data)
        assert res_booking.status_code == status.HTTP_200_OK

        response = await authorized_client_1.get(
            "/api/rooms",
            params={
                "check_in_time": check_in_time,
                "check_out_time": check_out_time,
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2
