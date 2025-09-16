from pydantic import BaseModel

class PaymentRequest(BaseModel):
    title: str
    price: float