#!/usr/bin/env python3
"""
Cisco Webex Control Hub API Integration for Splunk
FedRAMP-compliant data collection from Webex Government Cloud
"""

import os
import sys
import json
import time
import logging
import requests
from datetime import datetime, timedelta

class WebexAPICollector:
    def __init__(self):
        self.logger = self._setup_logging()
        self.session_key = self._get_session_key()
        self.credentials = self._get_credentials()
        
        # FedRAMP Webex endpoints
        self.api_base = "https://webexapis-usgov.webex.com"  # Government cloud
        self.control_hub_base = "https://admin-usgov.webex.com"
        
    def _setup_logging(self):
        """Setup logging for the script"""
        logger = logging.getLogger('webex_api')
        logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler(sys.stderr)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _get_session_key(self):
        """Get Splunk session key"""
        try:
            return sys.stdin.readline().strip()
        except:
            self.logger.error("Failed to get session key")
            return None
    
    def _get_credentials(self):
        """Retrieve stored credentials from environment"""
        try:
            access_token = os.getenv("WEBEX_ACCESS_TOKEN", "default_token")
            client_id = os.getenv("WEBEX_CLIENT_ID", "default_client_id")
            client_secret = os.getenv("WEBEX_CLIENT_SECRET", "default_secret")
            
            return {
                'access_token': access_token,
                'client_id': client_id,
                'client_secret': client_secret
            }
        except Exception as e:
            self.logger.error(f"Failed to retrieve credentials: {e}")
            return None
    
    def _make_api_request(self, endpoint, params=None):
        """Make authenticated API request to Webex"""
        if not self.credentials:
            self.logger.error("No credentials available")
            return None
        
        headers = {
            'Authorization': f'Bearer {self.credentials["access_token"]}',
            'Content-Type': 'application/json'
        }
        
        url = f"{self.api_base}{endpoint}"
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            # Handle rate limiting
            if response.status_code == 429:
                retry_after = int(response.headers.get('Retry-After', 60))
                self.logger.warning(f"Rate limited. Waiting {retry_after} seconds")
                time.sleep(retry_after)
                response = requests.get(url, headers=headers, params=params, timeout=30)
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            return None
    
    def collect_device_health(self):
        """Collect device health information from Control Hub"""
        params = {
            'max': 100,
            'connectionStatus': 'connected'
        }
        
        data = self._make_api_request('/v1/devices', params)
        
        if not data:
            return []
        
        devices = []
        
        for device in data.get('items', []):
            device_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'webex',
                'device_id': device.get('id'),
                'device_name': device.get('displayName'),
                'device_type': device.get('type'),
                'device_model': device.get('model'),
                'connection_status': device.get('connectionStatus'),
                'workspace_id': device.get('workspaceId'),
                'environment': 'fedramp_moderate',
                'fedramp_authorized': 'true',
                'data_type': 'device_health'
            }
            
            # Add health metrics if available
            if 'health' in device:
                health = device['health']
                device_data.update({
                    'cpu_usage': health.get('cpuUsage', 0),
                    'memory_usage': health.get('memoryUsage', 0),
                    'temperature': health.get('temperature', 0),
                    'uptime': health.get('uptime', 0)
                })
            
            devices.append(device_data)
        
        return devices
    
    def collect_meeting_metrics(self):
        """Collect meeting quality and performance metrics"""
        # Get meetings from the last 15 minutes
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=15)
        
        params = {
            'from': start_time.isoformat() + 'Z',
            'to': end_time.isoformat() + 'Z',
            'max': 100
        }
        
        data = self._make_api_request('/v1/meetings', params)
        
        if not data:
            return []
        
        meetings = []
        
        for meeting in data.get('items', []):
            meeting_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'webex',
                'meeting_id': meeting.get('id'),
                'meeting_number': meeting.get('meetingNumber'),
                'title': meeting.get('title'),
                'start_time': meeting.get('start'),
                'end_time': meeting.get('end'),
                'duration': meeting.get('duration', 0),
                'host_email': meeting.get('hostEmail'),
                'participant_count': meeting.get('participantCount', 0),
                'environment': 'fedramp_moderate',
                'fedramp_authorized': 'true',
                'data_type': 'meeting_metrics'
            }
            
            # Add quality metrics if available
            if 'quality' in meeting:
                quality = meeting['quality']
                meeting_data.update({
                    'audio_quality_score': quality.get('audioQuality', 0),
                    'video_quality_score': quality.get('videoQuality', 0),
                    'meeting_join_time': quality.get('joinTime', 0),
                    'connection_stability': quality.get('connectionStability', 0)
                })
            
            meetings.append(meeting_data)
        
        return meetings
    
    def collect_calling_analytics(self):
        """Collect Webex Calling performance data"""
        params = {
            'max': 100,
            'from': (datetime.utcnow() - timedelta(minutes=15)).isoformat() + 'Z'
        }
        
        data = self._make_api_request('/v1/telephony/calls/history', params)
        
        if not data:
            return []
        
        calls = []
        
        for call in data.get('items', []):
            call_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'webex',
                'call_id': call.get('id'),
                'call_type': call.get('callType'),
                'direction': call.get('direction'),
                'start_time': call.get('startTime'),
                'answer_time': call.get('answerTime'),
                'end_time': call.get('releaseTime'),
                'duration': call.get('duration', 0),
                'calling_number': call.get('callingPartyNumber'),
                'called_number': call.get('calledPartyNumber'),
                'release_reason': call.get('releaseReason'),
                'environment': 'fedramp_moderate',
                'fedramp_authorized': 'true',
                'data_type': 'calling_analytics'
            }
            
            calls.append(call_data)
        
        return calls
    
    def run(self):
        """Main execution function"""
        try:
            self.logger.info("Starting Webex API data collection")
            
            # Collect device health
            devices = self.collect_device_health()
            
            # Collect meeting metrics
            meetings = self.collect_meeting_metrics()
            
            # Collect calling analytics
            calls = self.collect_calling_analytics()
            
            # Output data to Splunk
            all_data = devices + meetings + calls
            
            for item in all_data:
                print(json.dumps(item))
            
            self.logger.info(f"Successfully collected {len(all_data)} records")
            
        except Exception as e:
            self.logger.error(f"Error in main execution: {e}")
            
            # Output error event
            error_event = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'webex',
                'log_level': 'ERROR',
                'error_message': str(e),
                'error_code': 'API_COLLECTION_FAILED',
                'environment': 'fedramp_moderate',
                'fedramp_authorized': 'true'
            }
            print(json.dumps(error_event))

if __name__ == "__main__":
    collector = WebexAPICollector()
    collector.run()
