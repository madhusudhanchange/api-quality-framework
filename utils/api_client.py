import requests
from requests.exceptions import ConnectionError, Timeout, RequestException
from utils.logger import get_logger

logger = get_logger("api_client")

class APIClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.timeout = 10
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })

    def _handle_request(self, method, url, **kwargs):
        try:
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
            logger.info(f"{method} {url} -> {response.status_code}")
            logger.debug(f"BODY {response.text[:200]}")
            return response
        except Timeout:
            logger.error(f"TIMEOUT | {method} {url}")
            raise
        except ConnectionError:
            logger.error(f"CONNECTION ERROR | {method} {url}")
            raise
        except RequestException as e:
            logger.error(f"REQUEST FAILED | {method} {url} | {e}")
            raise

    def get(self, endpoint, params=None):
        url = self.base_url + endpoint
        logger.info(f"GET {url} | params={params}")
        return self._handle_request("GET", url, params=params)

    def post(self, endpoint, payload=None):
        url = self.base_url + endpoint
        logger.info(f"POST {url} | payload={payload}")
        return self._handle_request("POST", url, json=payload)

    def put(self, endpoint, payload=None):
        url = self.base_url + endpoint
        logger.info(f"PUT {url} | payload={payload}")
        return self._handle_request("PUT", url, json=payload)

    def delete(self, endpoint):
        url = self.base_url + endpoint
        logger.info(f"DELETE {url}")
        return self._handle_request("DELETE", url)