class TestNegativeCases:

    # --- Invalid IDs ---

    def test_get_nonexistent_user_returns_404(self, api_client):
        response = api_client.get("/users/99999")
        assert response.status_code == 404

    def test_get_nonexistent_post_returns_404(self, api_client):
        response = api_client.get("/posts/99999")
        assert response.status_code == 404

    def test_get_user_with_string_id_returns_404(self, api_client):
        response = api_client.get("/users/abc")
        assert response.status_code == 404

    def test_get_user_with_negative_id_returns_404(self, api_client):
        response = api_client.get("/users/-1")
        assert response.status_code == 404

    # --- Invalid Endpoints ---

    def test_get_invalid_endpoint_returns_404(self, api_client):
        response = api_client.get("/nonexistent")
        assert response.status_code == 404

    def test_get_deeply_nested_invalid_endpoint(self, api_client):
        response = api_client.get("/users/1/orders/999")
        assert response.status_code == 404

    # --- Empty and Malformed Responses ---

    def test_get_nonexistent_user_returns_empty_body(self, api_client):
        response = api_client.get("/users/99999")
        body = response.json()
        assert body == {}

    def test_get_nonexistent_post_returns_empty_body(self, api_client):
        response = api_client.get("/posts/99999")
        body = response.json()
        assert body == {}

    # --- POST Negative Cases ---

    def test_create_post_with_null_title(self, api_client):
        payload = {
            "title": None,
            "body": "Some body",
            "userId": 1
        }
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_with_numeric_title(self, api_client):
        payload = {
            "title": 12345,
            "body": "Numeric title test",
            "userId": 1
        }
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_with_very_long_title(self, api_client):
        payload = {
            "title": "A" * 1000,
            "body": "Long title test",
            "userId": 1
        }
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    def test_create_post_with_special_characters(self, api_client):
        payload = {
            "title": "<script>alert('xss')</script>",
            "body": "XSS attempt in title",
            "userId": 1
        }
        response = api_client.post("/posts", payload=payload)
        assert response.status_code == 201

    # --- DELETE Negative Cases ---

    def test_delete_nonexistent_resource_returns_200(self, api_client):
        response = api_client.delete("/posts/99999")
        assert response.status_code == 200

    # --- Response Structure on Errors ---

    def test_error_response_is_valid_json(self, api_client):
        response = api_client.get("/users/99999")
        try:
            body = response.json()
            assert isinstance(body, dict)
        except Exception:
            assert False, "Error response was not valid JSON"