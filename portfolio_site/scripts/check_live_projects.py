import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from core.models import Project


def main():
    projects = Project.objects.exclude(live_url="").order_by("id")
    if not projects.exists():
        print("No live project URLs are configured.")
        return

    for project in projects:
        request = Request(project.live_url, headers={"User-Agent": "PortfolioLiveProjectCheck/1.0"})
        try:
            with urlopen(request, timeout=10) as response:
                print(f"{project.title}: HTTP {response.status}")
        except HTTPError as error:
            print(f"{project.title}: HTTP {error.code}")
        except Exception as error:
            print(f"{project.title}: unavailable ({type(error).__name__})")


if __name__ == "__main__":
    main()
