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
- Python 3.x with requests library installed

### API Access & Credentials

#### Microsoft Teams (FedRAMP)
- Azure AD App Registration in GCC High environment
- Microsoft Graph API permissions: `CallRecords.Read.All`, `Reports.Read.All`
- OAuth 2.0 client credentials flow
- Tenant ID, Client ID, and Client Secret

#### Cisco Webex Government
- Webex for Government subscription (FedRAMP Moderate)
- Control Hub administrator access
- Integration API tokens with admin privileges
- Organization ID and access token

#### ThousandEyes
- ThousandEyes account with API access enabled
- OAuth bearer tokens or username/auth token pairs
- Account group ID and API endpoint access
- Network test configurations and agent access

#### Cisco CUCM
- CUCM administrator account with API access
- Performance Monitoring API access (port 8443)
- AXL SQL Toolkit access for database queries
- CUCM server IP/hostname and admin credentials

## Installation and Deployment

### 1. Download and Install the Splunk App

#### Method 1: Via Splunk Web UI
1. Log into your Splunk instance as an administrator
2. Navigate to **Apps** > **Manage Apps**
3. Click **Install app from file**
4. Upload the `enterprise_uc_health_monitor.tar.gz` package
5. Restart Splunk when prompted

#### Method 2: Via Command Line
```bash
# Copy the app to Splunk apps directory
cp enterprise_uc_health_monitor.tar.gz $SPLUNK_HOME/etc/apps/

# Extract the app
cd $SPLUNK_HOME/etc/apps/
tar -xzf enterprise_uc_health_monitor.tar.gz

# Restart Splunk
$SPLUNK_HOME/bin/splunk restart
```

### 2. Install Python Dependencies

The app requires Python libraries for API communication:

```bash
# Install required Python packages
pip install requests urllib3 splunk-sdk

# Or use Splunk's Python environment
$SPLUNK_HOME/bin/splunk cmd python -m pip install requests urllib3 splunk-sdk
```

### 3. Configure API Credentials

#### A. Microsoft Teams (GCC High) Setup

1. **Create Azure AD App Registration**
   - Log into Azure portal (portal.azure.us for GCC High)
   - Navigate to **Azure Active Directory** > **App registrations**
   - Click **New registration**
   - Name: "Splunk UC Health Monitor"
   - Account types: "Accounts in this organizational directory only"
   - Click **Register**

2. **Configure API Permissions**
   - Go to **API permissions** > **Add a permission**
   - Select **Microsoft Graph** > **Application permissions**
   - Add these permissions:
     - `CallRecords.Read.All`
     - `Reports.Read.All`
     - `Organization.Read.All`
   - Click **Grant admin consent**

3. **Create Client Secret**
   - Go to **Certificates & secrets** > **Client secrets**
   - Click **New client secret**
   - Description: "Splunk Integration"
   - Expires: 24 months
   - Copy the **Value** (this is your client secret)

4. **Record Required Information**
   - Tenant ID: From **Overview** page
   - Application (client) ID: From **Overview** page
   - Client secret: From step 3 above

#### B. Cisco Webex Government Setup

1. **Access Webex Control Hub**
   - Log into Control Hub (admin.webex.com for Government Cloud)
   - Navigate to **Management** > **Integrations**

2. **Create Integration**
   - Click **Create an Integration**
   - Integration Name: "Splunk UC Health Monitor"
   - Description: "Unified communications monitoring"
   - Support Contact: Your admin email
   - Select scopes:
     - `spark-admin:devices_read`
     - `spark-admin:organizations_read`
     - `analytics:read_all`

3. **Generate Access Token**
   - Copy the **Client ID** and **Client Secret**
   - Use OAuth 2.0 flow or generate a personal access token
   - Record the **Organization ID** from Control Hub settings

#### C. ThousandEyes Setup

1. **Generate API Token**
   - Log into ThousandEyes (app.thousandeyes.com)
   - Navigate to **Account Settings** > **Users and Roles**
   - Click your username > **Profile**
   - Go to **API Tokens** section
   - Click **Generate API Token**
   - Name: "Splunk Integration"
   - Copy the generated token

2. **Get Account Information**
   - Record your **Account Group ID** from Account Settings
   - Note the **API endpoint**: `https://api.thousandeyes.com/v6/`

#### D. Cisco CUCM Setup

1. **Enable CUCM API Access**
   - Log into CUCM Administration
   - Navigate to **System** > **Service Parameters**
   - Enable **Performance Monitoring** service
   - Enable **AXL** (Administrative XML Layer)

2. **Create API User Account**
   - Go to **User Management** > **End User**
   - Click **Add New**
   - Username: `splunk_monitor`
   - Password: Create strong password
   - Assign to groups:
     - Standard AXL API Access
     - Standard SERVICEABILITY API Access

3. **Configure Network Access**
   - Ensure port 8443 (HTTPS) is accessible from Splunk server
   - Configure firewall rules if necessary

### 4. Configure Splunk Credentials

Store all API credentials securely in Splunk:

1. **Navigate to Credential Storage**
   - Go to **Settings** > **Passwords**
   - Or use the app's setup page

2. **Add Credentials for Each Platform**

   **Microsoft Teams:**
   ```
   App: enterprise_uc_health_monitor
   Username: teams_api_config
   Password: {"tenant_id":"your-tenant-id","client_id":"your-client-id","client_secret":"your-client-secret","environment":"gcc_high"}
   ```

   **Cisco Webex:**
   ```
   App: enterprise_uc_health_monitor
   Username: webex_api_config
   Password: {"access_token":"your-access-token","org_id":"your-org-id","environment":"government"}
   ```

   **ThousandEyes:**
   ```
   App: enterprise_uc_health_monitor
   Username: thousandeyes_api_config
   Password: {"api_token":"your-api-token","account_group_id":"your-account-group-id"}
   ```

   **Cisco CUCM:**
   ```
   App: enterprise_uc_health_monitor
   Username: cucm_api_config
   Password: {"servers":["cucm-server1.domain.com","cucm-server2.domain.com"],"username":"splunk_monitor","password":"your-password"}
   ```

### 5. Configure Data Collection

#### A. Set Up Data Inputs

1. **Navigate to Data Inputs**
   - Go to **Settings** > **Data inputs**
   - Click **Scripts**

2. **Enable Data Collection Scripts**
   - Enable `teams_api.py` - Set interval: 300 seconds (5 minutes)
   - Enable `webex_api.py` - Set interval: 300 seconds (5 minutes)
   - Enable `thousandeyes_api.py` - Set interval: 180 seconds (3 minutes)
   - Enable `cucm_api.py` - Set interval: 120 seconds (2 minutes)
   - Enable `unified_health_monitor.py` - Set interval: 60 seconds (1 minute)

3. **Configure Index Assignment**
   - Source type: `uc_health_monitor`
   - Index: `main` (or create dedicated index)
   - Host: Your Splunk server hostname

#### B. Verify Data Collection

1. **Check Data Ingestion**
   ```spl
   index=main sourcetype=uc_health_monitor earliest=-15m
   | stats count by source, data_type
   ```

2. **Validate API Connections**
   ```spl
   index=main sourcetype=uc_health_monitor log_level=ERROR earliest=-1h
   | table _time, source, message, error_details
   ```

### 6. Dashboard Configuration

#### A. Access the App
1. Navigate to **Apps** > **Enterprise UC Health Monitor**
2. The **Unified Dashboard** should load automatically
3. Verify all platforms show data within 10-15 minutes

#### B. Customize Thresholds
1. Edit the macros in **Settings** > **Advanced search** > **Search macros**
2. Adjust alert thresholds based on your environment:
   - `teams_quality_threshold`: Default 1.5 (MOS degradation)
   - `webex_performance_threshold`: Default 80% (CPU/memory)
   - `thousandeyes_alert_threshold`: Default 100ms (response time)
   - `cucm_health_threshold`: Default 75% (system resources)

#### C. Configure Alerting
1. Go to **Settings** > **Searches, reports, and alerts**
2. Enable the pre-configured saved searches:
   - Teams Call Quality Monitoring
   - Webex Meeting Performance Alert
   - ThousandEyes Network Performance Alert
   - CUCM System Health Alert
   - Unified Health Dashboard Summary

### 7. Verification and Testing

#### A. Test Individual Platform Data
```spl
# Test Teams data collection
index=main sourcetype=uc_health_monitor source="*teams_api*" earliest=-30m
| head 10

# Test Webex data collection
index=main sourcetype=uc_health_monitor source="*webex_api*" earliest=-30m
| head 10

# Test ThousandEyes data collection  
index=main sourcetype=uc_health_monitor source="*thousandeyes_api*" earliest=-30m
| head 10

# Test CUCM data collection
index=main sourcetype=uc_health_monitor source="*cucm_api*" earliest=-30m
| head 10
```

#### B. Verify Health Scoring
```spl
# Check unified health score calculation
| `unified_health_score`
| table _time, platform, health_score, status
```

#### C. Test Alerting
```spl
# Simulate a threshold breach to test alerting
| makeresults 
| eval response_time=150, platform="thousandeyes" 
| eval alert_triggered=if(response_time>100, "true", "false")
```

## Troubleshooting

### Common Issues

#### 1. Authentication Failures
- **Symptoms**: No data appearing, authentication errors in logs
- **Solutions**:
  - Verify API credentials are correctly stored in Splunk passwords
  - Check that API tokens haven't expired
  - Ensure proper permissions are granted in each platform
  - For Teams GCC High: Verify you're using the correct endpoints (.us domains)

#### 2. Network Connectivity
- **Symptoms**: Timeout errors, connection refused
- **Solutions**:
  - Test connectivity from Splunk server to API endpoints
  - Check firewall rules and proxy settings
  - Verify DNS resolution for government cloud endpoints
  - For CUCM: Ensure port 8443 is accessible

#### 3. Data Not Appearing
- **Symptoms**: Dashboards show no data
- **Solutions**:
  - Check that data inputs are enabled and running
  - Verify index and sourcetype configuration
  - Look for Python import errors in splunkd.log
  - Ensure Python dependencies are installed

#### 4. Performance Issues
- **Symptoms**: Slow dashboard loading, search timeouts
- **Solutions**:
  - Reduce data collection frequency if needed
  - Add more indexers for high-volume environments
  - Optimize SPL queries in dashboards
  - Consider data model acceleration

### Log Locations

- **Splunk Logs**: `$SPLUNK_HOME/var/log/splunk/splunkd.log`
- **Python Script Logs**: Check for Python errors in splunkd.log
- **App-Specific Logs**: Look for `uc_health_monitor` entries

### Support Contacts

For technical support:
- **Splunk Issues**: Contact your Splunk administrator or support
- **API Access Issues**: Contact your platform administrators:
  - Microsoft Teams: Azure AD administrator
  - Webex: Control Hub administrator  
  - ThousandEyes: Account administrator
  - CUCM: System administrator

## Security Considerations

### FedRAMP Compliance
- All API connections use TLS encryption
- Credentials are stored in Splunk's encrypted password storage
- Government cloud endpoints are used where available
- Data residency requirements are maintained

### Network Security
- Implement network segmentation between Splunk and UC platforms
- Use dedicated service accounts with minimal required permissions
- Enable audit logging for all API access
- Regularly rotate API keys and credentials

### Data Privacy
- Call detail records are anonymized where possible
- Personal information is filtered from logs
- Data retention policies align with organizational requirements
- Regular security assessments are recommended

## Advanced Configuration

### High Availability Setup
- Deploy Universal Forwarders on multiple servers for redundancy
- Configure load balancing for API calls
- Set up search head clustering for dashboard availability
- Implement indexer clustering for data redundancy

### Custom Integrations
- Extend data collection to additional UC platforms
- Modify health scoring algorithms for your environment
- Create custom dashboards for specific use cases
- Integrate with external ticketing systems

### Performance Tuning
- Adjust collection intervals based on environment size
- Implement data model acceleration for faster searches
- Use summary indexing for historical reporting
- Configure appropriate retention policies

This comprehensive setup ensures reliable, secure monitoring of your unified communications infrastructure while maintaining FedRAMP compliance requirements.
