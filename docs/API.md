# API Documentation

## Overview

The Payments API provides endpoints for creating payment preferences and processing webhooks from MercadoPago. The API is built with FastAPI and follows RESTful conventions.

## Base URL

- **Development**: `http://localhost:8005`
- **Production**: `https://your-domain.com`

## Authentication

Currently, the API does not require authentication for webhook endpoints. For production use, consider implementing webhook signature verification.

## Response Format

All API responses follow a consistent format:

### Success Response
```json
{
  "status": "success",
  "data": { ... },
  "message": "Optional success message"
}
```

### Error Response
```json
{
  "status": "error",
  "error": "Error description",
  "details": { ... }
}
```

## Endpoints

### Health Check

Check if the API is running and healthy.

**Endpoint**: `GET /health`

**Response**:
```json
{
  "status": "healthy"
}
```

**Status Codes**:
- `200 OK`: Service is healthy

---

### Create Payment Preference

Create a new payment preference in MercadoPago.

**Endpoint**: `POST /mp/create_payment`

**Request Body**:
```json
{
  "title": "string",
  "price": "number",
  "quantity": "integer",
  "notification_url": "string"
}
```

**Field Descriptions**:
- `title` (required): Product or service name
- `price` (required): Unit price in ARS
- `quantity` (optional): Number of items (default: 1)
- `notification_url` (required): Webhook URL for payment notifications

**Example Request**:
```json
{
  "title": "Premium Subscription",
  "price": 1500.00,
  "quantity": 1,
  "notification_url": "https://your-domain.com/mp/webhook"
}
```

**Response**:
```json
{
  "id": "123456789",
  "init_point": "https://www.mercadopago.com.ar/checkout/v1/redirect?pref_id=123456789",
  "sandbox_init_point": "https://sandbox.mercadopago.com.ar/checkout/v1/redirect?pref_id=123456789"
}
```

**Status Codes**:
- `200 OK`: Payment preference created successfully
- `400 Bad Request`: Invalid request data
- `500 Internal Server Error`: Server error

---

### Webhook Endpoint

Receive and process webhooks from MercadoPago.

**Endpoint**: `POST /mp/webhook`

**Request Body** (MercadoPago Webhook):
```json
{
  "action": "string",
  "api_version": "string",
  "data": {
    "id": "string"
  },
  "date_created": "string",
  "id": "integer",
  "live_mode": "boolean",
  "type": "string",
  "user_id": "string"
}
```

**Field Descriptions**:
- `action`: Type of action that triggered the webhook
- `api_version`: MercadoPago API version
- `data.id`: ID of the payment or merchant order
- `date_created`: ISO 8601 timestamp
- `id`: Webhook ID
- `live_mode`: Whether this is a production or sandbox webhook
- `type`: Webhook type (e.g., "topic_merchant_order_wh")
- `user_id`: MercadoPago user ID

**Example Request**:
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

**Response**:
```json
{
  "status": "success",
  "payment_id": "1340890511",
  "action": "payment.created",
  "webhook_type": "topic_merchant_order_wh",
  "result": true
}
```

**Status Codes**:
- `200 OK`: Webhook processed successfully
- `400 Bad Request`: Invalid webhook data
- `500 Internal Server Error`: Processing error

---

### Get Supported Webhook Types

Get a list of currently supported webhook types.

**Endpoint**: `GET /mp/webhook/supported-types`

**Response**:
```json
{
  "supported_types": ["PaymentWebhookHandler"],
  "message": "These webhook types are currently supported"
}
```

**Status Codes**:
- `200 OK`: Successfully retrieved supported types

## Webhook Types

### Payment Webhooks

**Type**: `topic_merchant_order_wh`

**Description**: Triggered when a merchant order status changes.

**Processing**:
1. Retrieves merchant order details from MercadoPago
2. Checks if order is closed and has approved payments
3. Updates order status in the bot service
4. Returns processing result

**Supported Actions**:
- `payment.created`
- `payment.updated`
- `payment.cancelled`

## Error Handling

### Common Error Codes

- `400 Bad Request`: Invalid request format or missing required fields
- `404 Not Found`: Endpoint not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server-side error

### Error Response Format

```json
{
  "status": "error",
  "error": "Error description",
  "details": {
    "field": "Specific field error",
    "code": "ERROR_CODE"
  }
}
```

## Rate Limiting

Currently, no rate limiting is implemented. For production use, consider implementing rate limiting to prevent abuse.

## Webhook Security

### Signature Verification

For production deployments, implement webhook signature verification:

```python
import hmac
import hashlib

def verify_webhook_signature(payload, signature, secret):
    expected_signature = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, expected_signature)
```

### IP Whitelisting

Consider whitelisting MercadoPago IP addresses for additional security.

## Testing

### Webhook Testing

Use tools like ngrok to test webhooks locally:

```bash
# Install ngrok
npm install -g ngrok

# Expose local server
ngrok http 8005

# Use the ngrok URL as your webhook URL
```

### Postman Collection

A Postman collection is available for testing all endpoints. Import the collection and set up environment variables for easy testing.

## SDK Examples

### Python

```python
import requests

# Create payment preference
response = requests.post('http://localhost:8005/mp/create_payment', json={
    'title': 'Test Product',
    'price': 100.0,
    'quantity': 1,
    'notification_url': 'https://your-domain.com/mp/webhook'
})

payment_data = response.json()
print(f"Payment URL: {payment_data['init_point']}")
```

### JavaScript

```javascript
// Create payment preference
const response = await fetch('http://localhost:8005/mp/create_payment', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        title: 'Test Product',
        price: 100.0,
        quantity: 1,
        notification_url: 'https://your-domain.com/mp/webhook'
    })
});

const paymentData = await response.json();
console.log('Payment URL:', paymentData.init_point);
```

## Integration Examples

### E-commerce Integration

```python
def create_checkout_session(product_id, user_id):
    product = get_product(product_id)
    
    payment_data = {
        'title': product.name,
        'price': product.price,
        'quantity': 1,
        'notification_url': f'https://your-domain.com/mp/webhook?user_id={user_id}'
    }
    
    response = requests.post('http://localhost:8005/mp/create_payment', json=payment_data)
    return response.json()
```

### Subscription Management

```python
def handle_subscription_webhook(webhook_data):
    if webhook_data['type'] == 'subscription':
        subscription_id = webhook_data['data']['id']
        # Process subscription logic
        update_subscription_status(subscription_id)
```

## Monitoring and Logging

### Health Monitoring

Monitor the health endpoint for service availability:

```bash
curl -f http://localhost:8005/health || echo "Service is down"
```

### Log Analysis

The API logs all webhook processing attempts. Monitor logs for:
- Failed webhook processing
- High error rates
- Performance issues

## Troubleshooting

### Common Issues

1. **Webhook not received**: Check webhook URL accessibility and MercadoPago configuration
2. **Payment not updating**: Verify bot service connectivity and order existence
3. **Authentication errors**: Check MercadoPago access token validity

### Debug Mode

Enable debug logging by setting `LOG_LEVEL=DEBUG` in your environment variables.

## Support

For API support and questions:
- Check the logs for error details
- Verify webhook configuration in MercadoPago
- Test with the provided Postman collection
