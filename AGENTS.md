# AGENTS.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

FastAPI REST API wrapper around the French Swimming Federation (FFN) Extranet. Scrapes and exposes swimming data through clean REST endpoints.

## Running the API

```bash
# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn app.main:app --reload

# Or use the convenience script
./run.sh
```

API documentation available at:
- http://localhost:8000/docs (Swagger UI)
- http://localhost:8000/redoc (ReDoc)

## Architecture

### Two-Layer Design

1. **FastAPI Layer** (`app/`)
   - `main.py` - FastAPI app initialization, CORS, router registration
   - `models.py` - Pydantic request/response models
   - `dependencies.py` - Dependency injection (singleton Wrapper and Cotation instances)
   - `routers/` - REST endpoint handlers (clubs.py, swimmers.py, teams.py)

2. **Business Logic Layer** (`extranatapi/`)
   - `wrapper.py` - Core scraping logic for FFN Extranet
   - `base.py` - Base classes for data objects and collections
   - `nageur.py` - Swimmer and swim performance models
   - `location.py` - Club, Department, Region models
   - `cotation.py` - Performance rating calculations
   - `saison.py` / `competition.py` - Season and competition models
   - `data/` - CSV files with rating tables and coefficients

### Data Flow

Request → Router → Dependency (Wrapper/Cotation) → Scrape FFN/Calculate → Domain Models → Pydantic Models → JSON Response

## FFN Extranet Integration

### Available APIs (from FFN)

- **Search API**: `https://ffn.extranat.fr/webffn/_recherche.php`
  - `?go=resultsClub&idrch={query}` - Search clubs
  - `?go=ind&idrch={query}` - Search swimmers
- **Competition API**: `https://ffn.extranat.fr/webffn/competitions.php`
- **Performance API**: `https://ffn.extranat.fr/webffn/nat_recherche.php`

### Deprecated Endpoints

The following FFN endpoints are NO LONGER AVAILABLE (404):
- `structures.php` (regions/departments/clubs hierarchy)
- `recherche_structures.php`

Do NOT attempt to implement features using these endpoints.

## Key Implementation Details

### Dependency Injection Pattern

The `Wrapper` and `Cotation` instances are singletons using `@lru_cache()` in `app/dependencies.py`. This ensures:
- Only one scraping session per application lifecycle
- Shared state across requests
- Performance optimization

### Response Model Simplification

Search endpoints return simplified models because FFN search APIs have limited data:
- `ClubSearchResponse` - Only idclub and name (no department info)
- `NageurSearchResponse` - Only name, iuf, and sexe (no birthdate/age/nationality)

Full details are available through dedicated endpoints:
- `/swimmers/{iuf}/performances` for complete swimmer data
- `/seasons/{club_id}/{year}` for complete season data

### Cotation (Rating) System

Located in `extranatapi/cotation.py` with CSV data in `extranatapi/data/`:
- `ffnex_table_cotation.csv` - Performance rating lookup table
- `ffnex_coefficients_rajeunissement.csv` - Age coefficients for masters
- `ffnex_coefficients_rajeunissement_relais_mixtes.csv` - Mixed relay coefficients

Swim types mapped in `COTATION_DAMES`, `COTATION_MESSIEURS`, `COTATION_MIXTE` dictionaries.

### Adding New Endpoints

1. Create Pydantic models in `app/models.py`
2. Add router in `app/routers/` with appropriate dependency injection
3. Register router in `app/main.py`
4. Use existing `extranatapi/wrapper.py` methods or add new scraping logic there

### Modifying Scraping Logic

All FFN scraping is in `extranatapi/wrapper.py`:
- Uses `urllib.request.urlopen()` for HTTP requests
- Uses BeautifulSoup for HTML parsing
- Returns domain model objects (not Pydantic models)
- Domain models have `.to_json_data()` methods but routers should convert to Pydantic

## Testing API Endpoints

Use curl examples from EXAMPLES.md or interactive docs at `/docs`.

Minimum query length is 4 characters for search endpoints (enforced by FFN API).

## Domain Model Conventions

- All domain models inherit from `ExtranatObject` in `base.py`
- Collections use `ExtranatObjectCollection` for iterable behavior
- Properties use `self.convertstr()` which returns "na" for None values
- Models have multiple output formats: `to_json_data()`, `to_stdcolumn()`, `to_array()`

Only `to_json_data()` is used by the FastAPI layer; other formats are legacy from the original CLI tool.
