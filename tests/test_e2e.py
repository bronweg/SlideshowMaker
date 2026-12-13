import subprocess

import pytest
from PIL import Image

import placement


@pytest.fixture
def make_media(tmp_path, require_ffmpeg):
    def make(image_count, audio_seconds):
        images = tmp_path / "images"
        images.mkdir()
        colors = ["red", "green", "blue", "yellow", "white"]
        for i in range(image_count):
            Image.new("RGB", (64, 48), colors[i % len(colors)]).save(images / f"img{i}.png")
        audio = tmp_path / "audio.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=d={audio_seconds}", str(audio)],
            check=True,
        )
        return images, audio

    return make


@pytest.mark.parametrize("image_count, audio_seconds", [(3, 3), (10, 12)])
def test_create_slideshow_generates_mp4(tmp_path, make_media, image_count, audio_seconds):
    images, audio = make_media(image_count, audio_seconds)
    out = tmp_path / "out.mp4"
    progress = []

    placement.create_slideshow(str(images), str(audio), str(out), progress.append)

    info = placement.ffmpeg.probe(str(out))
    video = [s for s in info["streams"] if s["codec_type"] == "video"]
    assert len(video) == 1
    audio_streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
    audio_duration = float(audio_streams[0]["duration"])
    assert audio_duration == pytest.approx(audio_seconds, abs=0.5)
    # The output is trimmed to the audio length: no silent tail of the last image.
    assert float(video[0]["duration"]) == pytest.approx(audio_duration, abs=1.0)
    assert progress[-1] == 100
