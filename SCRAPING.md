# Guía: cómo buscar e importar datasets desde la web (scraping responsable)

Esta guía explica cómo localizar datasets en la web, cuándo usar un spider (Scrapy) y cómo implementar descargas responsables sin ser baneado.

## 1) ¿Cuándo usar scraping?
- Si el sitio no ofrece una API ni enlaces directos a ficheros estructurados (CSV/JSON), el scraping puede extraer tablas o contenido.
- Siempre comprobar si el sitio ofrece un endpoint público o descarga antes de scrapear.

## 2) Comprobar `robots.txt`
- Antes de descargar o rastrear páginas, consulta `https://<dominio>/robots.txt` y respeta las reglas para tu `User-Agent`.
- Nunca ignores `robots.txt` en entornos de producción o cuando realices scraping para terceros.

## 3) Técnicas para evitar baneos
- Respeta `robots.txt` y limita la tasa de peticiones (por ejemplo, 1 petición cada 1.5-3 segundos por IP).
- Usa `User-Agent` claro y legítimo; evita fingir ser un navegador si no es necesario.
- Implementa reintentos con backoff exponencial en errores temporales.
- Usa límites paralelos bajos (p.ej., 1-2 workers) y proxies rotativos si haces scraping a escala.

## 4) Herramientas recomendadas
- Scrapy: framework robusto para spiders y pipelines.
- requests + BeautifulSoup: para tareas simples y descargas puntuales.
- Selenium / Playwright: cuando el contenido se genera vía JavaScript y no hay otra alternativa.

## 5) Ejemplo de spider (Scrapy) — snippet

```python
import scrapy

class DatasetSpider(scrapy.Spider):
    name = 'dataset'
    start_urls = ['https://example.com/datasets']

    custom_settings = {
        'DOWNLOAD_DELAY': 2,  # segundos entre peticiones
        'ROBOTSTXT_OBEY': True,
        'CONCURRENT_REQUESTS': 2,
    }

    def parse(self, response):
        # buscar enlaces a CSVs
        for a in response.css('a::attr(href)').getall():
            if a.endswith('.csv'):
                yield response.follow(a, self.save_csv)

    def save_csv(self, response):
        filename = response.url.split('/')[-1]
        with open(filename, 'wb') as f:
            f.write(response.body)
        self.log(f'Saved file {filename}')
```

## 6) Ejemplo con `requests` y `BeautifulSoup` (ver `src/scraper_example.py`)
- El script incluye:
  - comprobación de `robots.txt` con `urllib.robotparser`
  - reintentos y backoff
  - `time.sleep()` entre descargas

Usa `python -m src.scraper_example` como demo.

## 7) Cómo integrar lo descargado con el pipeline ETL
- Si descargas un CSV, colócalo en la carpeta del proyecto o pasa la ruta absoluta al `--input` del `main`.
- Asegúrate de inspeccionar las columnas: el pipeline asume nombres como `cliente`, `marca`, `concesionario`, `precio`.
- Si el CSV tiene otro esquema, usa `pandas` para preprocesarlo y guardarlo con el esquema esperado, o modifica `src/cleaning.py`.

## 8) Buenas prácticas éticas y legales
- Respeta términos de servicio del sitio.
- Para datos personales o sensibles, cumple con regulaciones locales (p.ej., GDPR).
