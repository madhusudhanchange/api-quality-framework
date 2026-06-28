import json
import os

def load_test_data():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "test_data.json")
    with open(data_path, "r") as f:
        return json.load(f)

TEST_DATA = load_test_data()