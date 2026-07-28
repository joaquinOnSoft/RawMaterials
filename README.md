
# Raw Materials

Consulta el precio histórico de una materia prima (o cualquier ticker
soportado por Tiingo) en un rango de fechas dado, y genera un fichero
de texto por cada día con la cotización correspondiente.

Opciones:

  - `-h`, `--help`: Muestra la ayuda
  - `-s START`, `--start START`: Fecha de inicio en formato YYYYMMDD. Por defecto, un año antes de la fecha actual.
  - `-e END`, `--end END`: Fecha de fin en formato YYYYMMDD. Por defecto, la fecha de hoy.
  - `-t TICKER`, `--ticker TICKER`: Ticker de la materia prima a consultar. Por defecto "XAUUSD". Otros valores:  
     XAUUSD (Gold / US Dollar), XAGUSD (Silver / US Dollar), XPTUSD (Platinum / US Dollar)
  - `-o OUTPUT`, `--output OUTPUT`: Directorio donde se escribirán los ficheros. Por defecto, el directorio actual.

Uso:

```shell
    python tiingo_quotes.py [-s YYYYMMDD] [-e YYYYMMDD] [-t TICKER] [-o DIR]
```

Requiere un fichero `.env` (en el directorio actual o en el path indicado
por la variable de entorno DOTENV_PATH) con la variable:

``` properties
    TIINGO_API_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Ver: https://www.tiingo.com/documentation/end-of-day