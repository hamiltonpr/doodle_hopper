import urllib.request

url = "https://tfhub.dev/google/lite-model/movenet/singlepose/thunder/3?lite-format=tflite"
output_path = "movenet_thunder.tflite"

print("Downloading model...")
urllib.request.urlretrieve(url, output_path)
print("Done.")