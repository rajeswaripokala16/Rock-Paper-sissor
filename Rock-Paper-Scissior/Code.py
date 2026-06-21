import cv2
import mediapipe as mp
import random
import time
from collections import deque

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

def get_gesture(hand_landmarks):
    tips = [8, 12, 16, 20]
    fingers = []
    for tip in tips:
        fingers.append(hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y)
    if sum(fingers) == 0:
        return "rock"
    elif fingers[0] and fingers[1] and not fingers[2] and not fingers[3]:
        return "scissors"
    elif all(fingers):
        return "paper"
    else:
        return "unknown"

def decide_winner(user, computer):
    if user == computer:
        return "Draw"
    win_dict = {"rock": "scissors", "scissors": "paper", "paper": "rock"}
    if win_dict[user] == computer:
        return "You win!"
    else:
        return "Computer wins!"

cap = cv2.VideoCapture(0)
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
user_score = comp_score = 0
history = deque(maxlen=5)

round_active = False
user_move = "None"
comp_move = "None"
result = ""
hold_start = 0
last_valid = None

instructions = [
    "Show your gesture for a second to play!",
    "r: reset, q: quit"
]

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    gesture = "None"
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            gesture = get_gesture(hand_landmarks)
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # Detect if gesture is held for 1 second
    now = time.time()
    if gesture in ("rock", "paper", "scissors"):
        if last_valid == gesture:
            if now - hold_start > 1.0 and not round_active:
                user_move = gesture
                comp_move = random.choice(["rock", "paper", "scissors"])
                result = decide_winner(user_move, comp_move)
                if "win" in result.lower():
                    user_score += 1
                elif "computer" in result.lower():
                    comp_score += 1
                history.appendleft(f"You: {user_move}, Comp: {comp_move} --> {result}")
                round_active = True
        else:
            hold_start = now
            last_valid = gesture
    else:
        last_valid = None
        hold_start = now

    # Display instructions
    for idx, line in enumerate(instructions):
        cv2.putText(frame, line, (10, 40 + 30*idx), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 223, 186), 2)

    # Overlay moves and score
    cv2.putText(frame, f"Your Move: {user_move}", (10, h - 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 255, 50), 2)
    cv2.putText(frame, f"Computer:  {comp_move}", (10, h - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 50, 255), 2)
    cv2.putText(frame, f"{result}", (w // 2 - 130, 80), cv2.FONT_HERSHEY_DUPLEX, 1.1, (0, 200, 255), 3)
    score_disp = f"Your Score: {user_score}    Computer: {comp_score}"
    cv2.putText(frame, score_disp, (w // 2 - 160, h - 20), cv2.FONT_HERSHEY_COMPLEX, 0.95, (0, 0, 0), 3)
    cv2.putText(frame, score_disp, (w // 2 - 160, h - 20), cv2.FONT_HERSHEY_COMPLEX, 0.92, (255, 255, 255), 1)

    # Show last 5 moves/results
    base = h - 180
    for i, entry in enumerate(history):
        cv2.putText(frame, entry, (w - 420, base + 25 * i), cv2.FONT_HERSHEY_PLAIN, 1.5, (237, 138, 255), 2)

    if round_active:
        # Wait for hand to go away before next round
        if gesture == "unknown" or gesture == "None":
            user_move = comp_move = result = ""
            round_active = False

    key = cv2.waitKey(1)
    if key == ord('r'):
        user_score = comp_score = 0
        history.clear()
    elif key == ord('q'):
        break

    cv2.imshow("Rock-Paper-Scissors Gesture Game", frame)

cap.release()
cv2.destroyAllWindows()
