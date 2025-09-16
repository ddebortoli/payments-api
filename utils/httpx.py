import httpx
import logging

logger = logging.getLogger(__name__)

async def make_httpx_request(
    method: str,
    endpoint: str,
    params=None,
    data=None,
    json=None,
    headers=None,
):
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            logger.info(f"Making {method.upper()} request to: {endpoint}")
            
            response = await client.request(
                method=method.upper(),
                url=endpoint,
                params=params,
                data=data,
                json=json,
                headers=headers,
            )
            
            status_code = response.status_code
            logger.info(f"Response status: {status_code}")
            
            if status_code == 200:
                return response.json()
            else:
                logger.error(f"Request failed: {status_code} - {response.text}")
                return {
                    "success": False,
                    "message": "Error al consultar información"
                }
                
        except httpx.RequestError as e:
            logger.error(f"HTTP request error: {e}")
            return {
                "success": False,
                "message": "Servicio temporalmente no disponible"
            }
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {
                "success": False,
                "message": "Error interno del servidor"
            }
