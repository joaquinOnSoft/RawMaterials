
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

Genera un fichero por cada día incluido en el rango de fechas indicado, el cual incluye los siguientes campos:

| Field Name  | JSON Field  | Data Type | Description                                                                                     |                                                                                             |
| ----------- | ----------- | --------- | ----------------------------------------------------------------------------------------------- |
| Date        | date        | date      | The date this data pertains to.                                                                 |
| Open        | open        | float     | The opening price for the asset on the given date.                                              |
| High        | high        | float     | The high price for the asset on the given date.                                                 |
| Low         | low         | float     | The low price for the asset on the given date.                                                  |
| Close       | close       | float     | The closing price for the asset on the given date.                                              |
| Volume      | volume      | int64     | The number of shares traded for the asset.                                                      |
| Adj Open    | adjOpen     | float     | The adjusted opening price for the asset on the given date.                                     |
| Adj High    | adjHigh     | float     | The adjusted high price for the asset on the given date.                                        |
| Adj. Low    | adjLow      | float     | The adjusted low price for the asset on the given date.                                         |
| Adj. Close  | adjClose    | float     | The adjusted closing price for the asset on the given date.                                     |
| Adj. Volume | adjVolume   | int64     | The number of shares traded for the asset.                                                      |
| Dividend    | divCash     | float     | The dividend paid out on "date" (note that "date" will be the "exDate" for the dividend).       |
| Split       | splitFactor | float     | The factor used to adjust prices when a company splits, reverse splits, or pays a distribution. |

El fichero tiene este aspecto (para el formato txt), i.e. `XAGUSD-20220102.txt`:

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