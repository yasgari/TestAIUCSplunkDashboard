#!/usr/bin/env python3
"""
Cisco ThousandEyes API Integration for Splunk
Network visibility and performance monitoring
"""

import os
import sys
import json
import base64
import logging
import requests
from datetime import datetime, timedelta

class ThousandEyesAPICollector:
    def __init__(self):
        self.logger = self._setup_logging()
        self.session_key = self._get_session_key()
        self.credentials = self._get_credentials()
        
        # ThousandEyes API endpoints
        self.api_base = "https://api.thousandeyes.com"
        self.api_version = "v6"
        
    def _setup_logging(self):
        """Setup logging for the script"""
        logger = logging.getLogger('thousandeyes_api')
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
            username = os.getenv("THOUSANDEYES_USERNAME", "default_user")
            auth_token = os.getenv("THOUSANDEYES_AUTH_TOKEN", "default_token")
            oauth_token = os.getenv("THOUSANDEYES_OAUTH_TOKEN", "")
            
            return {
                'username': username,
                'auth_token': auth_token,
                'oauth_token': oauth_token
            }
        except Exception as e:
            self.logger.error(f"Failed to retrieve credentials: {e}")
            return None
    
    def _make_api_request(self, endpoint, params=None):
        """Make authenticated API request to ThousandEyes"""
        if not self.credentials:
            self.logger.error("No credentials available")
            return None
        
        # Use OAuth token if available, otherwise use basic auth
        if self.credentials['oauth_token']:
            headers = {
                'Authorization': f'Bearer {self.credentials["oauth_token"]}',
                'Content-Type': 'application/json'
            }
        else:
            # Basic authentication with username and auth token
            auth_string = f"{self.credentials['username']}:{self.credentials['auth_token']}"
            auth_bytes = auth_string.encode('ascii')
            auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
            
            headers = {
                'Authorization': f'Basic {auth_b64}',
                'Content-Type': 'application/json'
            }
        
        url = f"{self.api_base}/{self.api_version}{endpoint}"
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            return None
    
    def collect_test_results(self):
        """Collect test results from all active tests"""
        # Get list of tests first
        tests_data = self._make_api_request('/tests')
        
        if not tests_data:
            return []
        
        test_results = []
        
        for test in tests_data.get('test', []):
            test_id = test.get('testId')
            test_type = test.get('type')
            test_name = test.get('testName')
            
            # Get test results for each test
            params = {
                'window': '10m',  # Last 10 minutes
                'format': 'json'
            }
            
            # Different endpoints for different test types
            if test_type == 'http-server':
                endpoint = f'/web/http-server/{test_id}'
            elif test_type == 'page-load':
                endpoint = f'/web/page-load/{test_id}'
            elif test_type == 'network':
                endpoint = f'/net/metrics/{test_id}'
            elif test_type == 'path-vis':
                endpoint = f'/net/path-vis/{test_id}'
            else:
                continue
            
            data = self._make_api_request(endpoint, params)
            
            if not data:
                continue
            
            # Process results based on test type
            if test_type in ['http-server', 'page-load']:
                for result in data.get('web', {}).get('httpServer', []):
                    result_data = {
                        'timestamp': datetime.utcnow().isoformat() + 'Z',
                        'platform': 'thousandeyes',
                        'test_id': test_id,
                        'test_name': test_name,
                        'test_type': test_type,
                        'agent_name': result.get('agentName'),
                        'agent_id': result.get('agentId'),
                        'country_id': result.get('countryId'),
                        'date': result.get('date'),
                        'response_time': result.get('responseTime', 0),
                        'throughput': result.get('throughput', 0),
                        'response_code': result.get('responseCode'),
                        'dns_time': result.get('dnsTime', 0),
                        'connect_time': result.get('connectTime', 0),
                        'ssl_time': result.get('sslTime', 0),
                        'wait_time': result.get('waitTime', 0),
                        'receive_time': result.get('receiveTime', 0),
                        'data_type': 'web_test_result'
                    }
                    
                    test_results.append(result_data)
            
            elif test_type == 'network':
                for result in data.get('net', {}).get('metrics', []):
                    result_data = {
                        'timestamp': datetime.utcnow().isoformat() + 'Z',
                        'platform': 'thousandeyes',
                        'test_id': test_id,
                        'test_name': test_name,
                        'test_type': test_type,
                        'agent_name': result.get('agentName'),
                        'agent_id': result.get('agentId'),
                        'date': result.get('date'),
                        'loss': result.get('loss', 0),
                        'latency': result.get('latency', 0),
                        'jitter': result.get('jitter', 0),
                        'min_latency': result.get('minLatency', 0),
                        'max_latency': result.get('maxLatency', 0),
                        'data_type': 'network_test_result'
                    }
                    
                    test_results.append(result_data)
        
        return test_results
    
    def collect_alerts(self):
        """Collect active alerts from ThousandEyes"""
        params = {
            'window': '1h',  # Last hour
            'format': 'json'
        }
        
        data = self._make_api_request('/alerts', params)
        
        if not data:
            return []
        
        alerts = []
        
        for alert in data.get('alert', []):
            alert_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'thousandeyes',
                'alert_id': alert.get('alertId'),
                'alert_type': alert.get('type'),
                'rule_name': alert.get('ruleName'),
                'test_name': alert.get('testName'),
                'test_id': alert.get('testId'),
                'date_start': alert.get('dateStart'),
                'date_end': alert.get('dateEnd'),
                'violation_count': alert.get('violationCount', 0),
                'agents': alert.get('agents', []),
                'permalink': alert.get('permalink'),
                'data_type': 'alert'
            }
            
            alerts.append(alert_data)
        
        return alerts
    
    def collect_agent_status(self):
        """Collect agent status and health information"""
        data = self._make_api_request('/agents')
        
        if not data:
            return []
        
        agents = []
        
        for agent in data.get('agents', []):
            agent_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'thousandeyes',
                'agent_id': agent.get('agentId'),
                'agent_name': agent.get('agentName'),
                'agent_type': agent.get('agentType'),
                'country_id': agent.get('countryId'),
                'location': agent.get('location'),
                'enabled': agent.get('enabled', False),
                'last_seen': agent.get('lastSeen'),
                'public_ip': agent.get('publicIpAddress'),
                'data_type': 'agent_status'
            }
            
            agents.append(agent_data)
        
        return agents
    
    def run(self):
        """Main execution function"""
        try:
            self.logger.info("Starting ThousandEyes API data collection")
            
            # Collect test results
            test_results = self.collect_test_results()
            
            # Collect alerts
            alerts = self.collect_alerts()
            
            # Collect agent status
            agents = self.collect_agent_status()
            
            # Output data to Splunk
            all_data = test_results + alerts + agents
            
            for item in all_data:
                print(json.dumps(item))
            
            self.logger.info(f"Successfully collected {len(all_data)} records")
            
        except Exception as e:
            self.logger.error(f"Error in main execution: {e}")
            
            # Output error event
            error_event = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'thousandeyes',
                'log_level': 'ERROR',
                'error_message': str(e),
                'error_code': 'API_COLLECTION_FAILED'
            }
            print(json.dumps(error_event))

if __name__ == "__main__":
    collector = ThousandEyesAPICollector()
    collector.run()
