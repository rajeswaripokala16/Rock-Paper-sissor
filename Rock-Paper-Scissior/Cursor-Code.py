import cv2
import mediapipe as mp
import pyautogui
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8)
mp_draw = mp.solutions.drawing_utils

w_scr, h_scr = pyautogui.size()

def get_cursor_position(frame, landmark):
    h_cam, w_cam, _ = frame.shape
    x = int(landmark.x * w_cam)
    y = int(landmark.y * h_cam)
    # Scale camera coordinates to screen
    screen_x = np.interp(x, [0, w_cam], [0, w_scr])
    screen_y = np.interp(y, [0, h_cam], [0, h_scr])
    return screen_x, screen_y

cap = cv2.VideoCapture(0)
click_down = False

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        # Get coordinates for index fingertip (landmark 8) and thumb tip (landmark 4)
        index_tip = hand_landmarks.landmark[8]
        thumb_tip = hand_landmarks.landmark[4]
        
        # Map camera coords to screen coords
        screen_x, screen_y = get_cursor_position(frame, index_tip)
        pyautogui.moveTo(screen_x, screen_y, duration=0.01)
        
        # Check for pinch gesture (distance between tips)
        ix, iy = int(index_tip.x * w), int(index_tip.y * h)
        tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)
        cv2.circle(frame, (ix, iy), 12, (0,255,255), -1)
        distance = np.hypot(ix - tx, iy - ty)
        if distance < 35:
            if not click_down:
                pyautogui.click()
                click_down = True
            cv2.putText(frame, "Click!", (ix + 40, iy), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
        else:
            click_down = False

    cv2.imshow("Virtual Mouse (Hand Gesture Controlled)", frame)
    if cv2.waitKey(1) == 27:  # ESC key
        break

cap.release()
cv2.destroyAllWindows()
