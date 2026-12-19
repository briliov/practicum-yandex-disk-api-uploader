"""Automated sales report generator and Yandex Disk uploader."""

import io

import pandas as pd
import xlsxwriter

from yandex_uploader import YandexDiskClient  # noqa: F401
from datetime import datetime
import io
import os

from dotenv import load_dotenv
import httpx
import pandas as pd
import xlsxwriter

from yandex_uploader import YandexDiskClient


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


def get_filename_with_date() -> str:
    """Generate an Excel report filename with the current date and time."""
    timestamp: str = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    return f'sales_report_{timestamp}.xlsx'


def main() -> None:
    """Run the end-to-end sales report generation and upload pipeline."""
    load_dotenv()
    token: str | None = os.getenv('YANDEX_DISK_TOKEN')
    if not token:
        raise ValueError('YANDEX_DISK_TOKEN was not found in .env file')

    print('\n' + '=' * 60)
    print('AUTOMATED SALES REPORT ON YANDEX DISK')
    print('=' * 60)

    try:
        print('\n1. Preparing sales data...')
        df: pd.DataFrame = prepare_data()
        total_sales: float = float(
            df.loc[df['Product'] == 'TOTAL:', 'Total'].iloc[0]
        )
        print(f'   Created {len(df)} rows')
        print(f'   Total sales amount: {total_sales:,.0f} RUB')

        print('\n2. Generating Excel report in memory...')
        file_content: bytes = create_excel_report(df)
        print(f'   Report size: {len(file_content)} bytes')

        print('\n3. Generating filename with timestamp...')
        filename: str = get_filename_with_date()
        print(f'   Filename: {filename}')

        print('\n4. Uploading report to Yandex Disk...')
        client = YandexDiskClient(token)
        file_path: str = f'disk:/{filename}'
        upload_url: str = client.get_upload_url(file_path)
        client.upload_file(upload_url, file_content)

        print('\n5. Publishing report and fetching public URL...')
        public_url: str = client.publish_file(file_path)

        print('\n' + '=' * 60)
        print('DONE!')
        print('=' * 60)
        print('\nReport uploaded to Yandex Disk')
        print(f'Filename: {filename}')
        print(f'\nPublic URL: {public_url}')
        print('\nYou can open this link in your browser or copy it.')
    except httpx.HTTPError as exc:
        print(f'\nHTTP Error: {exc}')


if __name__ == '__main__':
    main()
