import os
import sys
from pathlib import Path
import django

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from portfolio.services.sync_service import sync_portfolio_data  # noqa: E402


if __name__ == '__main__':
    result = sync_portfolio_data()
    print('Synchronization complete:', result)
