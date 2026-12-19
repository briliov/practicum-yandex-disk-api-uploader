"""Automated sales report generator and Yandex Disk uploader."""

import io

import pandas as pd
import xlsxwriter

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


def create_excel_report(df: pd.DataFrame) -> bytes:
    """Build a styled Excel workbook in memory and return its binary content."""
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet('Sales')

    header_format = workbook.add_format(
        {
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
        }
    )
    text_format = workbook.add_format(
        {
            'border': 1,
            'align': 'left',
        }
    )
    number_format = workbook.add_format(
        {
            'border': 1,
            'num_format': '# ##0',
            'align': 'right',
        }
    )
    money_format = workbook.add_format(
        {
            'border': 1,
            'num_format': '# ##0 ₽',
            'align': 'right',
        }
    )
    total_format = workbook.add_format(
        {
            'bold': True,
            'border': 1,
            'num_format': '# ##0 ₽',
            'align': 'right',
            'bg_color': '#D9E1F2',
        }
    )

    col_formats = {
        'Product': text_format,
        'Category': text_format,
        'Price': money_format,
        'Quantity': number_format,
        'Total': money_format,
    }

    for col_num, col_name in enumerate(df.columns):
        worksheet.write(0, col_num, str(col_name), header_format)

    for row_num, row in enumerate(df.itertuples(index=False), start=1):
        is_total: bool = row[0] == 'TOTAL:'
        for col_num, (col_name, value) in enumerate(zip(df.columns, row)):
            cell_fmt = total_format if is_total else col_formats[str(col_name)]
            clean_val = '' if pd.isna(value) else value
            worksheet.write(row_num, col_num, clean_val, cell_fmt)

    worksheet.set_column('A:A', 15)
    worksheet.set_column('B:B', 18)
    worksheet.set_column('C:C', 15)
    worksheet.set_column('D:D', 12)
    worksheet.set_column('E:E', 18)

    workbook.close()
    return output.getvalue()
