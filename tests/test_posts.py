class TestCreatePost:

    def test_create_post_status_code(self, api_client, test_data):
        payload = test_data["posts"]["valid_payload"]
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_returns_id(self, api_client, test_data):
        payload = test_data["posts"]["valid_payload"]
        response = api_client.post("/posts", payload=payload)
        body = response.json()
        assert "id" in body

    def test_create_post_response_reflects_payload(self, api_client, test_data):
        payload = test_data["posts"]["valid_payload"]
        response = api_client.post("/posts", payload=payload)
        body = response.json()
        assert body["title"] == payload["title"]
        assert body["body"] == payload["body"]
        assert body["userId"] == payload["userId"]

    def test_create_post_response_time(self, api_client, test_data):
        payload = test_data["posts"]["valid_payload"]
        max_time = test_data["performance"]["max_response_time_seconds"]
        response = api_client.post("/posts", payload=payload)
        assert response.elapsed.total_seconds() < max_time

    def test_create_post_with_empty_title(self, api_client, test_data):
        payload = test_data["posts"]["empty_title_payload"]
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_missing_userid(self, api_client, test_data):
        payload = test_data["posts"]["missing_userid_payload"]
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_empty_payload(self, api_client, test_data):
        payload = test_data["posts"]["empty_payload"]
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_id_is_integer(self, api_client, test_data):
        payload = test_data["posts"]["valid_payload"]
        response = api_client.post("/posts", payload=payload)
        body = response.json()
        assert isinstance(body["id"], int)

    def test_create_post_content_type_header(self, api_client, test_data):
        payload = test_data["posts"]["valid_payload"]
        response = api_client.post("/posts", payload=payload)
        assert "application/json" in response.headers["Content-Type"]