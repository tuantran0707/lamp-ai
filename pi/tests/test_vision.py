from unittest.mock import Mock

import numpy as np
import pytest

from lamp_ai import vision
from lamp_ai.vision import Letterbox, PhoneDetector


def test_phone_window_keeps_hands_and_face_in_view():
    kp = [[0, 0, 0] for _ in range(17)]
    assert vision.phone_window(kp, 384, 216) == (0, 384)
    kp[0], kp[9], kp[10] = [0.5, 0.2, 0.7], [0.35, 0.8, 0.6], [0.65, 0.8, 0.6]
    assert vision.phone_window(kp, 384, 216) == (84, 216)
    kp[9][0], kp[10][0] = 0.6, 0.85
    left, width = vision.phone_window(kp, 384, 216)
    assert width == 216 and 84 < left <= 168
    kp[9][0] = 0.1
    assert vision.phone_window(kp, 384, 216) == (0, 384)


def test_letterbox_preserves_image_geometry_and_interpolates():
    image = np.array([[[0, 0, 0], [200, 200, 200]]], dtype=np.uint8)
    resize = Letterbox(2, 1, 4)
    square = resize.apply(image)
    assert square[1, :, 0].tolist() == [0, 50, 150, 200]
    assert not square[[0, 3]].any()
    assert resize.to_frame(0.25, 0.75) == (0.75, 0.0)


def test_phone_detector_reads_quantized_scores_and_respects_count():
    detector = PhoneDetector.__new__(PhoneDetector)
    detector.it = Mock()
    detector.inp = {"index": 0, "dtype": np.uint8}
    detector.outs = [{"index": 1}, {"index": 2, "quantization": (0.01, 0)}, {"index": 3}, {"index": 4}]
    detector.min_score = 0.4
    detector.phone_ids = {76}
    tensors = {
        1: np.array([[[0.1, 0.1, 0.3, 0.3], [0.5, 0.5, 0.7, 0.7]]]),
        2: np.array([[80, 90]], dtype=np.uint8),  # scores before class IDs
        3: np.array([[76, 76]]),
        4: np.array([1]),
    }
    detector.it.get_tensor.side_effect = tensors.__getitem__
    result = detector.run(np.zeros((2, 2, 3), dtype=np.uint8))
    assert len(result) == 1
    assert result[0] == ([0.1, 0.1, 0.3, 0.3], pytest.approx(0.8))


def test_phone_detector_rejects_raw_efficientdet_model(monkeypatch):
    interpreter = Mock()
    interpreter.get_input_details.return_value = [{"shape": (1, 320, 320, 3)}]
    interpreter.get_output_details.return_value = [{"shape": (1, 19206, 90)}, {"shape": (1, 19206, 4)}]
    monkeypatch.setattr(vision, "_interpreter", lambda *_: interpreter)
    with pytest.raises(ValueError, match="postprocessed boxes"):
        PhoneDetector("unused.tflite", 2, 0.32)


def test_yolo_phone_filters_classes_and_decodes_best_anchor():
    detector = vision.YoloPhoneDetector.__new__(vision.YoloPhoneDetector)
    detector.session = Mock()
    detector.input_name = "images"
    detector.min_score = 0.25
    output = np.zeros((1, 84, 4), dtype=np.float32)
    output[0, :4, :] = np.array([160, 192, 64, 128])[:, None]
    output[0, 4 + 67] = [0.24, 0.6, 0.5, 0.8]
    output[0, 4, 3] = 0.9  # person outranks phone
    detector.session.run.return_value = [output]
    frame = np.full((320, 320, 3), 255, np.uint8)
    (box, score), = detector.run(frame)
    assert box == pytest.approx([0.4, 0.4, 0.8, 0.6])
    assert score == pytest.approx(0.6)
    tensor = detector.session.run.call_args.args[1]["images"]
    assert tensor.shape == (1, 3, 320, 320) and tensor.max() == 1
    output[0, 4 + 67, 1:3] = 0
    assert detector.run(frame) == []
