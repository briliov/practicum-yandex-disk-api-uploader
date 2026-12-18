import io
import os

from dotenv import load_dotenv
import httpx
import xlsxwriter

load_dotenv()

TOKEN = os.getenv('YANDEX_DISK_TOKEN')

if not TOKEN:
    raise ValueError('YANDEX_DISK_TOKEN was not found in .env file')


class YandexDiskClient:
    """Simple HTTP client for interacting with Yandex Disk REST API."""

    def __init__(self, token: str) -> None:
        self.token: str = token
        self.base_url = 'https://cloud-api.yandex.net/v1/disk'
        self.headers: dict[str, str] = {'Authorization': f'OAuth {token}'}

    def _create_folder(self, folder_path: str) -> None:
        """Create a folder on Yandex Disk if it does not already exist."""
        params: dict[str, str] = {'path': folder_path}

        with httpx.Client() as client:
            response: httpx.Response = client.put(
                f'{self.base_url}/resources',
                headers=self.headers,
                params=params,
            )

        if response.status_code == 409:
            print(f'Folder {folder_path!r} already exists.')
            return

        response.raise_for_status()
        print(f'Folder {folder_path!r} created successfully.')

    def check_folder_exists(self, folder_path: str) -> bool:
        """Check whether a folder exists on Yandex Disk."""
        params: dict[str, str] = {'path': folder_path}

        with httpx.Client() as client:
            response: httpx.Response = client.get(
                f'{self.base_url}/resources',
                headers=self.headers,
                params=params,
            )

        if response.status_code == 200:
            return True
        if response.status_code == 404:
            return False

        response.raise_for_status()
        return False

    def get_upload_url(self, file_path: str, overwrite: bool = True) -> str:
        """Fetch a temporary pre-signed URL for uploading a file to Yandex Disk."""
        params: dict[str, str] = {
            'path': file_path,
            'overwrite': str(overwrite).lower(),
        }

        with httpx.Client() as client:
            response: httpx.Response = client.get(
                f'{self.base_url}/resources/upload',
                headers=self.headers,
                params=params,
            )

        response.raise_for_status()
        data: dict[str, object] = response.json()
        return str(data['href'])

    def upload_file(self, upload_url: str, file_content: bytes) -> None:
        """Upload binary file content to Yandex Disk using a pre-signed URL."""
        with httpx.Client() as client:
            response: httpx.Response = client.put(
                upload_url,
                content=file_content,
                headers={'Content-Type': 'application/octet-stream'},
            )

        response.raise_for_status()
        print('File uploaded successfully.')

    def publish_file(self, file_path: str) -> str:
        """Publish a file on Yandex Disk and return its public URL."""
        params: dict[str, str] = {'path': file_path}

        with httpx.Client() as client:
            response: httpx.Response = client.put(
                f'{self.base_url}/resources/publish',
                headers=self.headers,
                params=params,
            )
            response.raise_for_status()

            response = client.get(
                f'{self.base_url}/resources',
                headers=self.headers,
                params=params,
            )
            response.raise_for_status()

        data: dict[str, object] = response.json()
        return str(data.get('public_url', ''))

    def create_and_upload_excel(self, folder_path: str, filename: str) -> str:
        """Create an Excel workbook in memory, upload it to Yandex Disk, and return its public URL."""
        # 1. Check if target folder exists and create it if missing
        if not self.check_folder_exists(folder_path):
            print(f'Folder {folder_path!r} not found, creating...')
            self._create_folder(folder_path)

        # 2. Build full remote file path
        file_path: str = f'{folder_path}/{filename}.xlsx'

        # 3. Generate Excel workbook in memory buffer
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('Test Sheet')

        worksheet.write('A1', 'Hello, Yandex Disk!')
        worksheet.write('A2', 'This is our first uploaded report')
        worksheet.write('B1', 'Date')
        worksheet.write('B2', '2026')

        workbook.close()
        output.seek(0)

        # 4. Request pre-signed upload URL
        upload_url: str = self.get_upload_url(file_path)

        # 5. Upload binary content from buffer
        self.upload_file(upload_url, output.getvalue())

        # 6. Publish uploaded file and return public URL
        return self.publish_file(file_path)

    def get_download_url(self, file_path: str) -> str:
        """Fetch a temporary pre-signed URL for downloading a file from Yandex Disk."""
        params: dict[str, str] = {'path': file_path}

        with httpx.Client() as client:
            response: httpx.Response = client.get(
                f'{self.base_url}/resources/download',
                headers=self.headers,
                params=params,
            )

        response.raise_for_status()
        data: dict[str, object] = response.json()
        return str(data['href'])

    def download_file(self, file_path: str) -> bytes:
        """Download a file from Yandex Disk and return its binary content."""
        download_url: str = self.get_download_url(file_path)

        with httpx.Client(follow_redirects=True) as client:
            response: httpx.Response = client.get(download_url)

        response.raise_for_status()
        print(f'File {file_path!r} downloaded successfully.')
        return response.content

    def delete_file(self, file_path: str, permanently: bool = False) -> None:
        """Delete a file or folder from Yandex Disk (to trash or permanently)."""
        params: dict[str, str] = {
            'path': file_path,
            'permanently': str(permanently).lower(),
        }

        with httpx.Client() as client:
            response: httpx.Response = client.delete(
                f'{self.base_url}/resources',
                headers=self.headers,
                params=params,
            )

        response.raise_for_status()
        print(f'Resource {file_path!r} deleted successfully.')

    def move_file(
        self, from_path: str, to_path: str, overwrite: bool = False
    ) -> None:
        """Move or rename a file or folder on Yandex Disk."""
        params: dict[str, str] = {
            'from': from_path,
            'path': to_path,
            'overwrite': str(overwrite).lower(),
        }

        with httpx.Client() as client:
            response: httpx.Response = client.post(
                f'{self.base_url}/resources/move',
                headers=self.headers,
                params=params,
            )

        response.raise_for_status()
        print(f'Resource moved from {from_path!r} to {to_path!r}.')

    def unpublish_file(self, file_path: str) -> None:
        """Revoke public access for a file or folder on Yandex Disk."""
        params: dict[str, str] = {'path': file_path}

        with httpx.Client() as client:
            response: httpx.Response = client.put(
                f'{self.base_url}/resources/unpublish',
                headers=self.headers,
                params=params,
            )

        response.raise_for_status()
        print(f'Public access revoked for {file_path!r}.')

    def is_public(self, file_path: str) -> bool:
        """Check whether a file or folder is currently published on Yandex Disk."""
        params: dict[str, str] = {'path': file_path}

        with httpx.Client() as client:
            response: httpx.Response = client.get(
                f'{self.base_url}/resources',
                headers=self.headers,
                params=params,
            )

        response.raise_for_status()
        data: dict[str, object] = response.json()
        return data.get('public_url') is not None


def main() -> None:
    """Run full lifecycle demo for Yandex Disk file management."""
    load_dotenv()
    token: str | None = os.getenv('YANDEX_DISK_TOKEN')
    if not token:
        raise ValueError('YANDEX_DISK_TOKEN was not found in .env file')

    print('=' * 60)
    print('YANDEX DISK FILE MANAGEMENT')
    print('=' * 60)

    client = YandexDiskClient(token)

    folder: str = 'disk:/my_reports'
    archive_folder: str = 'disk:/archive'
    filename: str = 'report_2026'
    remote_file: str = f'{folder}/{filename}.xlsx'
    archived_file: str = f'{archive_folder}/{filename}.xlsx'

    try:
        print('\n1. Creating and uploading report...')
        public_url: str = client.create_and_upload_excel(folder, filename)
        print(f'   Public URL: {public_url}')

        print('\n2. Downloading report...')
        content: bytes = client.download_file(remote_file)
        with open('downloaded_report.xlsx', 'wb') as file_obj:
            file_obj.write(content)
        print(f'   Downloaded {len(content)} bytes')

        print('\n3. Moving report to archive...')
        if not client.check_folder_exists(archive_folder):
            client._create_folder(archive_folder)

        client.move_file(remote_file, archived_file)

        print('\n4. Checking public access status in new location...')
        is_pub: bool = client.is_public(archived_file)
        print(f'   Public access: {"active" if is_pub else "inactive"}')

        print('\n5. Revoking public access...')
        client.unpublish_file(archived_file)

        print('\n6. Deleting report from cloud...')
        client.delete_file(archived_file)

        print('\n' + '=' * 60)
        print('ALL OPERATIONS COMPLETED SUCCESSFULLY')
        print('=' * 60)
    except httpx.HTTPError as exc:
        print(f'\nHTTP Error: {exc}')


if __name__ == '__main__':
    main()
