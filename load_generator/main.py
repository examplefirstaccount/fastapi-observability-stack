import logging
import os
import random
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

TARGET_URL = os.getenv("TARGET_URL", "http://app:8000")
SLEEP_TIME = float(os.getenv("SLEEP_TIME", "0.5"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("load-gen")


def send_request(endpoint):
    url = f"{TARGET_URL}{endpoint}"
    try:
        with urlopen(url) as response:
            status = response.getcode()
            logger.info(f"Requested {endpoint} - Status: {status}")
    except HTTPError as e:
        logger.info(f"Requested {endpoint} - Status: {e.code} (Expected for Error test)")
    except URLError as e:
        logger.error(f"Failed to reach {url}: {e.reason}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")


def main():
    logger.info(f"Starting load generator against {TARGET_URL}")

    while True:
        try:
            with urlopen(f"{TARGET_URL}/healthz") as response:
                if response.getcode() == 200:
                    logger.info("Target service is healthy! Starting traffic generation...")
                    break
        except Exception:
            logger.warning("Target service not ready, waiting 5s...")
            time.sleep(5)

    while True:
        # 70% Normal traffic
        # 20% Slow requests (Latency)
        # 10% Errors (Error Rate)

        chance = random.random()

        if chance < 0.7:
            send_request("/")
        elif chance < 0.9:
            send_request("/slow")
        else:
            send_request("/error")

        time.sleep(SLEEP_TIME)

if __name__ == "__main__":
    main()
