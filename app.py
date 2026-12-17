import os, datetime, time, requests, json
from pathlib import Path
from picamera2 import Picamera2

def send_data(url, body_data, file_path):

    with open(file_path, "rb") as image_file:
        files = {"image": image_file}
        response = requests.post(url, data=body_data, files=files)

    if (response.json().get("status") == "success"):
        os.remove(file_path)
        return True
    
    return False

def main():
    current_dateTime = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    target_dir = "~/raspberrypi-image-sender/"
    full_dir = os.path.expanduser(target_dir)
    file_path = os.path.join(full_dir, "values.json")

    with open(file_path, "r") as file:
        data = json.load(file)

    file_name = f"device{data['device_id']}_plot{data['plot_id']}_{current_dateTime}.jpg"

    target_dir = "~/Pictures/"
    full_dir = os.path.expanduser(target_dir)
    file_path = os.path.join(full_dir, file_name)

    picam2 = Picamera2()
    try:
        config = picam2.create_still_configuration(main={"size": (3280, 2464)})
        picam2.configure(config)
        picam2.start()
        time.sleep(2)
        picam2.capture_file(file_path)
        time.sleep(2)
    finally:
        picam2.stop()

    url = f"http://{data['target_ip']}/save_image/"
    body_data = {
        "cameraID": data['device_id'],
        "plotID": data['plot_id']
    }

    if not send_data(url, body_data, file_path):
        return

    stale_images = list(Path(full_dir).glob('*.jpg'))

    for img in stale_images:
        if not send_data(url, body_data, img):
            break

if __name__ == "__main__":
    main()
