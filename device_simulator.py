#!/usr/bin/env python3
"""
IoT Security Hackathon - Device Simulator
Simulates various IoT devices sending events to the backend system
"""

import json
import time
import random
import logging
import argparse
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests
from cryptography.fernet import Fernet
import schedule
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IoTDevice:
    """Base class for IoT devices"""

    def __init__(self, device_id: str, device_name: str, device_type: str,
                 api_key: str, location: str, backend_url: str):
        self.device_id = device_id
        self.device_name = device_name
        self.device_type = device_type
        self.api_key = api_key
        self.location = location
        self.backend_url = backend_url.rstrip('/')
        self.is_online = False
        self.last_heartbeat = None

    def get_headers(self) -> Dict[str, str]:
        """Get HTTP headers for API requests"""
        return {
            'Content-Type': 'application/json',
            'X-API-Key': self.api_key,
            'User-Agent': f'IoT-Device/{self.device_type}/1.0'
        }

    def send_heartbeat(self) -> bool:
        """Send heartbeat to backend"""
        try:
            url = f"{self.backend_url}/api/devices/events/heartbeat"

            metadata = {
                'device_id': self.device_id,
                'device_name': self.device_name,
                'device_type': self.device_type,
                'location': self.location,
                'status': 'online',
                'timestamp': datetime.now().isoformat()
            }

            response = requests.post(
                url,
                headers=self.get_headers(),
                json=metadata,
                timeout=10
            )

            if response.status_code == 200:
                self.is_online = True
                self.last_heartbeat = datetime.now()
                logger.debug(f"{self.device_name}: Heartbeat sent successfully")
                return True
            else:
                logger.error(f"{self.device_name}: Heartbeat failed - {response.status_code}: {response.text}")
                return False

        except Exception as e:
            logger.error(f"{self.device_name}: Heartbeat error - {str(e)}")
            return False

    def send_access_event(self, event_type: str, event_data: Dict,
                         access_result: str = "GRANTED") -> bool:
        """Send access event to backend"""
        try:
            url = f"{self.backend_url}/api/devices/events/access"

            payload = {
                'eventType': event_type,
                'eventData': json.dumps(event_data),
                'accessResult': access_result,
                'userAgent': f'IoT-Device/{self.device_type}/1.0'
            }

            response = requests.post(
                url,
                headers=self.get_headers(),
                json=payload,
                timeout=10
            )

            if response.status_code == 201:
                logger.info(f"{self.device_name}: Event sent - {event_type} -> {access_result}")
                return True
            else:
                logger.error(f"{self.device_name}: Event failed - {response.status_code}: {response.text}")
                return False

        except Exception as e:
            logger.error(f"{self.device_name}: Event error - {str(e)}")
            return False


class AccessControlDevice(IoTDevice):
    """Access Control Device (doors, gates, etc.)"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Get authorized cards from environment variable
        authorized_cards_env = os.getenv('IOT_AUTHORIZED_CARDS', '12345,54321,11111,22222,33333')
        self.authorized_cards = [card.strip() for card in authorized_cards_env.split(',')]

        # Get unauthorized cards from environment variable
        unauthorized_cards_env = os.getenv('IOT_UNAUTHORIZED_CARDS', '99999,99998,99997,00000')
        self.unauthorized_cards = [card.strip() for card in unauthorized_cards_env.split(',')]

    def simulate_entry_attempt(self, card_id: Optional[str] = None) -> bool:
        """Simulate an entry attempt"""
        if card_id is None:
            # 85% chance of authorized card, 15% unauthorized
            if random.random() < 0.85:
                card_id = random.choice(self.authorized_cards)
            else:
                card_id = random.choice(self.unauthorized_cards)

        event_data = {
            'card_id': card_id,
            'action': 'entry',
            'timestamp': datetime.now().isoformat(),
            'reader_id': self.device_id
        }

        access_result = "GRANTED" if card_id in self.authorized_cards else "DENIED"

        return self.send_access_event("ENTRY_ATTEMPT", event_data, access_result)

    def simulate_exit_attempt(self, card_id: Optional[str] = None) -> bool:
        """Simulate an exit attempt"""
        if card_id is None:
            card_id = random.choice(self.authorized_cards)  # Exits usually authorized

        event_data = {
            'card_id': card_id,
            'action': 'exit',
            'timestamp': datetime.now().isoformat(),
            'reader_id': self.device_id
        }

        return self.send_access_event("EXIT_ATTEMPT", event_data, "GRANTED")








class MaliciousDevice(IoTDevice):
    """Simulates malicious device behavior"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.attack_patterns = [
            'brute_force_cards',
            'rapid_requests',
            'invalid_data',
            'unauthorized_registration'
        ]

    def simulate_attack(self) -> bool:
        """Simulate various attack patterns"""
        attack_type = random.choice(self.attack_patterns)

        if attack_type == 'brute_force_cards':
            return self.brute_force_cards()
        elif attack_type == 'rapid_requests':
            return self.rapid_requests()
        elif attack_type == 'invalid_data':
            return self.send_invalid_data()
        elif attack_type == 'unauthorized_registration':
            return self.unauthorized_registration()

    def brute_force_cards(self) -> bool:
        """Simulate brute force card attack"""
        for i in range(random.randint(5, 15)):
            fake_card = f"{random.randint(10000, 99999)}"
            event_data = {
                'card_id': fake_card,
                'action': 'entry',
                'timestamp': datetime.now().isoformat(),
                'attack_type': 'brute_force'
            }

            self.send_access_event("ENTRY_ATTEMPT", event_data, "DENIED")
            time.sleep(0.1)  # Small delay between attempts

        return True

    def rapid_requests(self) -> bool:
        """Simulate rapid request attack"""
        for i in range(20):
            event_data = {
                'request_id': i,
                'timestamp': datetime.now().isoformat(),
                'attack_type': 'dos'
            }

            self.send_access_event("AUTHENTICATION_REQUEST", event_data, "ERROR")
            time.sleep(0.05)  # Very rapid requests

        return True

    def send_invalid_data(self) -> bool:
        """Send malformed/invalid data"""
        event_data = {
            'malformed_field': "'; DROP TABLE users; --",
            'timestamp': datetime.now().isoformat(),
            'attack_type': 'injection'
        }

        return self.send_access_event("CONFIGURATION_CHANGE", event_data, "ERROR")

    def unauthorized_registration(self) -> bool:
        """Attempt unauthorized device registration"""
        event_data = {
            'device_id': f"malicious_{random.randint(1000, 9999)}",
            'registration_attempt': True,
            'timestamp': datetime.now().isoformat(),
            'attack_type': 'unauthorized_registration'
        }

        return self.send_access_event("AUTHENTICATION_REQUEST", event_data, "DENIED")


class DeviceSimulator:
    """Main device simulator orchestrator"""

    def __init__(self, config_file: str):
        self.devices: List[IoTDevice] = []
        self.load_config(config_file)

    def load_config(self, config_file: str):
        """Load device configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                config_content = f.read()

            # Replace environment variables in config
            config_content = self.replace_env_vars(config_content)
            config = json.loads(config_content)

            # Get backend URL from environment variable or config file
            backend_url = os.getenv('IOT_BACKEND_URL', config.get('backend_url', 'http://localhost:8443'))

            for device_config in config.get('devices', []):
                device_type = device_config['type']

                if device_type == 'ACCESS_CONTROL':
                    device = AccessControlDevice(
                        device_config['id'],
                        device_config['name'],
                        device_type,
                        device_config['api_key'],
                        device_config['location'],
                        backend_url
                    )
                elif device_type == 'MALICIOUS':
                    device = MaliciousDevice(
                        device_config['id'],
                        device_config['name'],
                        device_type,
                        device_config['api_key'],
                        device_config['location'],
                        backend_url
                    )
                else:
                    continue

                self.devices.append(device)
                logger.info(f"Loaded device: {device.device_name} ({device_type})")

        except Exception as e:
            logger.error(f"Error loading config: {str(e)}")
            raise

    def replace_env_vars(self, content: str) -> str:
        """Replace ${VAR_NAME} placeholders with environment variables"""
        import re

        def replace_var(match):
            var_name = match.group(1)
            return os.getenv(var_name, match.group(0))

        return re.sub(r'\$\{([^}]+)\}', replace_var, content)

    def start_simulation(self, duration_minutes: int = 60):
        """Start the device simulation"""
        logger.info(f"Starting simulation for {duration_minutes} minutes with {len(self.devices)} devices")

        # Schedule heartbeats every 30 seconds
        schedule.every(30).seconds.do(self.send_all_heartbeats)

        # Schedule device activities
        schedule.every(2).to(5).seconds.do(self.simulate_access_control_activity)
        schedule.every(30).to(60).seconds.do(self.simulate_malicious_activity)

        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=duration_minutes)

        logger.info(f"Simulation will run until {end_time}")

        try:
            while datetime.now() < end_time:
                schedule.run_pending()
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("Simulation interrupted by user")

        logger.info("Simulation completed")

    def send_all_heartbeats(self):
        """Send heartbeats for all devices"""
        for device in self.devices:
            if isinstance(device, MaliciousDevice):
                continue  # Malicious devices don't send heartbeats
            device.send_heartbeat()

    def simulate_access_control_activity(self):
        """Simulate access control device activity"""
        access_devices = [d for d in self.devices if isinstance(d, AccessControlDevice)]

        if access_devices:
            device = random.choice(access_devices)

            # 80% entry, 20% exit
            if random.random() < 0.8:
                device.simulate_entry_attempt()
            else:
                device.simulate_exit_attempt()


    def simulate_malicious_activity(self):
        """Simulate malicious device activity"""
        malicious_devices = [d for d in self.devices if isinstance(d, MaliciousDevice)]

        if malicious_devices:
            device = random.choice(malicious_devices)
            device.simulate_attack()


def main():
    # Load environment variables from .env file
    load_dotenv()

    parser = argparse.ArgumentParser(description='IoT Device Simulator for Security Hackathon')
    parser.add_argument('--config', '-c', default='config.json', help='Configuration file path')
    parser.add_argument('--duration', '-d', type=int, default=60, help='Simulation duration in minutes')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    try:
        simulator = DeviceSimulator(args.config)
        simulator.start_simulation(args.duration)

    except Exception as e:
        logger.error(f"Simulation failed: {str(e)}")
        return 1

    return 0


if __name__ == '__main__':
    exit(main())