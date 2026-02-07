# FFN Extranat API

FastAPI REST API for accessing FFN Extranet swimming data.

## Features

- Search clubs and swimmers
- Get swimmer performances (best or all)
- Get season results for clubs
- Calculate performance ratings (cotation)
- Find best team for competitions
- List available swim types

## Installation

```bash
pip install -r requirements.txt
```

## Running the API

```bash
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Clubs
- `GET /clubs/search?q={query}` - Search clubs by name (min 4 characters)

### Swimmers
- `GET /swimmers/search?q={query}` - Search swimmers by name (min 4 characters)
- `GET /swimmers/{iuf}/performances` - Get best performances for a swimmer
- `GET /swimmers/{iuf}/performances/all` - Get all performances for a swimmer

### Seasons
- `GET /seasons/{club_id}/{year}` - Get season results for a club

### Swims
- `GET /swims/list` - List all available swim types

### Ratings
- `POST /ratings/calculate` - Calculate performance ratings

### Teams
- `POST /teams/search` - Find best team for competition

## Development

Based on the original [extranatapi](https://gitlab.com/doudoux-g/extranatapi) CLI tool.

## Author

**Helarbi**

FastAPI conversion and REST API implementation.
