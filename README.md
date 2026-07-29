
# Raw Materials

Consulta el precio histórico de una materia prima (o cualquier ticker
soportado por [Tiingo](https://www.tiingo.com/documentation/end-of-day))) en un rango de fechas dado, y genera un fichero
de texto por cada día con la cotización correspondiente.

Opciones:

  - `-h`, `--help`: Muestra la ayuda
  - `-s START`, `--start START`: Fecha de inicio en formato YYYYMMDD. Por defecto, un año antes de la fecha actual.
  - `-e END`, `--end END`: Fecha de fin en formato YYYYMMDD. Por defecto, la fecha de hoy.
  - `-t TICKER`, `--ticker TICKER`: Ticker de la materia prima a consultar. Por defecto "XAUUSD". Otros valores:  
     XAUUSD (Gold / US Dollar), XAGUSD (Silver / US Dollar), XPTUSD (Platinum / US Dollar)
  - `-o OUTPUT`, `--output OUTPUT`: Directorio donde se escribirán los ficheros. Por defecto, el directorio actual.
  - `-f FORMAT`, `--fornat FORMAT`: Formato de salida. Posibles valores `txt` o `pdf`. Por defecto, `txt`

Uso:

```shell
    python tiingo_quotes.py [-s YYYYMMDD] [-e YYYYMMDD] [-t TICKER] [-o DIR]
```

Requiere un fichero `.env` (en el directorio actual o en el path indicado
por la variable de entorno DOTENV_PATH) con la variable:

``` properties
    TIINGO_API_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Genera un fichero por cada día incluido en el rango de fechas indicado.
El fichero tiene este aspecto, i.e. `XAGUSD-20220102.txt`:

```
Ticker: XAGUSD
Currency: USD
Date: 2022-01-02T00:00:00.000Z
Close: 23.292
High: 23.407
Low: 23.286
Open: 23.3525
Volume: 0
Adj Close: 23.292
Adj High: 23.407
Adj Low: 23.286
Adj Open: 23.3525
Adj Volume: 0
Div Cash: 0.0
Split Factor: 1.0
```