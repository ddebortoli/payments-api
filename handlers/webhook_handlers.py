from models.io.webhook import WebhookHandler, WebhookData, PaymentService
from typing import Dict, Any


class PaymentWebhookHandler(WebhookHandler):
    """Handler for payment-related webhooks"""
    
    def __init__(self, payment_service: PaymentService):
        self.payment_service = payment_service
    
    def can_handle(self, webhook_data: WebhookData) -> bool:
        """Check if this is a payment webhook"""
        return webhook_data.type == "topic_merchant_order_wh"
    
    def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
        """Process payment webhook"""
        payment_id = webhook_data.data.get('id') or webhook_data.id
        
        if not payment_id:
            return {"error": "No payment ID found in webhook data"}
        
        try:
            # Update payment status using injected service
            status = self.payment_service.update_payment_status(str(payment_id))
            
            return {
                "status": "success" if status else "failed",
                "payment_id": payment_id,
                "action": webhook_data.action,
                "webhook_type": webhook_data.type,
                "result": status
            }
            
        except Exception as e:
            return {
                "status": "error",
                "payment_id": payment_id,
                "error": str(e)
            }


class SubscriptionWebhookHandler(WebhookHandler):
    """Handler for subscription-related webhooks"""
    
    def can_handle(self, webhook_data: WebhookData) -> bool:
        """Check if this is a subscription webhook"""
        return webhook_data.type == "subscription"
    
    def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
        """Process subscription webhook"""
        subscription_id = webhook_data.data.get('id')
        
        if not subscription_id:
            return {"error": "No subscription ID found in webhook data"}
        
        try:
            # Here you would implement subscription-specific logic
            # For example: update subscription status, send notifications, etc.
            
            return {
                "status": "success",
                "subscription_id": subscription_id,
                "action": webhook_data.action,
                "webhook_type": webhook_data.type,
                "message": "Subscription webhook processed successfully"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "subscription_id": subscription_id,
                "error": str(e)
            }


class RefundWebhookHandler(WebhookHandler):
    """Handler for refund-related webhooks"""
    
    def can_handle(self, webhook_data: WebhookData) -> bool:
        """Check if this is a refund webhook"""
        return webhook_data.type == "refund"
    
    def process(self, webhook_data: WebhookData) -> Dict[str, Any]:
        """Process refund webhook"""
        refund_id = webhook_data.data.get('id')
        
        if not refund_id:
            return {"error": "No refund ID found in webhook data"}
        
        try:
            # Here you would implement refund-specific logic
            # For example: update order status, notify customer, etc.
            
            return {
                "status": "success",
                "refund_id": refund_id,
                "action": webhook_data.action,
                "webhook_type": webhook_data.type,
                "message": "Refund webhook processed successfully"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "refund_id": refund_id,
                "error": str(e)
            }
