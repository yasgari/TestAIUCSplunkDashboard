# Enterprise UC Health Monitor for Splunk

A comprehensive FedRAMP-compliant unified communications health monitoring solution for Splunk Enterprise that provides real-time visibility across Microsoft Teams, Cisco Webex, ThousandEyes, and Cisco CUCM platforms.

## Overview

This Splunk application enables enterprise-grade monitoring and analytics for unified communications infrastructure in government and regulated environments. It provides unified dashboards, automated alerting, and compliance reporting across multiple UC platforms.

## Features

### Platform Integrations
- **Microsoft Teams (FedRAMP)**: Call quality monitoring via Microsoft Graph API (GCC High)
- **Cisco Webex Government**: Device health and meeting performance tracking
- **Cisco ThousandEyes**: Network visibility and performance monitoring
- **Cisco CUCM**: Call manager performance and system health monitoring

### Key Capabilities
- ✅ **Unified Health Dashboard**: Single pane of glass for all UC platforms
- ✅ **Real-time Monitoring**: Sub-minute data collection and alerting
- ✅ **FedRAMP Compliance**: Government cloud certified integrations
- ✅ **Root Cause Analysis**: Cross-platform correlation and event analysis
- ✅ **Custom SPL Commands**: Reusable macros and search commands
- ✅ **Automated Alerting**: Intelligent threshold-based notifications

## Requirements

### Splunk Environment
- Splunk Enterprise 8.2+ or Splunk Cloud
- Universal Forwarder for data collection
- Minimum 2GB RAM, 10GB storage for app data

### API Access & Credentials

#### Microsoft Teams (FedRAMP)
- Azure AD App Registration in GCC High environment
- Microsoft Graph API permissions: `CallRecords.Read.All`
- OAuth 2.0 client credentials flow

#### Cisco Webex Government
- Webex for Government subscription (FedRAMP Moderate)
- Control Hub administrator access
- Integration API tokens

#### ThousandEyes
- ThousandEyes account with API access
- OAuth bearer tokens or username/auth token pairs
- Network test configurations

#### Cisco CUCM
- CUCM administrator account with API access
- Performance Monitoring API access (port 8443)
- AXL SQL Toolkit access for database queries

## Installation

### 1. Install the App
```bash
# Via Splunk Web
Apps > Manage Apps > Install app from file

# Via CLI
$SPLUNK_HOME/bin/splunk install app enterprise_uc_health_monitor.tar.gz
