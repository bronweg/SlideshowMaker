import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

# talelle_setup creates ~/TalelleApps on import: point HOME at a temp dir first.
os.environ["HOME"] = tempfile.mkdtemp(prefix="slideshow-home-")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(REPO_ROOT))


@pytest.fixture
def require_ffmpeg():
    """Skip when ffmpeg/ffprobe are missing, unless REQUIRE_FFMPEG=1 (CI) makes that a failure."""
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return
    if os.environ.get("REQUIRE_FFMPEG") == "1":
        pytest.fail("ffmpeg/ffprobe not found on PATH but REQUIRE_FFMPEG=1")
    pytest.skip("ffmpeg/ffprobe not found on PATH")
