import os
import logging
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from bs4 import BeautifulSoup
import re

# Configure logging for debugging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

def validate_date(day, month, year):
    """
    Validate the provided date parameters
    Returns tuple (is_valid, error_message, formatted_date)
    """
    try:
        day = int(day)
        month = int(month)
        year = int(year)
        
        # Basic range validation
        if not (1 <= day <= 31):
            return False, "El día debe estar entre 1 y 31", None
        if not (1 <= month <= 12):
            return False, "El mes debe estar entre 1 y 12", None
        if not (1990 <= year <= 2030):
            return False, "El año debe estar entre 1990 y 2030", None
            
        # Try to create a valid date
        date_obj = datetime(year, month, day)
        formatted_date = date_obj.strftime("%d/%m/%Y")
        
        return True, None, formatted_date
        
    except ValueError as e:
        return False, f"Fecha inválida: {str(e)}", None
    except Exception as e:
        return False, f"Error al validar fecha: {str(e)}", None

def scrape_exchange_rate(day, month, year):
    """
    Scrape the DOF website for exchange rate data
    Returns tuple (success, data_or_error_message)
    """
    try:
        # Format date for URL (dd/mm/yyyy format with URL encoding)
        formatted_date = f"{day:02d}%2F{month:02d}%2F{year}"
        
        # Construct the DOF URL
        url = f"https://www.dof.gob.mx/indicadores_detalle.php?cod_tipo_indicador=158&dfecha={formatted_date}&hfecha={formatted_date}"
        
        logging.debug(f"Scraping URL: {url}")
        
        # Set headers to mimic a real browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-MX,es;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        # Make the request with timeout
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse the HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        logging.debug(f"Response status: {response.status_code}")
        logging.debug(f"Response content length: {len(response.content)}")
        
        # Look for exchange rate data in various possible locations
        # The DOF website may have different structures, so we'll try multiple approaches
        
        # Method 1: Look for tables with exchange rate data
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                for cell in cells:
                    text = cell.get_text(strip=True)
                    # Look for decimal numbers that could be exchange rates (typically 15-25 range)
                    if re.search(r'\d{2}\.\d{4}', text):
                        # Extract the number
                        match = re.search(r'(\d{2}\.\d{4})', text)
                        if match:
                            rate = match.group(1)
                            logging.debug(f"Found potential exchange rate: {rate}")
                            return True, rate
        
        # Method 2: Look for any decimal numbers in the page that could be exchange rates
        page_text = soup.get_text()
        # Look for patterns like XX.XXXX (typical exchange rate format)
        exchange_rate_pattern = r'\b(1[5-9]\.\d{4}|2[0-5]\.\d{4})\b'
        matches = re.findall(exchange_rate_pattern, page_text)
        
        if matches:
            # Take the first match that looks like an exchange rate
            rate = matches[0]
            logging.debug(f"Found exchange rate using pattern matching: {rate}")
            return True, rate
        
        # Method 3: Look for specific DOF indicators
        # Search for elements that might contain the indicator value
        indicators = soup.find_all(['span', 'div', 'td'], text=re.compile(r'\d{2}\.\d{4}'))
        for indicator in indicators:
            text = indicator.get_text(strip=True)
            match = re.search(r'(\d{2}\.\d{4})', text)
            if match:
                rate = match.group(1)
                logging.debug(f"Found exchange rate in indicator: {rate}")
                return True, rate
        
        # If no exchange rate found, log the page content for debugging
        logging.debug("No exchange rate found. Page content preview:")
        logging.debug(page_text[:500] + "..." if len(page_text) > 500 else page_text)
        
        return False, "No se encontró el tipo de cambio para la fecha especificada"
        
    except requests.exceptions.Timeout:
        logging.error("Request timeout while scraping DOF website")
        return False, "Timeout al consultar el sitio del DOF"
    except requests.exceptions.ConnectionError:
        logging.error("Connection error while scraping DOF website")
        return False, "Error de conexión al sitio del DOF"
    except requests.exceptions.HTTPError as e:
        logging.error(f"HTTP error while scraping DOF website: {e}")
        return False, f"Error HTTP al consultar el DOF: {e.response.status_code}"
    except Exception as e:
        logging.error(f"Unexpected error while scraping: {str(e)}")
        return False, f"Error inesperado al obtener los datos: {str(e)}"

@app.route('/tipo-cambio', methods=['GET'])
def get_exchange_rate():
    """
    API endpoint to get exchange rate for a specific date
    Parameters: dia, mes, anio (day, month, year)
    Returns: JSON with exchange rate or error message
    """
    try:
        # Get parameters from query string
        day = request.args.get('dia')
        month = request.args.get('mes')
        year = request.args.get('anio')
        
        # Validate required parameters
        if not all([day, month, year]):
            return jsonify({
                "error": "Parámetros requeridos: dia, mes, anio",
                "ejemplo": "/tipo-cambio?dia=02&mes=08&anio=2025"
            }), 400
        
        # Validate date
        is_valid, error_msg, formatted_date = validate_date(day, month, year)
        if not is_valid:
            return jsonify({"error": error_msg}), 400
        
        # Scrape exchange rate
        success, result = scrape_exchange_rate(int(day), int(month), int(year))
        
        if success:
            # Return successful response
            return jsonify({
                "fecha": formatted_date,
                "tipo_cambio": result
            }), 200
        else:
            # Return error response
            return jsonify({
                "error": result,
                "fecha": formatted_date
            }), 404
            
    except Exception as e:
        logging.error(f"Unexpected error in API endpoint: {str(e)}")
        return jsonify({
            "error": f"Error interno del servidor: {str(e)}"
        }), 500

@app.route('/', methods=['GET'])
def index():
    """
    Simple documentation endpoint
    """
    return jsonify({
        "mensaje": "API para consultar tipos de cambio del DOF",
        "endpoint": "/tipo-cambio",
        "parametros": {
            "dia": "Día (1-31)",
            "mes": "Mes (1-12)", 
            "anio": "Año (1990-2030)"
        },
        "ejemplo": "/tipo-cambio?dia=02&mes=08&anio=2025",
        "formato_respuesta": {
            "fecha": "DD/MM/YYYY",
            "tipo_cambio": "XX.XXXX"
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    """
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    # Run the Flask application
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
