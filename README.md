# URL Shortener

A minimal URL shortener built with Flask.

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Visit http://localhost:5000

## API Usage

**Shorten URL:**
```bash
curl -X POST http://localhost:5000/shorten -H "Content-Type: application/json" -d "{\"url\":\"https://example.com\"}"
```

**Access shortened URL:**
```
http://localhost:5000/{short_code}
```
