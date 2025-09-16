from pydantic import BaseModel
import os


class PaymentRequest(BaseModel):
    title: str
    price: float
    quantity: int = 1
    notification_url: str = f"{os.getenv('NOTIFICATION_URL')}/mp/webhook"
    external_reference: str