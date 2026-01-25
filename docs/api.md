# API Documentation

The StockInsight backend provides a RESTful API for report generation and configuration.

## Base URL
`http://localhost:5000` (default local)

## Endpoints

### 1. Generate Report
Triggers the full research workflow for a given ticker.

- **URL**: `/api/report`
- **Method**: `POST`
- **Content-Type**: `application/json`

**Request Body**
```json
{
  "ticker": "RELIANCE.NS",
  "provider": "openai" // Optional override
}
```

**Response (Success - 200)**
```json
{
  "status": "success",
  "data": {
    "ticker": "RELIANCE.NS",
    "company_name": "Reliance Industries Ltd",
    "report": {
      "summary": "...",
      "pros_cons": { ... },
      "financial_analysis": "...",
      "risk_assessment": "..."
    },
    "generated_at": "2023-10-27T10:00:00Z"
  }
}
```

### 2. Get Cached Report
Retrieves a previously generated report if available.

- **URL**: `/api/report/<ticker>`
- **Method**: `GET`

**Response**
Returns the same structure as the Generate Report endpoint. Returns `404` if no report is found.

### 3. Manage Providers
Configure the active LLM provider.

- **URL**: `/api/settings`
- **Method**: `POST`

**Request Body**
```json
{
  "provider": "gemini",
  "api_key": "optional-update",
  "model": "gemini-1.5-pro"
}
```

### 4. Health Check
Simple heartbeat endpoint.

- **URL**: `/api/health`
- **Method**: `GET`

**Response**
```json
{
  "status": "online",
  "version": "1.0.0"
}
```
