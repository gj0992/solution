# solution.py
from __future__ import annotations

import re
from typing import Callable, Dict

import pandas as pd


def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    # zwraca pusty dataframe w razie błędu
    def empty_df() -> pd.DataFrame:
        return pd.DataFrame([])

    # whitelist dla nazw kolumn
    label_re = re.compile(r"^[A-Za-z_]+$")

    # parser roli
    role_re = re.compile(r"^\s*([A-Za-z_]+)\s*([+\-*])\s*([A-Za-z_]+)\s*$")

    def is_valid_label(x: object) -> bool:
        return isinstance(x, str) and bool(label_re.fullmatch(x))

    # walidacja typu df
    if not isinstance(df, pd.DataFrame):
        return empty_df()

    # walidacja nowej kolumny
    if not is_valid_label(new_column):
        return empty_df()

    # kolizja nowej nazwy z istniejącą kolumną
    if new_column in df.columns:
        return empty_df()

    # walidacja wszystkich nazw kolumn w df
    cols = list(df.columns)
    if any(not is_valid_label(c) for c in cols):
        return empty_df()

    # walidacja i parsowanie roli
    if not isinstance(role, str):
        return empty_df()

    m = role_re.fullmatch(role)
    if not m:
        return empty_df()

    left, op, right = m.group(1), m.group(2), m.group(3)

    # sprawdzenie czy kolumny istnieją
    if left not in df.columns or right not in df.columns:
        return empty_df()

    # bezpieczne mapowanie operatorów bez eval
    ops: Dict[str, Callable[[pd.Series, pd.Series], pd.Series]] = {
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
    }

    try:
        # kopia, żeby nie modyfikować wejściowego df
        result = df.copy(deep=True)
        result[new_column] = ops[op](result[left], result[right])
        return result
    except Exception:
        # jeżeli dtype’y albo dane powodują błąd, zwracamy pusty df
        return empty_df()