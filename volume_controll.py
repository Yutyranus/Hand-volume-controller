import cv2
import mediapipe as mp
import math
import pyautogui
import numpy as np

try:
    from mediapipe.python.solutions import hands as mp_hands
    from mediapipe.python.solutions import drawing_utils as mp_draw
except:
    # import mediapipe.solutions.hands as mp_hands
    # import mediapipe.solutions.drawing_utils as mp_draw
    print("Import thành công")
    
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

print("Chương trình đang chạy... Nhấn 'q' để thoát.")

vol_bar = 400
vol_per = 0

while cap.isOpened():
    success, img = cap.read()
    if not success:
        print("Không thể kết nối Camera.")
        break
    img = cv2.flip(img, 1)
    h, w, c = img.shape
    
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            lm_list = []
            for id, lm in enumerate(hand_lms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
            
            if lm_list:
                # Ngón cái (ID: 4) và Ngón trỏ (ID: 8)
                x1, y1 = lm_list[4][1], lm_list[4][2]
                x2, y2 = lm_list[8][1], lm_list[8][2]

                cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
                cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
                cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)

                distance = math.hypot(x2 - x1, y2 - y1)

                if distance > 150:
                    pyautogui.press('volumeup')
                    cv2.putText(img, "Volume UP", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                elif distance < 40:
                    pyautogui.press('volumedown')
                    cv2.putText(img, "Volume DOWN", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                vol_bar = np.interp(distance, [20, 150], [400, 150])
                vol_per = np.interp(distance, [20, 150], [0, 100])

                cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
                cv2.rectangle(img, (50, int(vol_bar)), (85, 400), (255, 0, 0), cv2.FILLED)
                cv2.putText(img, f'{int(vol_per)} %', (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 0, 0), 3)
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)


    cv2.imshow("Hand Gesture Volume Control (Bypass)", img)


    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()