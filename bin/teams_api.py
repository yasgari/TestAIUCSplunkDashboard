#!/usr/bin/env python3
"""
Microsoft Teams Call Quality API Integration for Splunk
FedRAMP-compliant data collection from Microsoft Graph API
"""

import os
import sys
import json
import time
import logging
import requests
from datetime import datetime, timedelta
import splunk.entity as entity

# Add the lib directory to the path for Splunk SDK
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))

class TeamsAPICollector:
    def __init__(self):
        self.logger = self._setup_logging()
        self.session_key = self._get_session_key()
        self.credentials = self._get_credentials()
        self.access_token = None
        
        # FedRAMP endpoints
        self.auth_endpoint = "https://login.microsoftonline.us"  # GCC High
        self.graph_endpoint = "https://graph.microsoft.us"  # GCC High Graph API
        
    def _setup_logging(self):
        """Setup logging for the script"""
        logger = logging.getLogger('teams_api')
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
        """Retrieve stored credentials from Splunk"""
        try:
            # Get credentials from passwords.conf
            client_id = os.getenv("TEAMS_CLIENT_ID", "default_client_id")
            client_secret = os.getenv("TEAMS_CLIENT_SECRET", "default_secret")
            tenant_id = os.getenv("TEAMS_TENANT_ID", "default_tenant")
            
            return {
                'client_id': client_id,
                'client_secret': client_secret,
                'tenant_id': tenant_id
            }
        except Exception as e:
            self.logger.error(f"Failed to retrieve credentials: {e}")
            return None
    
    def _get_access_token(self):
        """Get OAuth 2.0 access token for Microsoft Graph API"""
        if not self.credentials:
            self.logger.error("No credentials available")
            return None
            
        token_url = f"{self.auth_endpoint}/{self.credentials['tenant_id']}/oauth2/v2.0/token"
        
        data = {
            'grant_type': 'client_credentials',
            'client_id': self.credentials['client_id'],
            'client_secret': self.credentials['client_secret'],
            'scope': 'https://graph.microsoft.us/.default'
        }
        
        try:
            response = requests.post(token_url, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            self.logger.info("Successfully obtained access token")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to get access token: {e}")
            return None
    
    def _make_api_request(self, endpoint, params=None):
        """Make authenticated API request to Microsoft Graph"""
        if not self.access_token:
            if not self._get_access_token():
                return None
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        url = f"{self.graph_endpoint}{endpoint}"
        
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
    
    def collect_call_records(self):
        """Collect Teams call records from Graph API"""
        # Get call records from the last 15 minutes
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=15)
        
        params = {
            '$filter': f"startDateTime ge {start_time.isoformat()}Z and startDateTime le {end_time.isoformat()}Z",
            '$expand': 'sessions($expand=segments)',
            '$top': 50
        }
        
        data = self._make_api_request('/v1.0/communications/callRecords', params)
        
        if not data:
            self.logger.error("No call records data received")
            return []
        
        call_records = []
        
        for record in data.get('value', []):
            # Process call record
            call_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'teams',
                'call_id': record.get('id'),
                'start_time': record.get('startDateTime'),
                'end_time': record.get('endDateTime'),
                'call_type': record.get('type'),
                'modalities': record.get('modalities', []),
                'environment': 'gcchigh',  # FedRAMP environment
                'fedramp_authorized': 'true'
            }
            
            # Extract quality metrics from sessions
            sessions = record.get('sessions', [])
            total_audio_degradation = 0
            total_packet_loss = 0
            total_rtt = 0
            session_count = 0
            
            for session in sessions:
                segments = session.get('segments', [])
                for segment in segments:
                    media = segment.get('media', [])
                    for media_stream in media:
                        if media_stream.get('streams'):
                            for stream in media_stream['streams']:
                                if 'audio' in stream:
                                    audio = stream['audio']
                                    total_audio_degradation += audio.get('degradationAvg', 0)
                                    total_packet_loss += audio.get('packetLossRate', 0)
                                    total_rtt += audio.get('roundTripTimeAvg', 0)
                                    session_count += 1
            
            if session_count > 0:
                call_data.update({
                    'average_audio_degradation': total_audio_degradation / session_count,
                    'packet_loss_rate': total_packet_loss / session_count,
                    'round_trip_time': total_rtt / session_count
                })
            
            call_records.append(call_data)
        
        return call_records
    
    def collect_meeting_analytics(self):
        """Collect Teams meeting analytics"""
        # Get online meetings data
        params = {
            '$filter': f"creationDateTime ge {(datetime.utcnow() - timedelta(minutes=15)).isoformat()}Z",
            '$top': 50
        }
        
        data = self._make_api_request('/v1.0/me/onlineMeetings', params)
        
        if not data:
            return []
        
        meetings = []
        
        for meeting in data.get('value', []):
            meeting_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'teams',
                'meeting_id': meeting.get('id'),
                'subject': meeting.get('subject'),
                'start_time': meeting.get('startDateTime'),
                'end_time': meeting.get('endDateTime'),
                'participant_count': len(meeting.get('participants', [])),
                'environment': 'gcchigh',
                'fedramp_authorized': 'true',
                'meeting_type': 'online_meeting'
            }
            
            meetings.append(meeting_data)
        
        return meetings
    
    def run(self):
        """Main execution function"""
        try:
            self.logger.info("Starting Teams API data collection")
            
            # Collect call records
            call_records = self.collect_call_records()
            
            # Collect meeting analytics
            meetings = self.collect_meeting_analytics()
            
            # Output data to Splunk
            all_data = call_records + meetings
            
            for item in all_data:
                print(json.dumps(item))
            
            self.logger.info(f"Successfully collected {len(all_data)} records")
            
        except Exception as e:
            self.logger.error(f"Error in main execution: {e}")
            
            # Output error event
            error_event = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'teams',
                'log_level': 'ERROR',
                'error_message': str(e),
                'error_code': 'API_COLLECTION_FAILED',
                'environment': 'gcchigh',
                'fedramp_authorized': 'true'
            }
            print(json.dumps(error_event))

if __name__ == "__main__":
    collector = TeamsAPICollector()
    collector.run()
