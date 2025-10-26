# PII Tokenizer

A Python utility for detecting and tokenizing Personally Identifiable Information (PII) using Azure Language Service. Replaces sensitive data with consistent, reversible tokens while maintaining a persistent mapping database.

## Features

- **PII Detection**: Uses Azure AI Language Service to identify emails, phone numbers, names, and more
- **Consistent Tokenization**: Same PII always gets the same token across multiple documents
- **Persistent Mapping**: SQLite database stores token-to-original mappings for detokenization
- **Batch Processing**: Efficiently process multiple records
- **Reversible**: Detokenize text back to original values
- **Statistics**: Track tokenization metrics by entity type

## Prerequisites

- Python 3.8+
- Azure Language Service resource (with PII Detection capability)
- Azure subscription

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd pii-tokenizer
```

### 2. Create virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate  # On Windows
source .venv/bin/activate  # On macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Azure credentials

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Get your Azure credentials:
   - Go to [Azure Portal](https://portal.azure.com/)
   - Navigate to your Language Service resource
   - Copy the **Endpoint** and **API Key** from Keys and Endpoint section

3. Update `.env` with your credentials:
   ```
   AZURE_ENDPOINT=https://your-region.api.cognitive.microsoft.com/
   AZURE_API_KEY=your-actual-api-key
   ```

## Usage

### Basic Tokenization

```python
from pii_tokenizer import PIITokenizer

tokenizer = PIITokenizer()

text = "Contact John at john@example.com or 555-1234"
tokenized, entities = tokenizer.tokenize(text)

print(tokenized)
# Output: Contact TOKEN_PERSON_abc123 at TOKEN_EMAIL_def456 or TOKEN_PHONENUMBER_ghi789
```

### Detokenization

```python
original = tokenizer.detokenize(tokenized)
print(original)
# Output: Contact John at john@example.com or 555-1234
```

### Get Statistics

```python
stats = tokenizer.get_stats()
print(f"Total tokens: {stats['total_tokens']}")
print(f"By type: {stats['by_type']}")
```

## Running Tests

```bash
# Basic test
python test_basic.py

# Advanced batch processing test
python test_advanced.py
```

## Security

⚠️ **Important**: Never commit your `.env` file or API keys to version control.

- `.env` is listed in `.gitignore` and will not be committed
- Always use environment variables for sensitive credentials
- Rotate your API keys regularly
- Use `.env.example` as a template for new developers

## Database

The tokenizer uses SQLite to store token mappings:
- `tokens.db` - Local database file (gitignored)
- Stores: original values, tokens, entity types, confidence scores, timestamps
- Indexed for fast lookups

## API Reference

### `PIITokenizer()`

Initializes the tokenizer and database.

### `tokenize(text: str, verbose: bool = True) -> Tuple[str, List[Dict]]`

Detects and tokenizes PII in text.

**Parameters:**
- `text`: Input text containing PII
- `verbose`: Print progress messages (default: True)

**Returns:**
- `tokenized_text`: Text with PII replaced by tokens
- `entities`: List of detected entities with metadata

### `detokenize(tokenized_text: str, verbose: bool = True) -> str`

Converts tokens back to original values.

### `get_stats() -> Dict`

Returns tokenization statistics.

## Supported Entity Types

- Person names
- Email addresses
- Phone numbers
- IP addresses
- URLs
- Social Security numbers
- Credit card numbers
- And more (depends on Azure Language Service model)

## Limitations

- Requires active Azure subscription
- API calls incur costs based on Azure pricing
- Detokenization only works for tokens in the database
- Text replacement is position-based (offsets must be accurate)

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues or questions:
- Check [Azure Language Service docs](https://learn.microsoft.com/en-us/azure/cognitive-services/language-service/)
- Open an issue on GitHub
- Contact the maintainers