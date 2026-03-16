param(
    [string]$Input = "concesionario_sucio.csv",
    [string]$Output = "cleaned.parquet",
    [string]$PricePolicy = "abs"
)

Write-Host "Creando y activando entorno virtual..."
python -m venv .venv
.\.venv\Scripts\Activate.ps1

Write-Host "Instalando dependencias (requirements.txt)..."
pip install -r requirements.txt

Write-Host "Ejecutando pipeline (input=$Input output=$Output price-policy=$PricePolicy)"
python -m src.main --input $Input --output $Output --price-policy $PricePolicy

Write-Host "Pipeline finalizado. Archivo de salida: $Output"
