"""Fetch and verify the OpenCV Zoo models and Open Model Zoo anti-spoof network."""
from hashlib import sha256, sha384
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1] / "model"
PAD_PATH = ROOT / "anti-spoof-mn3.onnx"
PAD_DIGEST = "6de4534964b723397b3e8c995cadcf43bc007cc2f9930b95ae25f76adccece5d1d4d058d0b15117b9e4a9f758424f92a"
PAD_URL = "https://storage.openvinotoolkit.org/repositories/open_model_zoo/public/2022.1/anti-spoof-mn3/anti-spoof-mn3.onnx"
MODELS = {
    "face_detection_yunet_2023mar": "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4",
    "face_recognition_sface_2021dec": "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79",
}


def fetch():
    if not PAD_PATH.exists() or sha384(PAD_PATH.read_bytes()).hexdigest() != PAD_DIGEST:
        with urlopen(PAD_URL, timeout=90) as response:
            data = response.read()
        if sha384(data).hexdigest() != PAD_DIGEST:
            raise ValueError("Unexpected checksum for anti-spoof-mn3.onnx")
        PAD_PATH.write_bytes(data)
    license_path = PAD_PATH.with_suffix(".LICENSE")
    if not license_path.exists():
        with urlopen("https://raw.githubusercontent.com/kprokofi/light-weight-face-anti-spoofing/master/LICENSE", timeout=30) as response:
            license_path.write_bytes(response.read())
    print("Verified", PAD_PATH.name)
    for stem, digest in MODELS.items():
        folder = stem.rsplit("_", 1)[0]
        path = ROOT / (stem + ".onnx")
        if not path.exists() or sha256(path.read_bytes()).hexdigest() != digest:
            url = f"https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/{folder}/{path.name}"
            with urlopen(url, timeout=90) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected checksum for {path.name}")
            path.write_bytes(data)
        print("Verified", path.name)
        license_path = ROOT / (folder + ".LICENSE")
        if not license_path.is_file():
            with urlopen(f"https://raw.githubusercontent.com/opencv/opencv_zoo/main/models/{folder}/LICENSE", timeout=30) as response:
                license_path.write_bytes(response.read())


if __name__ == "__main__":
    fetch()
