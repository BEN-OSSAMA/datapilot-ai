import csv
import io
import json
import os
import zipfile

import pandas as pd
import psycopg
from fastapi import HTTPException
from openpyxl import load_workbook
from psycopg import sql

LIMIT = 4_000_000
ROWS = 10000


def frame(records):
    headers = [str(v).strip() if v is not None else "" for v in next(records)]
    if (
        not 1 <= len(headers) <= 50
        or len(set(headers)) != len(headers)
        or any(not h or len(h) > 100 or "\0" in h for h in headers)
    ):
        raise ValueError
    data = []
    for row in records:
        if (
            len(data) >= ROWS
            or len(row) != len(headers)
            or any(len(str(v)) > 4096 or "\0" in str(v) for v in row)
        ):
            raise ValueError
        data.append(
            [None if v is None or not str(v).strip() else str(v).strip() for v in row]
        )
    if not data:
        raise ValueError
    return pd.DataFrame(data, columns=headers)


def excel(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.filelist) > 200 or sum(i.file_size for i in z.filelist) > 12000000:
            raise ValueError
        for item in z.filelist:
            content = z.read(item).replace(b"\0", b"").lower()
            if (
                b"<!doctype" in content
                or b"<!entity" in content
                or item.filename.lower().endswith(".bin")
            ):
                raise ValueError
    book = load_workbook(io.BytesIO(raw), read_only=True, keep_links=False)
    try:
        sheet = book.worksheets[0]
        if (sheet.max_row or 0) > ROWS + 1 or (sheet.max_column or 0) > 50:
            raise ValueError
        sheet.reset_dimensions()
        width = None
        for row in sheet.rows:
            if any(cell.data_type in ("f", "e") for cell in row):
                raise ValueError
            if width is None:
                width = len(row)
            # XLSX omits trailing blank cells from the worksheet XML.
            yield [cell.value for cell in row] + [None] * (width - len(row))
    finally:
        book.close()


def upload(file):
    raw = file.file.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise HTTPException(413, "Maximum upload is 4 MB")
    name = (file.filename or "").lower()
    try:
        if name.endswith(".csv"):
            return frame(csv.reader(io.StringIO(raw.decode("utf-8-sig")), strict=True))
        if name.endswith(".xlsx"):
            return frame(excel(raw))
    except Exception:  # noqa: BLE001 - sanitize provider errors
        raise HTTPException(422, "Malformed file or unsupported worksheet") from None
    raise HTTPException(
        422,
        "Use UTF-8 CSV or formula-free XLSX with unique headers, rectangular rows, up to 10000 rows and 50 columns",
    )


def sources():
    try:
        tables = json.loads(os.getenv("PG_TABLES", "{}"))
        if not isinstance(tables, dict) or any(
            not alias
            or "/" in alias
            or alias in {".", ".."}
            or not isinstance(pair, list)
            or len(pair) != 2
            or not all(isinstance(part, str) and part.strip() for part in pair)
            for alias, pair in tables.items()
        ):
            raise ValueError
        return tables
    except ValueError:
        raise HTTPException(503, "Invalid source configuration") from None


def postgres(alias):
    tables = sources()
    if alias not in tables:
        raise HTTPException(404, "Unknown source")
    try:
        schema, table = tables[alias]
        with psycopg.connect(
            os.environ["PG_DSN"],
            connect_timeout=5,
            options="-c statement_timeout=15000",
            sslmode="verify-full",
        ) as conn:
            conn.read_only = True
            with conn.cursor(name="snapshot") as cur:
                cur.execute(
                    sql.SQL("SELECT * FROM {} LIMIT 10001").format(
                        sql.Identifier(schema, table)
                    )
                )

                def rows():
                    first = cur.fetchone()
                    yield [c.name for c in cur.description]
                    if first is not None:
                        yield first
                    yield from cur

                return frame(rows())
    except Exception:  # noqa: BLE001 - sanitize provider errors
        raise HTTPException(502, "Read failed or source exceeds import limits")
