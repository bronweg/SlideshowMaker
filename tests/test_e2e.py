import subprocess

import pytest
from PIL import Image

import placement


@pytest.fixture
def media(tmp_path, require_ffmpeg):
    images = tmp_path / "images"
    images.mkdir()
    for i, color in enumerate(["red", "green", "blue"]):
        Image.new("RGB", (64, 48), color).save(images / f"img{i}.png")
    audio = tmp_path / "audio.wav"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=3", str(audio)],
        check=True,
    )
    return images, audio


def test_create_slideshow_generates_mp4(tmp_path, media):
    images, audio = media
    out = tmp_path / "out.mp4"
    progress = []

    placement.create_slideshow(str(images), str(audio), str(out), progress.append)

    info = placement.ffmpeg.probe(str(out))
    video = [s for s in info["streams"] if s["codec_type"] == "video"]
    assert len(video) == 1
    audio_streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
    assert float(audio_streams[0]["duration"]) == pytest.approx(3.0, abs=0.5)
    # The video stream is written at 1 fps and rounds up (3 s of audio gives 5 s of video).
    assert 3.0 <= float(video[0]["duration"]) <= 6.0
    assert progress[-1] == 100
