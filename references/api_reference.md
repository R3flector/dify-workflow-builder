# API Reference

APIs for interacting with Dify workflows programmatically.

## Console API (Internal, Undocumented)

Used for managing apps and DSL import/export. Requires authentication via console login.

### Authentication

```
POST /console/api/login
Content-Type: application/json

{"email": "admin@example.com", "password": "password"}

Response: {"access_token": "...", "refresh_token": "..."}
```

Use `Authorization: Bearer {access_token}` for subsequent requests.

### List Applications

```
GET /console/api/apps?page=1&limit=30

Response: {
  "data": [
    {
      "id": "app-uuid",
      "name": "My Workflow",
      "mode": "advanced-chat",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 100,
  "page": 1
}
```

### Import DSL

Two-step process:

**Step 1: Upload DSL**
```
POST /console/api/apps/imports
Content-Type: multipart/form-data

Fields:
  - file: workflow.yml (file upload)
  - mode: "yaml-content" | "yaml-url"
  - name: "My Workflow" (optional override)
```

Response includes an import ID.

**Step 2: Confirm Import**
```
POST /console/api/apps/imports/{import_id}/confirm
```

### Export DSL

```
GET /console/api/apps/{app_id}/export?include_secret=true

Response: YAML string (the DSL file content)
```

**Note:** `include_secret=true` includes encrypted credentials. `dataset_ids` in knowledge-retrieval nodes are always AES-CBC encrypted in exports.

### Update Workflow Graph

```
POST /console/api/apps/{app_id}/workflows/draft
Content-Type: application/json

{
  "graph": {
    "nodes": [...],
    "edges": [...],
    "viewport": {"x": 0, "y": 0, "zoom": 1}
  },
  "features": {...},
  "environment_variables": [...],
  "conversation_variables": [...]
}
```

## App API (Public, Documented)

Official API for running workflows. Requires API key from the app settings.

### Run Workflow

```
POST /v1/workflows/run
Authorization: Bearer {api_key}
Content-Type: application/json

{
  "inputs": {
    "query": "user input text",
    "file_variable": [{"type": "image", "transfer_method": "remote_url", "url": "..."}]
  },
  "response_mode": "blocking" | "streaming",
  "user": "user-identifier"
}
```

**response_mode:**
- `blocking`: Wait for complete result, return full response
- `streaming`: Return SSE stream with incremental results

### Get Workflow Run Status

```
GET /v1/workflows/run/{workflow_run_id}
Authorization: Bearer {api_key}
```

### Stop Workflow Run

```
POST /v1/workflows/run/{workflow_run_id}/stop
Authorization: Bearer {api_key}
Content-Type: application/json

{"user": "user-identifier"}
```

### Get Workflow Logs

```
GET /v1/workflows/logs?page=1&limit=20
Authorization: Bearer {api_key}
```

## Chat API (for advanced-chat mode)

```
POST /v1/chat-messages
Authorization: Bearer {api_key}
Content-Type: application/json

{
  "query": "Hello",
  "inputs": {},
  "response_mode": "streaming",
  "user": "user-id",
  "conversation_id": ""          # Empty for new conversation
}
```

### Get Conversation History

```
GET /v1/messages?conversation_id={id}&limit=20
Authorization: Bearer {api_key}
```

## MCP Integration (v1.6+)

### Dify as MCP Client
Connect external MCP servers as tool providers in Dify.
Configure in Settings → Model Provider → MCP Server.

### Dify as MCP Server
Publish Dify workflows/agents as MCP endpoints for external LLM applications.
Available via plugin: `langgenius/mcp-server`

### Third-Party MCP Servers
- `gotoolkits/mcp-difyworkflow-server` — Run Dify workflows via MCP
- `YanxingLiu/dify-mcp-server` — Expose Dify tools via MCP

## Important Notes

- **No public API for DSL import/export** (GitHub Issue #27795, closed as "Not Planned")
- Console API is internal and may change without notice
- API keys are scoped to individual apps
- Rate limiting applies to all API endpoints
- File uploads in workflow inputs use the `transfer_method` field: `"local_file"` (upload first) or `"remote_url"`
