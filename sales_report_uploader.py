"""Automated sales report generator and Yandex Disk uploader."""

import pandas as pd

from yandex_uploader import YandexDiskClient  # noqa: F401


def prepare_data() -> pd.DataFrame:
    """Create a sales DataFrame with a calculated total column and summary row."""
    raw_data: dict[str, list[str | int]] = {
        'Product': ['Laptop', 'Mouse', 'Desk', 'Chair', 'Paper'],
        'Category': [
            'Electronics',
            'Electronics',
            'Furniture',
            'Furniture',
            'Stationery',
        ],
        'Price': [89990, 1500, 12990, 4990, 349],
        'Quantity': [5, 20, 3, 8, 50],
    }

    df: pd.DataFrame = pd.DataFrame(raw_data).assign(
        Total=lambda frame: frame['Price'] * frame['Quantity'],
    )

    total_row: pd.DataFrame = pd.DataFrame(
        {
            'Product': ['TOTAL:'],
            'Category': [''],
            'Price': [None],
            'Quantity': [None],
            'Total': [df['Total'].sum()],
        }
    )

    return pd.concat([df, total_row], ignore_index=True)
