import cv2
import numpy as np
import tensorflow as tf

MODEL_PATH = "movenet_thunder.tflite"
INPUT_SIZE = 256
CONF_THRESHOLD = 0.2

# MoveNet keypoint indices
LEFT_SHOULDER = 5
RIGHT_SHOULDER = 6
LEFT_HIP = 11
RIGHT_HIP = 12


class PersonDetector:
    def __init__(self, model_path=MODEL_PATH, conf_threshold=CONF_THRESHOLD):
        self.conf_threshold = conf_threshold

        self.interpreter = tf.lite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()

        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        
        print("Input details:", self.input_details[0])
        print("Output details:", self.output_details[0])    
        print("Model input dtype:", self.input_details[0]["dtype"])
        print("Model input shape:", self.input_details[0]["shape"])

    def run_model(self, frame_bgr):
        """
        Returns keypoints with shape (17, 3).
        Each keypoint is [y, x, confidence], normalized to [0,1].
        """
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(frame_rgb, (INPUT_SIZE, INPUT_SIZE))

        expected_dtype = self.input_details[0]["dtype"]

        if expected_dtype == np.float32:
            input_tensor = resized.astype(np.float32)
        elif expected_dtype == np.uint8:
            input_tensor = resized.astype(np.uint8)
        else:
            raise ValueError(f"Unsupported input dtype: {expected_dtype}")

        input_tensor = np.expand_dims(input_tensor, axis=0)

        self.interpreter.set_tensor(self.input_details[0]["index"], input_tensor)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]["index"])

        return output[0, 0]

    def get_person_center(self, keypoints, frame_width, frame_height):
        """
        Returns (x_px, y_px) or None.
        Uses hip midpoint first.
        Falls back to shoulder midpoint if hips are too low-confidence.
        Rejects frame if neither is reliable.
        """
        left_hip = keypoints[LEFT_HIP]
        right_hip = keypoints[RIGHT_HIP]

        if left_hip[2] >= self.conf_threshold and right_hip[2] >= self.conf_threshold:
            y = (left_hip[0] + right_hip[0]) / 2.0
            x = (left_hip[1] + right_hip[1]) / 2.0
            return int(x * frame_width), int(y * frame_height)

        left_shoulder = keypoints[LEFT_SHOULDER]
        right_shoulder = keypoints[RIGHT_SHOULDER]

        if left_shoulder[2] >= self.conf_threshold and right_shoulder[2] >= self.conf_threshold:
            y = (left_shoulder[0] + right_shoulder[0]) / 2.0
            x = (left_shoulder[1] + right_shoulder[1]) / 2.0
            return int(x * frame_width), int(y * frame_height)

        return None

    def draw_keypoints(self, frame, keypoints):
        h, w, _ = frame.shape
        for y, x, conf in keypoints:
            if conf >= self.conf_threshold:
                px = int(x * w)
                py = int(y * h)
                cv2.circle(frame, (px, py), 4, (0, 255, 0), -1)

    def process_frame(self, frame):
        """
        Returns:
            center: (x, y) or None
            keypoints: (17, 3)
        """
        h, w, _ = frame.shape
        keypoints = self.run_model(frame)
        center = self.get_person_center(keypoints, w, h)
        return center, keypoints


def main():
    detector = PersonDetector()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open webcam.")
        return

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Failed to read frame.")
            break

        frame = cv2.flip(frame, 1)

        center, keypoints = detector.process_frame(frame)
        detector.draw_keypoints(frame, keypoints)

        if center is not None:
            x, y = center
            cv2.circle(frame, (x, y), 8, (0, 0, 255), -1)
            cv2.putText(
                frame,
                f"Person center: ({x}, {y})",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2,
                cv2.LINE_AA,
            )
        else:
            cv2.putText(
                frame,
                "Low confidence frame ignored",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2,
                cv2.LINE_AA,
            )

        cv2.imshow("MoveNet Thunder Detector", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()