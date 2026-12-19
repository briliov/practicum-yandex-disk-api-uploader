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

    headers: list[str] = ['Product', 'Category', 'Price', 'Quantity', 'Total']
    for col_num, header in enumerate(headers):
        worksheet.write(0, col_num, header, header_format)

    for row_num, (_, row_data) in enumerate(df.iterrows(), start=1):
        if row_data['Product'] == 'TOTAL:':
            worksheet.write(row_num, 0, row_data['Product'], total_format)
            worksheet.write(row_num, 1, '', total_format)
            worksheet.write(
                row_num,
                2,
                '' if pd.isna(row_data['Price']) else row_data['Price'],
                total_format,
            )
            worksheet.write(
                row_num,
                3,
                '' if pd.isna(row_data['Quantity']) else row_data['Quantity'],
                total_format,
            )
            worksheet.write(row_num, 4, row_data['Total'], total_format)
        else:
            worksheet.write(row_num, 0, row_data['Product'], text_format)
            worksheet.write(row_num, 1, row_data['Category'], text_format)
            worksheet.write(row_num, 2, row_data['Price'], money_format)
            worksheet.write(row_num, 3, row_data['Quantity'], number_format)
            worksheet.write(row_num, 4, row_data['Total'], money_format)

    worksheet.set_column('A:A', 15)
    worksheet.set_column('B:B', 18)
    worksheet.set_column('C:C', 15)
    worksheet.set_column('D:D', 12)
    worksheet.set_column('E:E', 18)

    workbook.close()
    output.seek(0)
    return output.getvalue()
