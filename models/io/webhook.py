from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime


class WebhookData(BaseModel):
    """Base model for webhook data"""
    action: str
    api_version: Optional[str] = None
    data: Dict[str, Any]
    date_created: datetime
    id: int
    live_mode: bool
    type: str
    user_id: int


class PaymentService(ABC):
    """Abstract payment service interface"""
    
    @abstractmethod
    def update_payment_status(self, payment_id: str) -> Any:
        """Update payment status"""
        pass


class WebhookHandler(ABC):
    """Abstract base class for webhook handlers"""
    
    @abstractmethod
    def can_handle(self, webhook_data: WebhookData) -> bool:
        """Check if this handler can process the webhook"""
        pass
    
    @abstractmethod
    def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
        """Process the webhook and return result"""
        pass


class WebhookProcessor:
    """Main webhook processor that routes to appropriate handlers"""
    
    def __init__(self):
        self.handlers: Dict[str, WebhookHandler] = {}
    
    def register_handler(self, handler: WebhookHandler) -> None:
        """Register a webhook handler"""
        self.handlers[handler.__class__.__name__] = handler
    
    def process_webhook(self, webhook_data: WebhookData) -> Dict[str, Any]:
        """Process webhook by finding appropriate handler"""
        for handler in self.handlers.values():
            if handler.can_handle(webhook_data):
                return handler.process(webhook_data)
        
        return {"error": f"No handler found for webhook type: {webhook_data.type}"}
