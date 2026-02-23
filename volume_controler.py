import cv2
import math
import numpy as np
import mediapipe as mp
import streamlit as st
import av
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration
import threading

# Pycaw libraries for Windows Audio Control
import comtypes
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

st.set_page_config(page_title="Real-Time Volume Control", page_icon="🔊")
st.title("🔊 Real-Time Hand Gesture Volume Controller")
st.write("Click **START**. The volume bar and your PC volume will now update instantly with your finger movements.")

st.markdown("---")

# --- 1. SETUP MEDIAPIPE ---
@st.cache_resource
def init_mediapipe():
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
    mp_drawing = mp.solutions.drawing_utils
    return hands, mp_drawing, mp_hands

hands, mp_drawing, mp_hands = init_mediapipe()

# --- 2. AUDIO THREADING CACHE ---
# We use thread-local storage to hold the audio driver. 
# This prevents the app from lagging by stopping it from reloading the driver 30 times a second.
thread_local = threading.local()

def get_audio_volume():
    if not hasattr(thread_local, "volume"):
        comtypes.CoInitialize()
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        thread_local.volume = cast(interface, POINTER(IAudioEndpointVolume))
    return thread_local.volume

# --- 3. VIDEO PROCESSING CALLBACK ---
def video_frame_callback(frame: av.VideoFrame) -> av.VideoFrame:
    img = frame.to_ndarray(format="bgr24")
    img = cv2.flip(img, 1) # Mirror effect
    
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # Get coordinates for Thumb (Id 4) and Index Finger (Id 8)
            h, w, c = img.shape
            x1, y1 = int(hand_landmarks.landmark[4].x * w), int(hand_landmarks.landmark[4].y * h)
            x2, y2 = int(hand_landmarks.landmark[8].x * w), int(hand_landmarks.landmark[8].y * h)
            
            # Draw visual markers on the fingers
            cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
            
            # Calculate distance between fingers
            length = math.hypot(x2 - x1, y2 - y1)

            # --- REAL-TIME AUDIO CONTROL ---
            try:
                # Fetch the cached audio driver instantly
                volume = get_audio_volume()
                volRange = volume.GetVolumeRange()
                minVol, maxVol = volRange[0], volRange[1]
                
                # Interpolate length to volume limits (Adjusted range to 30-200 for better sensitivity)
                vol = np.interp(length, [30, 200], [minVol, maxVol])
                volBar = np.interp(length, [30, 200], [400, 150])
                volPer = np.interp(length, [30, 200], [0, 100])
                
                # Apply the volume to OS instantly
                volume.SetMasterVolumeLevel(vol, None)
                
                # Draw Volume Bar UI on the video
                cv2.rectangle(img, (50, 150), (85, 400), (0, 255, 0), 3)
                cv2.rectangle(img, (50, int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, f'{int(volPer)}%', (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 3)
                
            except Exception:
                pass # Fail silently if audio thread temporarily loses sync
                
    return av.VideoFrame.from_ndarray(img, format="bgr24")

# --- 4. START WEBRTC STREAM ---
webrtc_streamer(
    key="volume-control",
    mode=WebRtcMode.SENDRECV,
    rtc_configuration=RTCConfiguration(
        {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
    ),
    video_frame_callback=video_frame_callback,
    media_stream_constraints={"video": True, "audio": False},
    async_processing=True,
)