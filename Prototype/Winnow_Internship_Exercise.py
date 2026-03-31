import json

from fastapi import FastAPI, HTTPException
import subprocess
import os
from typing import List

app = FastAPI()

with open("videos_metadata.json") as f:
    metadata = json.load(f)["videos"]

state = {
    "status": "idle",
    "current_video": None,
    "queue": []
}

def find_by_tags(tags: List[str]):
    rez=[]
    for video in metadata:
        all_tags_flag=True #assume all tags present
        for tag in tags:
            if tag not in video["tags"]:
                all_tags_flag=False
        if all_tags_flag:
            rez.append(video["filename"])
    return rez

def play_video(video):
    path=os.path.join("./videos",video)
    if not(os.path.exists(path)):
        raise HTTPException(status_code=400, detail="Video not found")

    state["status"]="playing"
    state["current_video"]=video

    process = subprocess.Popen([ #this was copy pasted idk anything about video playback
        "ffplay",
        "-autoexit",
        "-fs",
        path
    ])
    process.wait()

    state["status"]="idle"
    state["current_video"]=None

@app.post("/enqueue")
def enqueue(video: str= None, tags: str= None):
    selected=[]
    if video not in [v['filename'] for v in metadata]:
        raise HTTPException(status_code=400, detail="Video not in metadata")
    if video:
        selected=[video]
    elif tags:
        tag_list = tags.split(",")
        selected=find_by_tags(tag_list)
        #no tags found??
        if not selected:
            raise HTTPException(status_code=400, detail="No matching tags")
    else:
        raise HTTPException(status_code=400, detail="No video or tags provided")

    state["queue"].extend(selected)

    return{
        "message": "Queued",
        "data": selected
    }

@app.post("/next")
def play_next():
    if not state["queue"]:
        raise HTTPException(status_code=400, detail="No queue/Queue empty")
    video=state["queue"].pop(0)
    play_video(video)
    return {
        "message": "Finished playing",
        "data": video
    }

@app.get("/status")
def status():
    return state

@app.post("/clear")
def clear():
    state["queue"].clear()
    return{
        "message": "Queue cleared"
    }

#PRIOR SOLUTION FOR REFERENCE BEFORE ADDING AND RETHINKING WITH QUEUE SYSTEM
'''
def stop_video(): 
    if state["process"]:
        state["process"].terminate()
        state["process"] = None
    state["status"] = "idle"
    state["current_video"] = None


@app.post("/play")
def play_video(video: str):
    video_path = os.path.join("./videos", video)
    stop_video() #stop current

    if not os.path.exists(video_path):
        raise HTTPException(status_code=400, detail="Video not found")


    try:
        process = subprocess.Popen([
            "ffplay",
            "-autoexit",
            "-fs",
            video_path
        ])

        state["process"] = process
        state["status"] = "playing"
        state["current_video"] = video

        return {"message": "Playing video", "video": video}

    except Exception as e:
        state["status"] = "error"
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/stop") #again not used in new solution
def stop():
    stop_video()
    return {"message": "Stopped"}
'''
