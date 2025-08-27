# Enterprise UC Health Monitor for Splunk

## Overview

This is a comprehensive FedRAMP-compliant unified communications health monitoring solution designed for Splunk Enterprise. The application provides real-time visibility and analytics across multiple enterprise communication platforms including Microsoft Teams (GCC High), Cisco Webex Government, ThousandEyes, and Cisco CUCM. It serves as a centralized monitoring hub for government and regulated environments, offering unified dashboards, automated alerting, and cross-platform correlation for root cause analysis.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Data Collection Architecture
The system employs a distributed data collection pattern with dedicated Python collectors for each platform. Each collector (`teams_api.py`, `webex_api.py`, `thousandeyes_api.py`, `cucm_api.py`) operates independently, handling platform-specific authentication and API interactions. This modular approach ensures fault isolation and allows for independent scaling of data collection from different sources.

### Authentication Strategy
The application implements a multi-layered authentication approach to handle various enterprise identity systems:
- **Microsoft Teams**: OAuth 2.0 client credentials flow with Azure AD App Registration in GCC High environment
- **Cisco Webex**: API token-based authentication for Webex Government Cloud
- **ThousandEyes**: Supports both OAuth bearer tokens and username/auth token pairs
- **Cisco CUCM**: HTTP Basic Authentication with administrator credentials

All credentials are managed through environment variables and Splunk's credential management system for security compliance.

### Health Scoring Engine
The unified health monitor (`unified_health_monitor.py`) implements a weighted scoring algorithm that aggregates metrics across all platforms. The scoring system uses configurable weights for different health dimensions:
- Availability (30%)
- Performance (30%) 
- Quality (20%)
- Error Rate (20%)

This approach provides a single health score that represents the overall state of the unified communications infrastructure.

### Data Processing Pipeline
The architecture follows Splunk's recommended data input patterns:
1. **Collection**: Platform-specific collectors gather data via REST APIs
2. **Normalization**: Raw API responses are transformed into consistent JSON events
3. **Indexing**: Events are indexed in Splunk with appropriate source types and metadata
4. **Analysis**: Custom SPL commands and macros enable cross-platform correlation

### Compliance and Security
The system is designed for FedRAMP compliance with government cloud endpoints:
- Uses GCC High endpoints for Microsoft services
- Connects to Webex Government Cloud instances
- Implements secure credential storage and transmission
- Supports TLS encryption for all API communications

## External Dependencies

### Cloud Platforms
- **Microsoft Graph API (GCC High)**: Provides Teams call quality data and meeting analytics
- **Cisco Webex Government Cloud**: Delivers device health metrics and meeting performance data
- **ThousandEyes API**: Supplies network visibility and performance monitoring data
- **Cisco CUCM AXL/Perfmon Services**: Offers call manager performance and system health information

### Infrastructure Requirements
- **Splunk Enterprise 8.2+** or Splunk Cloud for the core platform
- **Universal Forwarder** for distributed data collection
- **Python 3.x runtime** with requests library for API interactions

### Authentication Dependencies
- Azure AD App Registration with Microsoft Graph API permissions
- Webex for Government subscription with Control Hub access
- ThousandEyes account with API access enabled
- Cisco CUCM administrator credentials with API permissions

### Network Requirements
- HTTPS connectivity to government cloud endpoints
- Firewall allowlists for FedRAMP-compliant API endpoints
- SSL/TLS certificate validation for secure communications