from models.io.webhook import WebhookProcessor, WebhookData, PaymentService
from handlers.webhook_handlers import PaymentWebhookHandler
from services.payment_service import MercadoPagoPaymentService
from typing import Dict, Any
import json


class WebhookService:
    """Service for processing webhooks"""
    
    def __init__(self, payment_service: PaymentService = None):
        self.processor = WebhookProcessor()
        self.payment_service = payment_service or MercadoPagoPaymentService()
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all webhook handlers"""
        self.processor.register_handler(
            PaymentWebhookHandler(self.payment_service)
        )
        # Future handlers can be added here:
        # self.processor.register_handler(SubscriptionWebhookHandler())
        # self.processor.register_handler(RefundWebhookHandler())
    
    def process_webhook(self, webhook_json: str) -> Dict[str, Any]:
        """Process webhook from JSON string"""
        try:
            # Parse JSON to WebhookData model
            webhook_data = WebhookData.parse_raw(webhook_json)
            
            # Process with appropriate handler
            result = self.processor.process_webhook(webhook_data)
            
            return result
            
        except Exception as e:
            return {
                "status": "error",
                "error": f"Failed to process webhook: {str(e)}"
            }
    
    def get_supported_types(self) -> list:
        """Get list of supported webhook types"""
        return [handler.__class__.__name__ for handler in self.processor.handlers.values()]
