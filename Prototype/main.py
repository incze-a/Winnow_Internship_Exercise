import requests
import time

BASE = "http://localhost:8000"


def enqueue_video(video):
    print(requests.post(f"{BASE}/enqueue", params={"video": video}).json())

def enqueue_tags(tags):
    print(requests.post(f"{BASE}/enqueue", params={"tags": ",".join(tags)}).json())

def next_video():
    print("Playing next...")
    print(requests.post(f"{BASE}/next").json())

def status():
    print(requests.get(f"{BASE}/status").json())

if __name__ == "__main__":

    enqueue_video("banana1.mp4")
    enqueue_video("banana2.mp4")
    enqueue_tags(["bakery"])

    status()

    while True:
        s = requests.get(f"{BASE}/status").json()
        if not s["queue"]:
            break

        next_video()
        time.sleep(1)

    status()

    print("end")