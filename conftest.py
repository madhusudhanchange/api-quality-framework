import pytest
from utils.api_client import APIClient
from utils.data_loader import TEST_DATA

BASE_URL = "https://jsonplaceholder.typicode.com"

@pytest.fixture(scope="session")
def api_client():
    client = APIClient(base_url=BASE_URL)
    return client

@pytest.fixture(scope="session")
def test_data():
    return TEST_DATA

def pytest_configure(config):
    config._metadata = {
        "Project": "API Quality Framework",
        "Environment": "QA",
        "Base URL": BASE_URL,
        "Tester": "SDET4 Learner",
        "Module": "API Tests"
    }