# handlers/mercadopago_handler.py
import os
import mercadopago
import requests
from typing import Dict, Any


class MercadoPagoHandler:
    """Handler for managing MercadoPago payments."""

    def __init__(self) -> None:
        """
        Initialize MercadoPago SDK with given access token.
        """
        self.access_token = os.getenv("MP_ACCESS_TOKEN")
        self.bot_service_url = os.getenv("BOT_SERVICE_URL")
        if not self.access_token:
            raise ValueError("MercadoPago Access Token not provided")
        
        self.sdk = mercadopago.SDK(self.access_token)

    def create_payment_preference(self, title: str, price: float, notification_url: str, quantity: int = 1, external_reference: str = None) -> Dict[str, Any]:
        """
        Create a MercadoPago payment preference.
        
        Args:
            title (str): Product/service name.
            price (float): Unit price.
            quantity (int): Quantity of items (default: 1).
        
        Returns:
            Dict[str, Any]: Preference data with checkout URL.
        """
        preference_data = {
            "items": [
                {
                    "title": title,
                    "quantity": quantity,
                    "currency_id": "ARS",
                    "unit_price": price
                }
            ],
            "back_urls": {
                "success": "https://tuservidor.com/success",
                "failure": "https://tuservidor.com/failure",
                "pending": "https://tuservidor.com/pending",
            },
            "auto_return": "approved",
            "notification_url": notification_url,
            "external_reference": external_reference
        }

        result = self.sdk.preference().create(preference_data)
        return result["response"]

    def update_payment_status(self, payment_id: str) -> bool:
        """
        Update payment status synchronously using requests.
        
        Args:
            payment_id (str): MercadoPago payment ID.
            
        Returns:
            bool: True if update was successful, False otherwise.
        """
        try:
            # Get payment info from MercadoPago
            merchant_order = self.sdk.merchant_order().get(payment_id)
            if merchant_order:
                merchant_order = merchant_order['response'] 
                if merchant_order.get('status') == 'closed' and merchant_order['external_reference']:
                    for payment in merchant_order.get('payments', []):
                        if payment['status'] == 'approved':
                            endpoint = f'{self.bot_service_url}/orders/'
                            params = {
                                'external_reference': merchant_order['external_reference']
                            }
                            
                            response = requests.get(endpoint, params=params, timeout=10)
                            if response.status_code == 200:
                                order = response.json()
                                if order:
                                    order_id = order[0]['id']
                                    # Update order status
                                    update_endpoint = f'{endpoint}{order_id}'
                                    body = {
                                        'status': "approved"
                                    }
                                    
                                    update_response = requests.put(
                                        update_endpoint, 
                                        json=body, 
                                        timeout=10
                                    )
                                    
                                    if update_response.status_code == 200:
                                        update_status = True
                                        print(f"Order {order_id} status updated successfully")
                                    else:
                                        print(f"Failed to update order status: {update_response.status_code}")
                                else:
                                    print("No order found with external reference")
                            else:
                                print(f"Failed to get order: {response.status_code}")
            return update_status
            
        except requests.RequestException as e:
            print(f"Request error: {e}")
            return False
        except Exception as e:
            print(f"Error updating payment status: {e}")
            return False