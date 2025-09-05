# Shorty - URL Shortener CLI

A simple command-line URL shortener with MySQL storage and Redis caching.

## Features

- Shorten long URLs to short codes
- Cache results in Redis for fast retrieval
- Track click statistics
- Simple CLI interface

## Prerequisites

- Python 3.7+
- MySQL Server
- Redis (optional, for caching)

## Installation

1. Clone the repository and navigate to the project directory:
```bash
cd shorturl
```

2. Run the installation script:
```bash
./install.sh
```

3. Edit `.env` file with your database credentials:
```bash
DATABASE_HOST=localhost
DATABASE_PORT=3306
DATABASE_USER=root
DATABASE_PASSWORD=your_password
DATABASE_NAME=shorturl

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
```

## Usage

Activate the virtual environment:
```bash
source venv/bin/activate
```

### Shorten a URL:
```bash
shorty shorten https://www.example.com
# Output: aBcD3f [NEW]
```

### Expand a short URL (increments click count):
```bash
shorty expand aBcD3f
# Output: https://www.example.com
```

### View statistics for a short URL:
```bash
shorty stats aBcD3f
# Output:
# Short Code: aBcD3f
# Original URL: https://www.example.com
# Clicks: 5
# Created: 2024-01-15 10:30:00
```

### Show help:
```bash
shorty --help
```

## How It Works

1. When you provide a URL, the system first checks Redis cache
2. If not in cache, it checks the MySQL database for existing short code
3. If the URL is new, it generates a unique short code using Hashids
4. The mapping is stored in MySQL and cached in Redis
5. Subsequent requests for the same URL return the cached short code

## Database Schema

The system creates a `urls` table with the following structure:
- `id`: Primary key
- `short_code`: Unique short identifier
- `original_url`: The full original URL
- `clicks`: Click counter
- `created_at`: Timestamp of creation

## Database Management

### Using the Database Utility Script

The project includes `db_utils.py` for database inspection and management:

```bash
# List recent URLs (default 10)
python db_utils.py list-urls

# List more URLs
python db_utils.py list-urls --limit 20

# Show database statistics
python db_utils.py stats

# Search for specific URLs
python db_utils.py search google

# Get details for a specific short code
python db_utils.py details aBcD3f

# Clear all URLs (with confirmation)
python db_utils.py clear
```

### Direct MySQL Queries

Connect to MySQL directly:

```bash
mysql -u root -p
USE shorturl;

# View all URLs
SELECT * FROM urls;

# View recent entries
SELECT * FROM urls ORDER BY created_at DESC LIMIT 10;

# Search for specific URL
SELECT * FROM urls WHERE original_url LIKE '%google%';

# See most clicked URLs
SELECT short_code, original_url, clicks FROM urls ORDER BY clicks DESC LIMIT 10;
```

### Redis Cache Inspection

```bash
# Connect to Redis
redis-cli

# List all keys
KEYS *

# Get a specific URL mapping
GET "url:hashvalue"

# Get short code details
GET "short:aBcD3f"

# Check cache size
DBSIZE

# Clear Redis cache
FLUSHDB
```