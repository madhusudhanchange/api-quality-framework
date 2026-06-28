class TestGetUsers:

    def test_get_all_users_status_code(self, api_client):
        response = api_client.get("/users")
        assert response.status_code == 200

    def test_get_all_users_returns_list(self, api_client):
        response = api_client.get("/users")
        body = response.json()
        assert isinstance(body, list)

    def test_get_all_users_list_is_not_empty(self, api_client):
        response = api_client.get("/users")
        body = response.json()
        assert len(body) > 0

    def test_get_all_users_has_required_fields(self, api_client):
        response = api_client.get("/users")
        body = response.json()
        first_user = body[0]
        assert "id" in first_user
        assert "email" in first_user
        assert "name" in first_user
        assert "username" in first_user

    def test_get_single_user_status_code(self, api_client):
        response = api_client.get("/users/1")
        assert response.status_code == 200

    def test_get_single_user_correct_id(self, api_client):
        response = api_client.get("/users/1")
        body = response.json()
        assert body["id"] == 1

    def test_get_single_user_email_format(self, api_client):
        response = api_client.get("/users/1")
        body = response.json()
        email = body["email"]
        assert "@" in email

    def test_get_user_not_found(self, api_client):
        response = api_client.get("/users/9999")
        assert response.status_code == 404

    def test_get_all_users_total_count(self, api_client):
        response = api_client.get("/users")
        body = response.json()
        assert len(body) >= 10

    def test_get_users_response_time(self, api_client):
        response = api_client.get("/users")
        assert response.elapsed.total_seconds() < 3.0