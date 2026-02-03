### Healthcheck
`curl http://localhost:8000/api/v1/health`

### Test gemini outfit breakdown with image URL 
```
curl -s -X POST http://localhost:8000/api/v1/search -H "Content-Type: application/json" -d '{"image_url": "https://media.gq.com/photos/5ff3677d551b63470262bbe7/master/w_1600,c_limit/1230411944"}' | jq
```

### 