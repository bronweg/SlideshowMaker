import socket
import threading

import placement


def test_update_progress_rounds_up_and_reports():
    seen = []
    assert placement.update_progress(1, 3, seen.append) == 34
    assert seen == [34]


def test_update_progress_caps_at_100():
    assert placement.update_progress(5, 2, lambda _: None) == 100


def test_is_valid_image_by_mimetype():
    assert placement.is_valid_image("photo.png") is True
    assert placement.is_valid_image("photo.JPG") is True


def test_is_valid_image_rejects_non_image(tmp_path, require_ffmpeg):
    text = tmp_path / "notes.txt"
    text.write_text("not an image")
    assert placement.is_valid_image(str(text)) is False


def test_progress_parser_reports_out_time():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("localhost", 0))
    server.listen(1)
    seen = []
    thread = threading.Thread(target=placement.progress_parser, args=(server, 10.0, seen.append))
    thread.start()
    with socket.create_connection(server.getsockname()) as client:
        client.sendall(b"frame=1\nout_time_ms=2500000\nout_time_ms=N/A\nout_time_ms=10000000\n")
    thread.join(timeout=15)
    server.close()
    assert not thread.is_alive()
    assert seen == [25, 0, 100]
