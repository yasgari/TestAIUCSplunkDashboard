#!/usr/bin/env python3
"""
Cisco CUCM (Call Manager) API Integration for Splunk
Performance monitoring and call analytics
"""

import os
import sys
import json
import logging
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from requests.auth import HTTPBasicAuth
from urllib3.exceptions import InsecureRequestWarning

# Disable SSL warnings for self-signed certificates
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

class CUCMAPICollector:
    def __init__(self):
        self.logger = self._setup_logging()
        self.session_key = self._get_session_key()
        self.credentials = self._get_credentials()
        
        # CUCM API endpoints
        self.cucm_server = os.getenv("CUCM_SERVER", "cucm.agency.gov")
        self.perfmon_port = "8443"
        self.axl_port = "8443"
        
        # Performance monitoring service
        self.perfmon_url = f"https://{self.cucm_server}:{self.perfmon_port}/perfmonservice2/services/PerfmonService"
        
        # AXL service for database queries
        self.axl_url = f"https://{self.cucm_server}:{self.axl_port}/axl/"
        
    def _setup_logging(self):
        """Setup logging for the script"""
        logger = logging.getLogger('cucm_api')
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
            username = os.getenv("CUCM_USERNAME", "splunk-readonly")
            password = os.getenv("CUCM_PASSWORD", "default_password")
            
            return {
                'username': username,
                'password': password
            }
        except Exception as e:
            self.logger.error(f"Failed to retrieve credentials: {e}")
            return None
    
    def _make_soap_request(self, url, soap_body, action):
        """Make SOAP request to CUCM"""
        if not self.credentials:
            self.logger.error("No credentials available")
            return None
        
        headers = {
            'Content-Type': 'text/xml; charset=utf-8',
            'SOAPAction': action
        }
        
        soap_envelope = f"""<?xml version="1.0" encoding="utf-8"?>
        <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
                       xmlns:ns="http://schemas.cisco.com/ast/soap/">
            <soap:Header/>
            <soap:Body>
                {soap_body}
            </soap:Body>
        </soap:Envelope>"""
        
        try:
            response = requests.post(
                url,
                data=soap_envelope,
                headers=headers,
                auth=HTTPBasicAuth(self.credentials['username'], self.credentials['password']),
                verify=False,
                timeout=30
            )
            
            response.raise_for_status()
            return response.text
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"SOAP request failed: {e}")
            return None
    
    def collect_system_performance(self):
        """Collect system performance counters"""
        # SOAP body for performance monitoring
        soap_body = """
        <ns:perfmonCollectCounterData>
            <Host>{}</Host>
        </ns:perfmonCollectCounterData>
        """.format(self.cucm_server)
        
        response = self._make_soap_request(
            self.perfmon_url,
            soap_body,
            "http://schemas.cisco.com/ast/soap/perfmonCollectCounterData"
        )
        
        if not response:
            return []
        
        performance_data = []
        
        try:
            # Parse XML response
            root = ET.fromstring(response)
            
            # Extract performance counters
            for counter in root.findall('.//counter'):
                counter_data = {
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'platform': 'cucm',
                    'server_name': self.cucm_server,
                    'counter_name': counter.get('Name', ''),
                    'counter_value': float(counter.get('Value', 0)),
                    'object_name': counter.get('ObjectName', ''),
                    'instance_name': counter.get('InstanceName', ''),
                    'data_type': 'performance_counter'
                }
                
                # Map common performance counters
                counter_name = counter.get('Name', '').lower()
                if 'processor' in counter_name and 'time' in counter_name:
                    counter_data['cpu_usage'] = float(counter.get('Value', 0))
                elif 'memory' in counter_name and 'available' in counter_name:
                    counter_data['memory_available'] = float(counter.get('Value', 0))
                elif 'disk' in counter_name and 'time' in counter_name:
                    counter_data['disk_usage'] = float(counter.get('Value', 0))
                
                performance_data.append(counter_data)
        
        except ET.ParseError as e:
            self.logger.error(f"Failed to parse performance data XML: {e}")
        
        return performance_data
    
    def collect_call_statistics(self):
        """Collect call statistics and metrics"""
        # Get call processing statistics
        soap_body = """
        <ns:perfmonCollectCounterData>
            <Host>{}</Host>
            <Object>Cisco CallManager</Object>
        </ns:perfmonCollectCounterData>
        """.format(self.cucm_server)
        
        response = self._make_soap_request(
            self.perfmon_url,
            soap_body,
            "http://schemas.cisco.com/ast/soap/perfmonCollectCounterData"
        )
        
        if not response:
            return []
        
        call_stats = []
        
        try:
            root = ET.fromstring(response)
            
            # Extract call-related counters
            for counter in root.findall('.//counter'):
                counter_name = counter.get('Name', '').lower()
                
                if any(keyword in counter_name for keyword in ['call', 'active', 'attempted', 'completed']):
                    stat_data = {
                        'timestamp': datetime.utcnow().isoformat() + 'Z',
                        'platform': 'cucm',
                        'server_name': self.cucm_server,
                        'metric_name': counter.get('Name', ''),
                        'metric_value': float(counter.get('Value', 0)),
                        'data_type': 'call_statistics'
                    }
                    
                    # Map specific call metrics
                    if 'callsactive' in counter_name:
                        stat_data['active_calls'] = float(counter.get('Value', 0))
                    elif 'callsattempted' in counter_name:
                        stat_data['attempted_calls'] = float(counter.get('Value', 0))
                    elif 'callscompleted' in counter_name:
                        stat_data['completed_calls'] = float(counter.get('Value', 0))
                    
                    call_stats.append(stat_data)
        
        except ET.ParseError as e:
            self.logger.error(f"Failed to parse call statistics XML: {e}")
        
        return call_stats
    
    def collect_device_status(self):
        """Collect device registration status"""
        # AXL query for device status
        soap_body = """
        <ns:executeSQLQuery>
            <sql>
                SELECT d.name, d.description, dps.name as status, d.model
                FROM device d
                LEFT JOIN devicepoolstatus dps ON d.fkdevicepoolstatus = dps.pkid
                WHERE d.tkclass = 1
                LIMIT 100
            </sql>
        </ns:executeSQLQuery>
        """
        
        response = self._make_soap_request(
            self.axl_url,
            soap_body,
            "http://www.cisco.com/AXL/API/11.5"
        )
        
        if not response:
            return []
        
        devices = []
        
        try:
            root = ET.fromstring(response)
            
            # Extract device information
            for row in root.findall('.//row'):
                device_data = {
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'platform': 'cucm',
                    'server_name': self.cucm_server,
                    'device_name': row.find('name').text if row.find('name') is not None else '',
                    'device_description': row.find('description').text if row.find('description') is not None else '',
                    'device_status': row.find('status').text if row.find('status') is not None else '',
                    'device_model': row.find('model').text if row.find('model') is not None else '',
                    'data_type': 'device_status'
                }
                
                devices.append(device_data)
        
        except ET.ParseError as e:
            self.logger.error(f"Failed to parse device status XML: {e}")
        
        return devices
    
    def collect_service_status(self):
        """Collect CUCM service status"""
        soap_body = """
        <ns:getProductInformationList>
            <SearchCriteria>
                <name>%</name>
            </SearchCriteria>
        </ns:getProductInformationList>
        """
        
        response = self._make_soap_request(
            self.axl_url,
            soap_body,
            "http://www.cisco.com/AXL/API/11.5"
        )
        
        services = []
        
        if response:
            try:
                root = ET.fromstring(response)
                
                service_data = {
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'platform': 'cucm',
                    'server_name': self.cucm_server,
                    'service_status': 'active',  # If we got a response, services are active
                    'api_response_time': 0,  # Could measure actual response time
                    'data_type': 'service_status'
                }
                
                services.append(service_data)
                
            except ET.ParseError as e:
                self.logger.error(f"Failed to parse service status XML: {e}")
        
        return services
    
    def run(self):
        """Main execution function"""
        try:
            self.logger.info("Starting CUCM API data collection")
            
            # Collect system performance
            performance = self.collect_system_performance()
            
            # Collect call statistics
            call_stats = self.collect_call_statistics()
            
            # Collect device status
            devices = self.collect_device_status()
            
            # Collect service status
            services = self.collect_service_status()
            
            # Output data to Splunk
            all_data = performance + call_stats + devices + services
            
            for item in all_data:
                print(json.dumps(item))
            
            self.logger.info(f"Successfully collected {len(all_data)} records")
            
        except Exception as e:
            self.logger.error(f"Error in main execution: {e}")
            
            # Output error event
            error_event = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'cucm',
                'server_name': self.cucm_server,
                'log_level': 'ERROR',
                'error_message': str(e),
                'error_code': 'API_COLLECTION_FAILED'
            }
            print(json.dumps(error_event))

if __name__ == "__main__":
    collector = CUCMAPICollector()
    collector.run()
