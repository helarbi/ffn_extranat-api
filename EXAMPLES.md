# API Usage Examples

## Health Check

```bash
curl http://localhost:8000/health
```

## Search Clubs

```bash
# Search for clubs containing "paris"
curl "http://localhost:8000/clubs/search?q=paris"
```

## Search Swimmers

```bash
# Search for swimmers by name
curl "http://localhost:8000/swimmers/search?q=dupont"
```

## Get Swimmer Performances

```bash
# Get best performances for a swimmer by IUF
curl "http://localhost:8000/swimmers/123456/performances"

# Get all performances for a swimmer
curl "http://localhost:8000/swimmers/123456/performances/all"
```

## Get Season Results

```bash
# Get season results for a club
curl "http://localhost:8000/seasons/1234/2023"
```

## List Available Swim Types

```bash
curl "http://localhost:8000/swims/list"
```

## Calculate Performance Ratings

```bash
# Calculate ratings (standard)
curl -X POST "http://localhost:8000/ratings/calculate" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "nageur": "John Doe",
      "annee": "2000",
      "age": 24,
      "iuf": "123456",
      "sexe": "M",
      "bassin": "50",
      "nage": "50 NL",
      "temps": "25.50"
    }
  ]'

# Calculate ratings with master coefficients
curl -X POST "http://localhost:8000/ratings/calculate?master=true" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "nageur": "Jane Smith",
      "annee": "1985",
      "age": 39,
      "iuf": "654321",
      "sexe": "F",
      "bassin": "25",
      "nage": "100 NL",
      "temps": "01:02.34"
    }
  ]'
```

## Interactive API Documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive documentation where you can test all endpoints directly in your browser.
