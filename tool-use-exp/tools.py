import requests
import qrcode
from qrcode.image.styledpil import StyledPilImage

# Clear, well-documented functions (with precise docstrings) help the model know when and how to use each tool.
# Keep tool docstrings short, imperative, and specific to the action.
# Return consistent, compact JSON so the model can chain results.
# Prefer one clear responsibility per tool (single route, single effect).
def get_weather_from_ip():
    """
      Gets the current, high and low temperature in Fahrenheit for the user's location
      and returns it to the user.
    """
    # Ok Ipinfo returns the coords of the incoming request
    lat, lon = requests.get('https://ipinfo.io/json').json()['loc'].split(',')
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",
        "daily": "temperature_2m_max,temperature_2m_min",
        "temperature_unit": "fahrenheit",
        "timezone": "auto"
    }
    weather_data = requests.get("https://api-open-meteo.com/v1/forecast", params=params).json()
    return (
        f"Current: {weather_data['current']['temperature_2m']}F"
        f"High: {weather_data['daily']['temperature_2m_max'][0]}F"
        f"Low: {weather_data['daily']['temperature_2m_min'][0]}F"
    )

def write_txt_file(file_path: str, content: str):
    """
    Write a string into a .txt file (overwrites if exists). 
    Args:
        file_path(str): Destination path.
        content(str): Text to write.
    Returns:
        str: Path to the written file.
    Args:
        file_path (str): _description_
        content (str): _description_
    """
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path

def generate_qr_code(data: str, filename: str, image_path: str):
    """
    Generate a QR code image given data and an image path.
    Args:
        data (str): _description_
        filename (str): _description_
        image_path (str): _description_
    """
    qr = qrcode.QRCode(error_correction=qrcode.ERROR_CORRECT_H)
    qr.add_data(data)
    img = qr.make_image(image_factory=StyledPilImage, embedded_image_path=image_path)
    output_file = f"{filename}.png"
    img.save(output_file)
    
    return f"QR code saved as {output_file} containing: {data[:50]}..."