from fastapi import APIRouter, Request
from models.io.payment import PaymentRequest
from handlers.mp_handler import MercadoPagoHandler
from services.webhook_service import WebhookService
import json

router = APIRouter(prefix="/mp", tags=["mp"])

mp_handler = MercadoPagoHandler()
webhook_service = WebhookService()


@router.post("/create_payment")
async def create_payment(request: PaymentRequest):
    payment = mp_handler.create_payment_preference(
        title=request.title,
        price=request.price,
        quantity=request.quantity,
        notification_url=request.notification_url,
        external_reference=request.external_reference
    )
    return payment

@router.post("/webhook")
async def mercadopago_webhook(request: Request):
    """Process MercadoPago webhooks using the webhook service"""
    try:
        body = await request.body()
        print(body)
        headers = dict(request.headers)
        print("HEADERS:", headers)

        if body:
            body_text = body.decode('utf-8')            
            # Process webhook using the service
            result = webhook_service.process_webhook(body_text)
            
            print(f"Webhook processed: {result}")
            return result
        else:
            return {"error": "Empty webhook body"}
                
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return {"error": str(e)}

@router.get("/webhook/supported-types")
async def get_supported_webhook_types():
    """Get list of supported webhook types"""
    return {
        "supported_types": webhook_service.get_supported_types(),
        "message": "These webhook types are currently supported"
    }