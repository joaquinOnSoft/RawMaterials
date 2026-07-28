#!/usr/bin/env python3
"""
tiingo_quotes.py

Consulta el precio histórico de una materia prima (o cualquier ticker
soportado por Tiingo) en un rango de fechas dado, y genera un fichero
de texto por cada día con la cotización correspondiente.

Uso:
    python tiingo_quotes.py [-s YYYYMMDD] [-e YYYYMMDD] [-t TICKER] [-o DIR]

Requiere un fichero .env (en el directorio actual o en el path indicado
por la variable de entorno DOTENV_PATH) con la variable:
    TIINGO_API_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

Ver: https://www.tiingo.com/documentation/end-of-day
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

API_BASE_URL = "https://api.tiingo.com/tiingo/daily"
DATE_INPUT_FORMAT = "%Y%m%d"
DATE_API_FORMAT = "%Y-%m-%d"


class TiingoAPIError(Exception):
    """Error al comunicarse con la API de Tiingo."""


class TiingoClient:
    """Cliente sencillo para consultar precios diarios en la API de Tiingo."""

    def __init__(self, api_token: str, timeout: int = 15) -> None:
        if not api_token:
            raise ValueError("Se requiere un token de API de Tiingo válido.")
        self._api_token = api_token
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"Content-Type": "application/json"})

    def get_daily_prices(
        self, ticker: str, start_date: datetime, end_date: datetime
    ) -> list[dict[str, Any]]:
        """
        Obtiene las cotizaciones diarias de un ticker entre dos fechas.

        Args:
            ticker: Código del activo (ej. "XAUUSD"). xauusd (Gold / US Dollar),
            xagusd (Silver / US Dollar), xptusd (Platinum / US Dollar)
            start_date: Fecha de inicio del rango.
            end_date: Fecha de fin del rango.

        Returns:
            Lista de diccionarios con los datos diarios devueltos por la API.

        Raises:
            TiingoAPIError: Si la petición falla o la respuesta no es válida.
        """
        url = f"{API_BASE_URL}/{ticker.lower()}/prices"
        params = {
            "startDate": start_date.strftime(DATE_API_FORMAT),
            "endDate": end_date.strftime(DATE_API_FORMAT),
            "token": self._api_token,
        }

        try:
            response = self._session.get(url, params=params, timeout=self._timeout)
            response.raise_for_status()
        except requests.exceptions.RequestException as exc:
            raise TiingoAPIError(
                f"Error al consultar la API de Tiingo para '{ticker}': {exc}"
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise TiingoAPIError(
                "La respuesta de la API de Tiingo no es un JSON válido."
            ) from exc

        if not isinstance(data, list):
            # Tiingo devuelve un dict con "detail" cuando hay error (ticker no
            # encontrado, token inválido, etc.)
            detail = data.get("detail") if isinstance(data, dict) else data
            raise TiingoAPIError(f"Respuesta inesperada de la API de Tiingo: {detail}")

        return data


class QuoteFileWriter:
    """Genera los ficheros de texto con las cotizaciones diarias."""

    FIELD_LABELS = (
        ("Ticker", "ticker"),
        ("Currency", "currency"),
        ("Date", "date"),
        ("Close", "close"),
        ("High", "high"),
        ("Low", "low"),
        ("Open", "open"),
        ("Volume", "volume"),
        ("Adj Close", "adjClose"),
        ("Adj High", "adjHigh"),
        ("Adj Low", "adjLow"),
        ("Adj Open", "adjOpen"),
        ("Adj Volume", "adjVolume"),
        ("Div Cash", "divCash"),
        ("Split Factor", "splitFactor"),
    )

    def __init__(self, output_dir: Path) -> None:
        self._output_dir = output_dir
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def write_quote(self, ticker: str, currency: str, quote: dict[str, Any]) -> Path:
        """
        Escribe un fichero de texto con la cotización de un día concreto.

        Args:
            ticker: Código del activo. xauusd (Gold / US Dollar),
            xagusd (Silver / US Dollar), xptusd (Platinum / US Dollar)
            currency: Divisa de la cotización.
            quote: Diccionario con los datos diarios devueltos por la API.

        Returns:
            Ruta del fichero generado.
        """
        quote_date = datetime.strptime(quote["date"], "%Y-%m-%dT%H:%M:%S.%fZ")
        file_name = f"{ticker}-{quote_date.strftime(DATE_INPUT_FORMAT)}.txt"
        file_path = self._output_dir / file_name

        values = {**quote, "ticker": ticker, "currency": currency}

        lines = [
            f"{label}: {values.get(key)}" for label, key in self.FIELD_LABELS
        ]

        file_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return file_path


class TiingoQuoteDownloader:
    """Orquesta la descarga y volcado a fichero de las cotizaciones."""

    def __init__(self, client: TiingoClient, writer: QuoteFileWriter) -> None:
        self._client = client
        self._writer = writer

    def run(
        self, ticker: str, start_date: datetime, end_date: datetime, currency: str = "USD"
    ) -> list[Path]:
        """
        Descarga las cotizaciones del ticker en el rango dado y genera un
        fichero por cada día.

        Args:
            ticker: Código del activo a consultar.
            start_date: Fecha de inicio del rango.
            end_date: Fecha de fin del rango.
            currency: Divisa a mostrar en el fichero de salida.

        Returns:
            Lista de rutas de los ficheros generados.
        """
        quotes = self._client.get_daily_prices(ticker, start_date, end_date)

        if not quotes:
            print(
                f"Aviso: no se han encontrado cotizaciones para '{ticker}' "
                f"entre {start_date:%Y-%m-%d} y {end_date:%Y-%m-%d}.",
                file=sys.stderr,
            )
            return []

        generated_files = []
        for quote in quotes:
            file_path = self._writer.write_quote(ticker, currency, quote)
            generated_files.append(file_path)

        return generated_files


def parse_date(value: str) -> datetime:
    """Convierte una cadena YYYYMMDD en un objeto datetime."""
    try:
        return datetime.strptime(value, DATE_INPUT_FORMAT)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Fecha inválida '{value}'. El formato esperado es YYYYMMDD."
        ) from exc


def build_arg_parser() -> argparse.ArgumentParser:
    today = datetime.now()
    default_start = today - timedelta(days=365)

    parser = argparse.ArgumentParser(
        prog="tiingo_quotes.py",
        description=(
            "Consulta el precio de una materia prima en un rango de fechas "
            "utilizando la API de Tiingo, generando un fichero de texto por "
            "cada día con la cotización."
        ),
    )
    parser.add_argument(
        "-s",
        "--start",
        dest="start",
        type=parse_date,
        default=default_start,
        help=(
            "Fecha de inicio en formato YYYYMMDD. "
            "Por defecto, un año antes de la fecha actual."
        ),
    )
    parser.add_argument(
        "-e",
        "--end",
        dest="end",
        type=parse_date,
        default=today,
        help="Fecha de fin en formato YYYYMMDD. Por defecto, la fecha de hoy.",
    )
    parser.add_argument(
        "-t",
        "--ticker",
        dest="ticker",
        default="XAUUSD",
        help='Ticker de la materia prima a consultar. Por defecto "XAUUSD".',
    )
    parser.add_argument(
        "-o",
        "--output",
        dest="output",
        type=Path,
        default=Path.cwd(),
        help="Directorio donde se escribirán los ficheros. Por defecto, el directorio actual.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    if args.start > args.end:
        parser.error("La fecha de inicio no puede ser posterior a la fecha de fin.")

    # Carga el fichero .env (por defecto busca en el directorio actual,
    # o en la ruta indicada por DOTENV_PATH si está definida).
    dotenv_path = os.environ.get("DOTENV_PATH")
    load_dotenv(dotenv_path=dotenv_path)

    api_token = os.environ.get("TIINGO_API_TOKEN")
    if not api_token:
        parser.error(
            "No se ha encontrado la variable TIINGO_API_TOKEN. "
            "Defínela en un fichero .env o como variable de entorno."
        )

    client = TiingoClient(api_token=api_token)
    writer = QuoteFileWriter(output_dir=args.output)
    downloader = TiingoQuoteDownloader(client=client, writer=writer)

    try:
        generated_files = downloader.run(
            ticker=args.ticker.upper(), start_date=args.start, end_date=args.end
        )
    except TiingoAPIError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    for file_path in generated_files:
        print(f"Generado: {file_path}")

    print(f"Total de ficheros generados: {len(generated_files)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
