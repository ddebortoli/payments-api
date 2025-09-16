# Payments API

A robust, scalable FastAPI-based payments service that handles MercadoPago webhooks and payment processing with a clean, SOLID-principle architecture.

## 🚀 Features

- **Webhook Processing**: Handles MercadoPago webhooks with extensible architecture
- **Payment Management**: Create and manage payment preferences
- **SOLID Architecture**: Clean, maintainable code following SOLID principles
- **Docker Support**: Containerized deployment with Docker and Docker Compose
- **Extensible Design**: Easy to add new payment providers and webhook types
- **Health Checks**: Built-in health monitoring endpoints

## 📋 Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Architecture](#architecture)
- [Webhook Handling](#webhook-handling)
- [Docker Deployment](#docker-deployment)
- [Development](#development)
- [Contributing](#contributing)

## 🛠 Installation

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (for containerized deployment)
- MercadoPago account and API credentials

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd payments-api
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Run the application**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# MercadoPago Configuration
MP_ACCESS_TOKEN=your_mercadopago_access_token

# Bot Service Configuration
BOT_SERVICE_URL=http://your-bot-service-url

# Application Configuration
LOG_LEVEL=DEBUG
PYTHONPATH=/app
```

### MercadoPago Setup

1. Create a MercadoPago account at [mercadopago.com](https://mercadopago.com)
2. Generate an access token from your developer dashboard
3. Set up webhook URLs pointing to your deployed service

## 📚 API Endpoints

### Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy"
}
```

### Create Payment

```http
POST /mp/create_payment
```

**Request Body:**
```json
{
  "title": "Product Name",
  "price": 100.50,
  "quantity": 1,
  "notification_url": "https://your-domain.com/mp/webhook"
}
```

**Response:**
```json
{
  "id": "123456789",
  "init_point": "https://www.mercadopago.com.ar/checkout/v1/redirect?pref_id=123456789",
  "sandbox_init_point": "https://sandbox.mercadopago.com.ar/checkout/v1/redirect?pref_id=123456789"
}
```

### Webhook Endpoint

```http
POST /mp/webhook
```

**Request Body (MercadoPago Webhook):**
```json
{
  "action": "payment.created",
  "api_version": "v1",
  "data": {
    "id": "1340890511"
  },
  "date_created": "2025-09-02T20:53:14Z",
  "id": 124368044648,
  "live_mode": false,
  "type": "topic_merchant_order_wh",
  "user_id": "2661873009"
}
```

**Response:**
```json
{
  "status": "success",
  "payment_id": "1340890511",
  "action": "payment.created",
  "webhook_type": "topic_merchant_order_wh",
  "result": true
}
```

### Supported Webhook Types

```http
GET /mp/webhook/supported-types
```

**Response:**
```json
{
  "supported_types": ["PaymentWebhookHandler"],
  "message": "These webhook types are currently supported"
}
```

## 🏗 Architecture

The project follows SOLID principles with a clean, extensible architecture:

### Core Components

```
├── models/
│   ├── io/
│   │   ├── payment.py          # Payment request models
│   │   └── webhook.py          # Webhook data models and interfaces
│   └── payments.py             # Payment domain models
├── handlers/
│   ├── mp_handler.py           # MercadoPago integration
│   └── webhook_handlers.py     # Webhook processing handlers
├── services/
│   ├── payment_service.py      # Payment service implementations
│   └── webhook_service.py      # Webhook orchestration service
├── routers/
│   └── mp_router.py            # API route definitions
└── utils/
    └── constants.py            # Application constants
```

### Design Patterns

- **Strategy Pattern**: Different payment providers implement the same interface
- **Factory Pattern**: Webhook handlers are registered and selected dynamically
- **Dependency Injection**: Services are injected rather than instantiated directly
- **Observer Pattern**: Webhook events trigger appropriate handlers

## 🔄 Webhook Handling

The webhook system is designed to be extensible and maintainable:

### Current Handlers

- **PaymentWebhookHandler**: Processes payment-related webhooks
- **SubscriptionWebhookHandler**: Ready for subscription webhooks
- **RefundWebhookHandler**: Ready for refund webhooks

### Adding New Webhook Types

1. **Create a new handler**:
   ```python
   class CustomWebhookHandler(WebhookHandler):
       def can_handle(self, webhook_data: WebhookData) -> bool:
           return webhook_data.type == "custom_type"
       
       def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
           # Your custom logic here
           pass
   ```

2. **Register the handler**:
   ```python
   # In webhook_service.py
   def _register_handlers(self):
       self.processor.register_handler(CustomWebhookHandler())
   ```

### Adding New Payment Providers

1. **Implement the PaymentService interface**:
   ```python
   class StripePaymentService(PaymentService):
       def update_payment_status(self, payment_id: str) -> Any:
           # Stripe-specific implementation
           pass
   ```

2. **Use in your application**:
   ```python
   webhook_service = WebhookService(StripePaymentService())
   ```

## 🐳 Docker Deployment

### Using Docker Compose

1. **Build and run**:
   ```bash
   docker-compose up --build
   ```

2. **Access the API**:
   - API: http://localhost:8005
   - Health check: http://localhost:8005/health

### Docker Configuration

The application is configured with:
- **Port mapping**: 8005:8000 (external:internal)
- **Volume mounting**: For development with hot reload
- **Health checks**: Automatic container health monitoring
- **Environment variables**: Loaded from `.env` file

## 🧪 Development

### Project Structure

```
payments-api/
├── Dockerfile                 # Container configuration
├── docker-compose.yml         # Multi-container setup
├── requirements.txt           # Python dependencies
├── start.sh                   # Container startup script
├── env.example               # Environment variables template
├── main.py                   # FastAPI application entry point
├── models/                   # Data models and interfaces
├── handlers/                 # Business logic handlers
├── services/                 # Service layer implementations
├── routers/                  # API route definitions
└── utils/                    # Utility functions and constants
```

### Code Quality

The project follows these principles:
- **SOLID Design**: Single responsibility, open/closed, Liskov substitution, interface segregation, dependency inversion
- **Type Hints**: Full type annotation for better IDE support and documentation
- **Error Handling**: Comprehensive exception handling with meaningful error messages
- **Logging**: Structured logging for debugging and monitoring
- **Documentation**: Inline documentation and docstrings

### Testing

```bash
# Run tests (when implemented)
pytest

# Run with coverage
pytest --cov=.
```

## 🔧 Configuration Options

### MercadoPago Settings

- **Access Token**: Required for API authentication
- **Webhook URL**: Must be publicly accessible
- **Environment**: Sandbox or Production mode

### Bot Service Integration

- **Base URL**: Your bot service endpoint
- **Order Endpoints**: `/orders/` for order management
- **Status Updates**: PUT requests to update order status

## 📊 Monitoring and Logging

### Health Checks

The application provides health check endpoints for monitoring:
- **Container Health**: Docker health checks every 30 seconds
- **API Health**: `/health` endpoint for load balancer checks

### Logging

Structured logging is implemented throughout the application:
- **Request/Response**: All API calls are logged
- **Webhook Processing**: Detailed webhook processing logs
- **Error Tracking**: Comprehensive error logging with stack traces

## 🚀 Deployment

### Production Deployment

1. **Set up environment variables**:
   ```bash
   export MP_ACCESS_TOKEN="your_production_token"
   export BOT_SERVICE_URL="https://your-bot-service.com"
   ```

2. **Deploy with Docker**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Configure webhooks**:
   - Set webhook URL in MercadoPago dashboard
   - Test webhook delivery

### Scaling

The application is designed to be horizontally scalable:
- **Stateless Design**: No session state stored in application
- **Database Agnostic**: Can work with any database backend
- **Load Balancer Ready**: Health checks for load balancer integration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Commit your changes: `git commit -am 'Add new feature'`
4. Push to the branch: `git push origin feature/new-feature`
5. Submit a pull request

### Development Guidelines

- Follow PEP 8 style guidelines
- Write comprehensive tests for new features
- Update documentation for API changes
- Ensure all tests pass before submitting PR

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the API endpoints

## 🔄 Changelog

### Version 1.0.0
- Initial release
- MercadoPago integration
- Webhook processing system
- Docker support
- SOLID architecture implementation
