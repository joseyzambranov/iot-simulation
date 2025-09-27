#!/usr/bin/env python3
"""
API Client for IoT Security Backend
Provides easy-to-use methods for interacting with the backend API
"""

import json
import requests
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class IoTSecurityApiClient:
    """Client for IoT Security Backend API"""

    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()

        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'IoT-Security-Client/1.0'
        })

        if api_key:
            self.session.headers.update({'X-API-Key': api_key})

    def set_api_key(self, api_key: str):
        """Set API key for authenticated requests"""
        self.api_key = api_key
        self.session.headers.update({'X-API-Key': api_key})

    def send_heartbeat(self, metadata: Optional[Dict] = None) -> bool:
        """Send device heartbeat"""
        try:
            url = f"{self.base_url}/api/devices/events/heartbeat"
            response = self.session.post(url, json=metadata or {}, timeout=10)

            if response.status_code == 200:
                logger.debug("Heartbeat sent successfully")
                return True
            else:
                logger.error(f"Heartbeat failed: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Heartbeat error: {str(e)}")
            return False

    def send_access_event(self, event_type: str, event_data: Dict,
                         access_result: str = "GRANTED") -> bool:
        """Send access event"""
        try:
            url = f"{self.base_url}/api/devices/events/access"

            payload = {
                'eventType': event_type,
                'eventData': json.dumps(event_data),
                'accessResult': access_result
            }

            response = self.session.post(url, json=payload, timeout=10)

            if response.status_code == 201:
                logger.info(f"Event sent: {event_type} -> {access_result}")
                return True
            else:
                logger.error(f"Event failed: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Event error: {str(e)}")
            return False

    def get_device_statistics(self) -> Optional[Dict]:
        """Get device statistics (requires authentication)"""
        try:
            url = f"{self.base_url}/api/devices/statistics"
            response = self.session.get(url, timeout=10)

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Statistics failed: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"Statistics error: {str(e)}")
            return None

    def get_alerts(self, status: Optional[str] = None) -> Optional[List[Dict]]:
        """Get alerts (requires authentication)"""
        try:
            url = f"{self.base_url}/api/alerts"
            params = {}
            if status:
                params['status'] = status

            response = self.session.get(url, params=params, timeout=10)

            if response.status_code == 200:
                return response.json().get('content', [])
            else:
                logger.error(f"Alerts failed: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"Alerts error: {str(e)}")
            return None

    def test_connection(self) -> bool:
        """Test connection to backend"""
        try:
            url = f"{self.base_url}/actuator/health"
            response = self.session.get(url, timeout=5)

            if response.status_code == 200:
                health_data = response.json()
                status = health_data.get('status', 'unknown')
                logger.info(f"Backend health: {status}")
                return status == 'UP'
            else:
                logger.error(f"Health check failed: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Connection test error: {str(e)}")
            return False

    def authenticate_user(self, username: str, password: str) -> Optional[str]:
        """Authenticate user and get JWT token"""
        try:
            url = f"{self.base_url}/api/auth/login"
            payload = {
                'username': username,
                'password': password
            }

            response = self.session.post(url, json=payload, timeout=10)

            if response.status_code == 200:
                token_data = response.json()
                jwt_token = token_data.get('token')

                if jwt_token:
                    # Set JWT token for future requests
                    self.session.headers.update({'Authorization': f'Bearer {jwt_token}'})
                    logger.info("User authenticated successfully")
                    return jwt_token

            logger.error(f"Authentication failed: {response.status_code}")
            return None

        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return None


def main():
    """Test the API client"""
    import argparse

    parser = argparse.ArgumentParser(description='Test IoT Security API Client')
    parser.add_argument('--url', default='http://localhost:8443', help='Backend URL')
    parser.add_argument('--api-key', help='Device API key')
    parser.add_argument('--test', choices=['heartbeat', 'event', 'stats', 'connection'],
                       default='connection', help='Test to run')

    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(level=logging.INFO)

    client = IoTSecurityApiClient(args.url, args.api_key)

    if args.test == 'connection':
        result = client.test_connection()
        print(f"Connection test: {'PASS' if result else 'FAIL'}")

    elif args.test == 'heartbeat':
        if not args.api_key:
            print("API key required for heartbeat test")
            return

        metadata = {
            'test': True,
            'device_type': 'test_device'
        }
        result = client.send_heartbeat(metadata)
        print(f"Heartbeat test: {'PASS' if result else 'FAIL'}")

    elif args.test == 'event':
        if not args.api_key:
            print("API key required for event test")
            return

        event_data = {
            'test': True,
            'card_id': '12345',
            'action': 'test_entry'
        }
        result = client.send_access_event('ENTRY_ATTEMPT', event_data)
        print(f"Event test: {'PASS' if result else 'FAIL'}")

    elif args.test == 'stats':
        stats = client.get_device_statistics()
        if stats:
            print("Device Statistics:")
            print(json.dumps(stats, indent=2))
        else:
            print("Statistics test: FAIL")


if __name__ == '__main__':
    main()