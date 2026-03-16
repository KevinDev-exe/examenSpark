"""Ejemplo sencillo y responsable de descarga de datasets desde la web.

Incluye:
- comprobación de `robots.txt` antes de descargar
- uso de `requests` con headers, reintentos y backoff
- esperas entre peticiones para evitar ban
"""
import time
import requests
from urllib.parse import urlparse
import urllib.robotparser
from bs4 import BeautifulSoup


def puede_rastrear(url: str, user_agent: str = 'mi-scraper') -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        # si no se puede leer robots, ser conservador y devolver False
        return False


def descargar_con_reintentos(url: str, salida: str, delay: float = 2.0, max_intentos: int = 3, user_agent: str = 'mi-scraper'):
    """Descarga un recurso con reintentos y backoff exponencial.

    - `delay`: tiempo base entre peticiones en segundos.
    - `max_intentos`: número máximo de intentos en caso de error.
    """
    headers = {'User-Agent': user_agent}

    if not puede_rastrear(url, user_agent=user_agent):
        raise RuntimeError(f"robots.txt bloquea la URL: {url}")

    intento = 0
    while intento < max_intentos:
        try:
            r = requests.get(url, headers=headers, timeout=30)
            if r.status_code == 200:
                with open(salida, 'wb') as f:
                    f.write(r.content)
                # esperar después de descarga para ser amable
                time.sleep(delay)
                return salida
            else:
                intento += 1
                time.sleep(delay * (2 ** intento))
        except requests.RequestException:
            intento += 1
            time.sleep(delay * (2 ** intento))

    raise RuntimeError(f"No se pudo descargar {url} después de {max_intentos} intentos")


def ejemplo_scrapear_tabla(url: str):
    """Ejemplo simple que busca una tabla HTML y la parsea con BeautifulSoup.

    Nota: esto es para ilustración. Para scraping a escala, usar Scrapy y respetar politicas.
    """
    if not puede_rastrear(url):
        raise RuntimeError('Robots.txt no permite rastrear esta URL')

    r = requests.get(url, headers={'User-Agent': 'mi-scraper'})
    soup = BeautifulSoup(r.text, 'html.parser')
    tabla = soup.find('table')
    if not tabla:
        return None

    filas = []
    for tr in tabla.find_all('tr'):
        celdas = [td.get_text(strip=True) for td in tr.find_all(['td', 'th'])]
        if celdas:
            filas.append(celdas)
    return filas


if __name__ == '__main__':
    # demo: descarga un CSV público (ejemplo hipotético)
    try:
        url = 'https://people.sc.fsu.edu/~jburkardt/data/csv/airtravel.csv'
        salida = 'demo_airtravel.csv'
        descargar_con_reintentos(url, salida, delay=1.5)
        print('Descargado en', salida)
    except Exception as e:
        print('Error:', e)
