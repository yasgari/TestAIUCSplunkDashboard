#!/usr/bin/env python3
"""
Unified Health Monitor for Enterprise UC Systems
Aggregates health data from all platforms and provides unified scoring
"""

import os
import sys
import json
import logging
from datetime import datetime, timedelta

class UnifiedHealthMonitor:
    def __init__(self):
        self.logger = self._setup_logging()
        self.session_key = self._get_session_key()
        
        # Health scoring weights
        self.weights = {
            'availability': 0.3,
            'performance': 0.3,
            'quality': 0.2,
            'error_rate': 0.2
        }
        
    def _setup_logging(self):
        """Setup logging for the script"""
        logger = logging.getLogger('unified_health_monitor')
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
    
    def calculate_platform_health(self, platform_data):
        """Calculate health score for a specific platform"""
        if not platform_data:
            return 0
        
        # Initialize metrics
        availability_score = 100
        performance_score = 100
        quality_score = 100
        error_rate_score = 100
        
        # Platform-specific health calculations
        if platform_data['platform'] == 'teams':
            # Teams health based on call quality metrics
            if 'average_audio_degradation' in platform_data:
                degradation = platform_data['average_audio_degradation']
                quality_score = max(0, 100 - (degradation * 20))
            
            if 'packet_loss_rate' in platform_data:
                loss = platform_data['packet_loss_rate']
                performance_score = max(0, 100 - (loss * 1000))
            
            if 'round_trip_time' in platform_data:
                rtt = platform_data['round_trip_time']
                performance_score = min(performance_score, max(0, 100 - (rtt / 10)))
        
        elif platform_data['platform'] == 'webex':
            # Webex health based on meeting performance
            if 'audio_quality_score' in platform_data:
                quality_score = platform_data['audio_quality_score'] * 20
            
            if 'meeting_join_time' in platform_data:
                join_time = platform_data['meeting_join_time']
                performance_score = max(0, 100 - (join_time * 5))
            
            if 'connection_status' in platform_data:
                if platform_data['connection_status'] == 'connected':
                    availability_score = 100
                else:
                    availability_score = 0
        
        elif platform_data['platform'] == 'thousandeyes':
            # ThousandEyes health based on network metrics
            if 'response_time' in platform_data:
                response_time = platform_data['response_time']
                performance_score = max(0, 100 - (response_time / 5))
            
            if 'loss' in platform_data:
                loss = platform_data['loss']
                quality_score = max(0, 100 - (loss * 100))
            
            if 'jitter' in platform_data:
                jitter = platform_data['jitter']
                quality_score = min(quality_score, max(0, 100 - (jitter * 2)))
        
        elif platform_data['platform'] == 'cucm':
            # CUCM health based on system performance
            if 'cpu_usage' in platform_data:
                cpu = platform_data['cpu_usage']
                performance_score = max(0, 100 - cpu)
            
            if 'memory_usage' in platform_data:
                memory = platform_data['memory_usage']
                performance_score = min(performance_score, max(0, 100 - memory))
            
            if 'call_failure_rate' in platform_data:
                failure_rate = platform_data['call_failure_rate']
                error_rate_score = max(0, 100 - (failure_rate * 1000))
        
        # Calculate weighted overall health score
        overall_health = (
            availability_score * self.weights['availability'] +
            performance_score * self.weights['performance'] +
            quality_score * self.weights['quality'] +
            error_rate_score * self.weights['error_rate']
        )
        
        return {
            'overall_health': round(overall_health, 2),
            'availability_score': round(availability_score, 2),
            'performance_score': round(performance_score, 2),
            'quality_score': round(quality_score, 2),
            'error_rate_score': round(error_rate_score, 2)
        }
    
    def generate_health_summary(self):
        """Generate unified health summary"""
        # This would typically query the Splunk index for recent data
        # For this implementation, we'll generate a sample health report
        
        platforms = ['teams', 'webex', 'thousandeyes', 'cucm']
        
        health_data = []
        
        for platform in platforms:
            # Sample platform data (in production, this would be queried from Splunk)
            sample_data = {
                'platform': platform,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }
            
            # Add platform-specific sample metrics
            if platform == 'teams':
                sample_data.update({
                    'average_audio_degradation': 0.3,
                    'packet_loss_rate': 0.01,
                    'round_trip_time': 50
                })
            elif platform == 'webex':
                sample_data.update({
                    'audio_quality_score': 4.5,
                    'meeting_join_time': 3.2,
                    'connection_status': 'connected'
                })
            elif platform == 'thousandeyes':
                sample_data.update({
                    'response_time': 25,
                    'loss': 0.005,
                    'jitter': 5
                })
            elif platform == 'cucm':
                sample_data.update({
                    'cpu_usage': 15,
                    'memory_usage': 20,
                    'call_failure_rate': 0.001
                })
            
            # Calculate health scores
            health_scores = self.calculate_platform_health(sample_data)
            
            # Create health summary
            health_summary = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': platform,
                'data_type': 'unified_health_summary',
                **health_scores,
                'health_status': self._get_health_status(health_scores['overall_health']),
                'last_updated': datetime.utcnow().isoformat() + 'Z'
            }
            
            health_data.append(health_summary)
        
        # Calculate enterprise-wide health
        if health_data:
            enterprise_health = sum(item['overall_health'] for item in health_data) / len(health_data)
            
            enterprise_summary = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'enterprise',
                'data_type': 'enterprise_health_summary',
                'overall_health': round(enterprise_health, 2),
                'health_status': self._get_health_status(enterprise_health),
                'platform_count': len(health_data),
                'platforms_healthy': len([h for h in health_data if h['overall_health'] >= 80]),
                'platforms_degraded': len([h for h in health_data if 60 <= h['overall_health'] < 80]),
                'platforms_critical': len([h for h in health_data if h['overall_health'] < 60]),
                'last_updated': datetime.utcnow().isoformat() + 'Z'
            }
            
            health_data.append(enterprise_summary)
        
        return health_data
    
    def _get_health_status(self, health_score):
        """Convert health score to status"""
        if health_score >= 95:
            return "Excellent"
        elif health_score >= 85:
            return "Good"
        elif health_score >= 70:
            return "Fair"
        elif health_score >= 50:
            return "Poor"
        else:
            return "Critical"
    
    def generate_correlation_events(self):
        """Generate correlation events for cross-platform issues"""
        correlation_events = []
        
        # Sample correlation event
        correlation_event = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'data_type': 'correlation_event',
            'event_type': 'cross_platform_degradation',
            'affected_platforms': ['teams', 'webex'],
            'correlation_score': 0.85,
            'description': 'Detected correlated performance degradation across Teams and Webex platforms',
            'potential_root_cause': 'Network connectivity issues detected by ThousandEyes',
            'recommended_action': 'Investigate network infrastructure and ISP connectivity',
            'severity': 'medium'
        }
        
        correlation_events.append(correlation_event)
        
        return correlation_events
    
    def run(self):
        """Main execution function"""
        try:
            self.logger.info("Starting unified health monitoring")
            
            # Generate health summary
            health_data = self.generate_health_summary()
            
            # Generate correlation events
            correlation_events = self.generate_correlation_events()
            
            # Output data to Splunk
            all_data = health_data + correlation_events
            
            for item in all_data:
                print(json.dumps(item))
            
            self.logger.info(f"Successfully generated {len(all_data)} health records")
            
        except Exception as e:
            self.logger.error(f"Error in main execution: {e}")
            
            # Output error event
            error_event = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'platform': 'unified_monitor',
                'log_level': 'ERROR',
                'error_message': str(e),
                'error_code': 'HEALTH_MONITOR_FAILED',
                'data_type': 'error_event'
            }
            print(json.dumps(error_event))

if __name__ == "__main__":
    monitor = UnifiedHealthMonitor()
    monitor.run()
