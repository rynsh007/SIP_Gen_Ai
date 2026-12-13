# Quest FastAPI Backend

A small FastAPI backend implementing:
- `POST /quests` — creates a quest with `hearts` validated between `1` and `3`
- `GET /quests/{quest_id}` — returns a success response (`200 OK`) for an existing quest, or `404 Not Found` for an unknown ID
- Built-in web frontend at `GET /` and explicit CLI commands for testing

## 1. Run the Server

```powershell
.venv\Scripts\uvicorn.exe main:app --reload
```

Once running:
- **Test Frontend UI**: http://127.0.0.1:8000
- **Interactive API Docs (Swagger)**: http://127.0.0.1:8000/docs

## 2. Explicit CLI Commands to Test (PowerShell)

### Create a quest (`POST /quests`, valid hearts 1-3 -> `201 Created`)
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/quests `
  -ContentType "application/json" `
  -Body '{"title":"Find the Relic","description":"Search the ancient ruins","hearts":3}'
```

### Validate hearts out of range (e.g. `4` -> `422 Unprocessable Entity`)
```powershell
try {
  Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/quests `
    -ContentType "application/json" `
    -Body '{"title":"Too Hard","hearts":4}'
} catch {
  $_.Exception.Response.StatusCode.value__
  $_.ErrorDetails.Message
}
```

### Get an existing quest (`GET /quests/1` -> `200 OK`)
```powershell
curl.exe -i http://127.0.0.1:8000/quests/1
```

### Get an unknown quest ID (`GET /quests/999` -> `404 Not Found`)
```powershell
curl.exe -i http://127.0.0.1:8000/quests/999
```

## 3. Run Automated Tests

```powershell
.venv\Scripts\pytest.exe -v
```
