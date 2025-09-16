# Development Guide

This guide covers setting up a development environment, understanding the codebase architecture, and contributing to the Payments API project.

## Table of Contents

- [Development Setup](#development-setup)
- [Architecture Overview](#architecture-overview)
- [Code Structure](#code-structure)
- [Adding New Features](#adding-new-features)
- [Testing](#testing)
- [Code Quality](#code-quality)
- [Debugging](#debugging)

## Development Setup

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Git
- IDE with Python support (VS Code, PyCharm, etc.)

### Local Development Environment

1. **Clone the Repository**:
   ```bash
   git clone <repository-url>
   cd payments-api
   ```

2. **Create Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

4. **Set Up Environment Variables**:
   ```bash
   cp env.example .env
   # Edit .env with your development configuration
   ```

5. **Run the Application**:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Docker Development

1. **Build and Run with Docker**:
   ```bash
   docker-compose up --build
   ```

2. **Access the Application**:
   - API: http://localhost:8005
   - Health Check: http://localhost:8005/health
   - API Documentation: http://localhost:8005/docs

### IDE Configuration

#### VS Code

Create `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true,
    "python.testing.pytestArgs": ["tests/"]
}
```

#### PyCharm

1. Open project in PyCharm
2. Configure Python interpreter to use virtual environment
3. Enable code inspection and formatting
4. Set up run configurations for development

## Architecture Overview

### SOLID Principles Implementation

The project follows SOLID principles for maintainable and extensible code:

#### Single Responsibility Principle (SRP)
- Each class has a single responsibility
- `PaymentWebhookHandler` only handles payment webhooks
- `MercadoPagoHandler` only manages MercadoPago integration

#### Open/Closed Principle (OCP)
- Open for extension, closed for modification
- New webhook handlers can be added without modifying existing code
- New payment providers can be added by implementing the `PaymentService` interface

#### Liskov Substitution Principle (LSP)
- All webhook handlers implement the same interface
- Payment services are interchangeable
- Subclasses can replace their base classes

#### Interface Segregation Principle (ISP)
- Interfaces are focused and specific
- `PaymentService` only contains payment-related methods
- `WebhookHandler` only contains webhook processing methods

#### Dependency Inversion Principle (DIP)
- High-level modules don't depend on low-level modules
- Both depend on abstractions
- Dependencies are injected rather than instantiated

### Design Patterns

#### Strategy Pattern
```python
# Different payment providers implement the same interface
class MercadoPagoPaymentService(PaymentService):
    def update_payment_status(self, payment_id: str) -> Any:
        # MercadoPago-specific implementation
        pass

class StripePaymentService(PaymentService):
    def update_payment_status(self, payment_id: str) -> Any:
        # Stripe-specific implementation
        pass
```

#### Factory Pattern
```python
# Webhook handlers are registered and selected dynamically
class WebhookProcessor:
    def process_webhook(self, webhook_data: WebhookData) -> Dict[str, Any]:
        for handler in self.handlers.values():
            if handler.can_handle(webhook_data):
                return handler.process(webhook_data)
```

#### Dependency Injection
```python
# Services are injected rather than instantiated
class PaymentWebhookHandler(WebhookHandler):
    def __init__(self, payment_service: PaymentService):
        self.payment_service = payment_service
```

## Code Structure

### Project Layout

```
payments-api/
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── Dockerfile                # Container configuration
├── docker-compose.yml        # Multi-container setup
├── start.sh                  # Container startup script
├── env.example              # Environment variables template
├── models/                  # Data models and interfaces
│   ├── io/
│   │   ├── payment.py       # Payment request models
│   │   └── webhook.py       # Webhook data models and interfaces
│   └── payments.py          # Payment domain models
├── handlers/                # Business logic handlers
│   ├── mp_handler.py        # MercadoPago integration
│   └── webhook_handlers.py  # Webhook processing handlers
├── services/                # Service layer implementations
│   ├── payment_service.py   # Payment service implementations
│   └── webhook_service.py   # Webhook orchestration service
├── routers/                 # API route definitions
│   └── mp_router.py         # MercadoPago routes
├── utils/                   # Utility functions and constants
│   └── constants.py         # Application constants
└── docs/                    # Documentation
    ├── API.md              # API documentation
    ├── DEPLOYMENT.md       # Deployment guide
    └── DEVELOPMENT.md      # This file
```

### Key Components

#### Models (`models/`)

**Purpose**: Define data structures and interfaces

**Key Files**:
- `io/payment.py`: Payment request/response models
- `io/webhook.py`: Webhook data models and service interfaces

**Example**:
```python
class WebhookData(BaseModel):
    """Base model for webhook data"""
    action: str
    api_version: str
    data: Dict[str, Any]
    date_created: datetime
    id: int
    live_mode: bool
    type: str
    user_id: str
```

#### Handlers (`handlers/`)

**Purpose**: Implement business logic for specific integrations

**Key Files**:
- `mp_handler.py`: MercadoPago API integration
- `webhook_handlers.py`: Webhook processing logic

**Example**:
```python
class PaymentWebhookHandler(WebhookHandler):
    def can_handle(self, webhook_data: WebhookData) -> bool:
        return webhook_data.type == "payment"
    
    def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
        # Process payment webhook
        pass
```

#### Services (`services/`)

**Purpose**: Orchestrate business logic and manage dependencies

**Key Files**:
- `payment_service.py`: Payment provider implementations
- `webhook_service.py`: Webhook processing orchestration

**Example**:
```python
class WebhookService:
    def __init__(self, payment_service: PaymentService = None):
        self.payment_service = payment_service or MercadoPagoPaymentService()
        self._register_handlers()
```

#### Routers (`routers/`)

**Purpose**: Define API endpoints and handle HTTP requests

**Key Files**:
- `mp_router.py`: MercadoPago-related endpoints

**Example**:
```python
@router.post("/webhook")
async def mercadopago_webhook(request: Request):
    # Process webhook request
    pass
```

## Adding New Features

### Adding a New Webhook Type

1. **Create Handler**:
   ```python
   # handlers/webhook_handlers.py
   class SubscriptionWebhookHandler(WebhookHandler):
       def can_handle(self, webhook_data: WebhookData) -> bool:
           return webhook_data.type == "subscription"
       
       def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
           # Implement subscription logic
           pass
   ```

2. **Register Handler**:
   ```python
   # services/webhook_service.py
   def _register_handlers(self):
       self.processor.register_handler(SubscriptionWebhookHandler())
   ```

3. **Test Implementation**:
   ```python
   # Test the new handler
   webhook_data = WebhookData(type="subscription", ...)
   result = webhook_service.process_webhook(webhook_data)
   ```

### Adding a New Payment Provider

1. **Implement PaymentService**:
   ```python
   # services/payment_service.py
   class StripePaymentService(PaymentService):
       def __init__(self, api_key: str):
           self.api_key = api_key
       
       def update_payment_status(self, payment_id: str) -> Any:
           # Implement Stripe logic
           pass
   ```

2. **Use in Application**:
   ```python
   # In your application
   webhook_service = WebhookService(StripePaymentService(api_key))
   ```

### Adding New API Endpoints

1. **Define Route**:
   ```python
   # routers/mp_router.py
   @router.get("/payments/{payment_id}")
   async def get_payment(payment_id: str):
       # Implement endpoint logic
       pass
   ```

2. **Add to Main App**:
   ```python
   # main.py
   app.include_router(mp_router.router)
   ```

## Testing

### Unit Testing

Create test files in a `tests/` directory:

```python
# tests/test_webhook_handlers.py
import pytest
from handlers.webhook_handlers import PaymentWebhookHandler
from models.io.webhook import WebhookData
from services.payment_service import MockPaymentService

class TestPaymentWebhookHandler:
    def test_can_handle_payment_webhook(self):
        handler = PaymentWebhookHandler(MockPaymentService())
        webhook_data = WebhookData(type="payment", ...)
        
        assert handler.can_handle(webhook_data) == True
    
    def test_process_payment_webhook(self):
        handler = PaymentWebhookHandler(MockPaymentService())
        webhook_data = WebhookData(type="payment", data={"id": "123"})
        
        result = handler.process(webhook_data)
        
        assert result["status"] == "success"
        assert result["payment_id"] == "123"
```

### Integration Testing

```python
# tests/test_integration.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_payment():
    response = client.post("/mp/create_payment", json={
        "title": "Test Product",
        "price": 100.0,
        "quantity": 1,
        "notification_url": "https://example.com/webhook"
    })
    assert response.status_code == 200
    assert "init_point" in response.json()
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_webhook_handlers.py

# Run with verbose output
pytest -v
```

### Test Configuration

Create `pytest.ini`:
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

## Code Quality

### Linting

#### Pylint Configuration

Create `.pylintrc`:
```ini
[MASTER]
load-plugins=pylint_django

[MESSAGES CONTROL]
disable=missing-docstring,too-few-public-methods

[FORMAT]
max-line-length=100

[DESIGN]
max-args=5
max-locals=10
max-returns=6
max-branches=12
```

#### Flake8 Configuration

Create `.flake8`:
```ini
[flake8]
max-line-length = 100
exclude = venv,__pycache__,migrations
ignore = E203,W503
```

### Formatting

#### Black Configuration

Create `pyproject.toml`:
```toml
[tool.black]
line-length = 100
target-version = ['py311']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | venv
  | _build
  | buck-out
  | build
  | dist
)/
'''
```

#### Pre-commit Hooks

Create `.pre-commit-config.yaml`:
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
      - id: black
        language_version: python3.11

  - repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
      - id: flake8

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.2.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
```

Install pre-commit:
```bash
pip install pre-commit
pre-commit install
```

### Type Checking

#### MyPy Configuration

Create `mypy.ini`:
```ini
[mypy]
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
disallow_incomplete_defs = True
check_untyped_defs = True
disallow_untyped_decorators = True
no_implicit_optional = True
warn_redundant_casts = True
warn_unused_ignores = True
warn_no_return = True
warn_unreachable = True
strict_equality = True
```

Run type checking:
```bash
mypy .
```

## Debugging

### Local Debugging

#### VS Code Debug Configuration

Create `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/main.py",
            "console": "integratedTerminal",
            "justMyCode": true,
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        }
    ]
}
```

#### PyCharm Debug Configuration

1. Go to Run → Edit Configurations
2. Add new Python configuration
3. Set script path to `main.py`
4. Set environment variables
5. Enable debug mode

### Logging

#### Development Logging

```python
import logging
import sys

# Configure logging for development
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log')
    ]
)

logger = logging.getLogger(__name__)
```

#### Structured Logging

```python
import structlog

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
```

### Debugging Webhooks

#### Local Webhook Testing

1. **Install ngrok**:
   ```bash
   npm install -g ngrok
   ```

2. **Expose local server**:
   ```bash
   ngrok http 8005
   ```

3. **Use ngrok URL in MercadoPago**:
   - Set webhook URL to `https://your-ngrok-url.ngrok.io/mp/webhook`

4. **Monitor webhook delivery**:
   ```bash
   # In another terminal
   curl -X POST http://localhost:8005/mp/webhook \
     -H "Content-Type: application/json" \
     -d '{"type": "payment", "data": {"id": "123"}}'
   ```

#### Webhook Debugging Tools

```python
# Add to webhook handler for debugging
import json

def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
    logger.info(f"Processing webhook: {webhook_data.type}")
    logger.debug(f"Webhook data: {json.dumps(webhook_data.dict(), indent=2)}")
    
    try:
        # Process webhook
        result = self._process_webhook(webhook_data)
        logger.info(f"Webhook processed successfully: {result}")
        return result
    except Exception as e:
        logger.error(f"Webhook processing failed: {e}", exc_info=True)
        raise
```

### Performance Debugging

#### Profiling

```python
import cProfile
import pstats

def profile_function(func):
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        result = func(*args, **kwargs)
        profiler.disable()
        
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(10)
        
        return result
    return wrapper

# Use decorator on functions you want to profile
@profile_function
def process_webhook(self, webhook_data: WebhookData):
    # Your webhook processing logic
    pass
```

#### Memory Profiling

```python
from memory_profiler import profile

@profile
def process_webhook(self, webhook_data: WebhookData):
    # Your webhook processing logic
    pass
```

### Common Debugging Scenarios

#### Webhook Not Received

1. Check webhook URL accessibility
2. Verify MercadoPago configuration
3. Check firewall rules
4. Test with curl or Postman

#### Payment Status Not Updating

1. Check bot service connectivity
2. Verify order existence
3. Check external reference matching
4. Review API response codes

#### High Memory Usage

1. Check for memory leaks
2. Monitor object creation
3. Review connection pooling
4. Analyze garbage collection

#### Slow Performance

1. Profile function execution
2. Check database queries
3. Monitor network calls
4. Review caching implementation

This development guide provides comprehensive information for setting up a development environment, understanding the codebase, and contributing to the project. Follow the guidelines and best practices outlined here to maintain code quality and consistency.
