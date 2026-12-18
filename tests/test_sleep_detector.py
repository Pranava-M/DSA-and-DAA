"""Tests for the Sleep Detector's eye-aspect-ratio maths and web page (no camera needed)."""
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("mediapipe")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DSA and DAA" / "Sleep _ Detector" / "Sleep-Detector-main" / "sleep_detector"))
import app as sleep_app  # noqa: E402

EYE = [0, 1, 2, 3, 4, 5]


def eye(opening):
    """Six eye landmarks (corner, two top, corner, two bottom) for an eye `opening` units tall and 30 wide."""
    return np.array([(0, 0), (10, -opening), (20, -opening), (30, 0), (20, opening), (10, opening)], dtype=float)


def test_open_eye_scores_above_the_sleep_threshold():
    assert sleep_app.eye_aspect_ratio(eye(6), EYE) > 0.25


def test_closed_eye_scores_below_the_sleep_threshold():
    assert sleep_app.eye_aspect_ratio(eye(1), EYE) < 0.25


def test_index_page_renders():
    client = sleep_app.app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"video_feed" in response.data
