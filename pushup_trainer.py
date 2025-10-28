import cv2
import mediapipe as mp
import numpy as np
from datetime import datetime
import time

# Initialize MediaPipe's Pose solution and drawing utilities
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Configuration parameters
CONFIG = {
    'visibility_threshold': 0.8,
    'elbow_angle_up': 155,
    'elbow_angle_down': 90,
    'back_angle_min': 145,
    'elbow_tuck_angle': 65,
    'smoothing_window': 5,  # Number of frames for angle smoothing
    'rep_timeout': 10,  # Seconds before resetting if rep is not completed
}

class AngleBuffer:
    def __init__(self, size=5):
        self.size = size
        self.values = []
    
    def add(self, value):
        self.values.append(value)
        if len(self.values) > self.size:
            self.values.pop(0)
    
    def get_average(self):
        if not self.values:
            return 0
        return sum(self.values) / len(self.values)

def calculate_angle(a, b, c):
    """Calculates the angle between three points with improved stability."""
    if any(None in point for point in [a, b, c]):
        return None
        
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    
    # Check for zero-length vectors
    ba = a - b
    bc = c - b
    if np.all(ba == 0) or np.all(bc == 0):
        return None
        
    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    # Handle floating point errors
    cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
    angle = np.arccos(cosine_angle) * 180.0 / np.pi
    
    return angle

class PushUpAnalyzer:
    def __init__(self):
        self.elbow_angle_buffer = AngleBuffer(CONFIG['smoothing_window'])
        self.back_angle_buffer = AngleBuffer(CONFIG['smoothing_window'])
        self.rep_start_time = time.time()
        self.stats = {
            'total_reps': 0,
            'good_form_reps': 0,
            'poor_form_reps': 0,
            'session_start': datetime.now(),
            'last_rep_duration': 0
        }

# --- Main Program ---

cap = cv2.VideoCapture(0)

# Video Recording Setup
frame_width = int(cap.get(3))
frame_height = int(cap.get(4))
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = f'pushup_session_{timestamp}.mp4'
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_path, fourcc, 20.0, (frame_width, frame_height))

# Initialize the PushUp Analyzer
analyzer = PushUpAnalyzer()
state = 'get_ready'
feedback = ''
last_rep_time = time.time()

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

       
        avg_back_angle = 0
        avg_elbow_angle = 0

        try:
            landmarks = results.pose_landmarks.landmark

            # --- 1. GET COORDINATES & VISIBILITY ---
            l_shoulder_val = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            l_elbow_val = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value]
            l_hip_val = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
            l_ankle_val = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value]
            r_shoulder_val = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            r_elbow_val = landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value]
            r_hip_val = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
            r_ankle_val = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

            # --- 2. CHECK VISIBILITY OF KEY LANDMARKS ---
            is_body_visible = all(lm.visibility > CONFIG['visibility_threshold'] for lm in [l_shoulder_val, l_elbow_val, l_hip_val, r_shoulder_val, r_elbow_val, r_hip_val])

            # Get coordinates for key points
            l_shoulder = [l_shoulder_val.x, l_shoulder_val.y]
            l_elbow = [l_elbow_val.x, l_elbow_val.y]
            l_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            l_hip = [l_hip_val.x, l_hip_val.y]
            l_ankle = [l_ankle_val.x, l_ankle_val.y]
            
            r_shoulder = [r_shoulder_val.x, r_shoulder_val.y]
            r_elbow = [r_elbow_val.x, r_elbow_val.y]
            r_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
            r_hip = [r_hip_val.x, r_hip_val.y]
            r_ankle = [r_ankle_val.x, r_ankle_val.y]

            # --- 3. CALCULATE ANGLES AND FORM WITH SMOOTHING ---
            left_elbow_angle = calculate_angle(l_shoulder, l_elbow, l_wrist)
            right_elbow_angle = calculate_angle(r_shoulder, r_elbow, r_wrist)
            left_back_angle = calculate_angle(l_shoulder, l_hip, l_ankle)
            right_back_angle = calculate_angle(r_shoulder, r_hip, r_ankle)
            
            if all(angle is not None for angle in [left_elbow_angle, right_elbow_angle]):
                analyzer.elbow_angle_buffer.add((left_elbow_angle + right_elbow_angle) / 2)
            if all(angle is not None for angle in [left_back_angle, right_back_angle]):
                analyzer.back_angle_buffer.add((left_back_angle + right_back_angle) / 2)
            
            avg_elbow_angle = analyzer.elbow_angle_buffer.get_average()
            avg_back_angle = analyzer.back_angle_buffer.get_average()
            
            # Form analysis with multiple criteria
            form_issues = []
            
            # Check elbow positioning
            left_elbow_tuck = calculate_angle(l_hip, l_shoulder, l_elbow)
            right_elbow_tuck = calculate_angle(r_hip, r_shoulder, r_elbow)
            if left_elbow_tuck > CONFIG['elbow_tuck_angle'] or right_elbow_tuck > CONFIG['elbow_tuck_angle']:
                form_issues.append("TUCK ELBOWS")
            
            # Check back alignment
            if avg_back_angle < CONFIG['back_angle_min']:
                form_issues.append("STRAIGHTEN BACK")
            
            form_feedback = "GOOD FORM" if not form_issues else " & ".join(form_issues)

            # --- 4. ENHANCED STATE MACHINE LOGIC ---
            current_time = time.time()
            
            if state == 'get_ready':
                if is_body_visible and avg_back_angle > CONFIG['back_angle_min'] and avg_elbow_angle > CONFIG['elbow_angle_up']:
                    state = 'ready'
                    feedback = form_feedback
                    analyzer.rep_start_time = current_time
                else:
                    feedback = "GET INTO PLANK POSITION"

            elif state == 'ready':
                if avg_elbow_angle < CONFIG['elbow_angle_down']:
                    state = 'down'
                    feedback = form_feedback
                elif current_time - analyzer.rep_start_time > CONFIG['rep_timeout']:
                    state = 'get_ready'
                    feedback = "TIMEOUT - RESET POSITION"

            elif state == 'down':
                if avg_elbow_angle > CONFIG['elbow_angle_up']:
                    # Complete rep
                    analyzer.stats['total_reps'] += 1
                    if form_feedback == "GOOD FORM":
                        analyzer.stats['good_form_reps'] += 1
                    else:
                        analyzer.stats['poor_form_reps'] += 1
                    
                    analyzer.stats['last_rep_duration'] = current_time - analyzer.rep_start_time
                    analyzer.rep_start_time = current_time
                    
                    state = 'ready'
                    feedback = "REP COUNTED!"

        except Exception as e:
            state = 'get_ready' 
            feedback = "NO BODY DETECTED"

        # --- 5. ENHANCED UI RENDERING ---
        
        # Determine feedback box color based on form and state
        if "TUCK ELBOWS" in feedback or "STRAIGHTEN" in feedback:
            feedback_box_color = (0, 0, 255)  # Red for form corrections
        elif "GOOD" in feedback:
            feedback_box_color = (0, 150, 0)  # Green for good form
        elif "COUNTED" in feedback:
            feedback_box_color = (200, 100, 0)  # Orange for rep counted
        elif "DETECTED" in feedback:
            feedback_box_color = (0, 165, 255)  # Yellow for detection issues
        else:
            feedback_box_color = (128, 0, 0)  # Default color

        # Main Status Box with Enhanced Statistics
        cv2.rectangle(image, (0, 0), (250, 120), (50, 50, 50), -1)
        
        # Reps Counter
        cv2.putText(image, 'TOTAL REPS', (15, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(image, str(analyzer.stats['total_reps']), (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2, cv2.LINE_AA)
        
        # Form Quality
        quality_color = (0, 255, 0) if analyzer.stats['total_reps'] > 0 and analyzer.stats['good_form_reps'] / analyzer.stats['total_reps'] > 0.8 else (0, 165, 255)
        cv2.putText(image, 'FORM', (130, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        form_percentage = "0%" if analyzer.stats['total_reps'] == 0 else f"{(analyzer.stats['good_form_reps'] / analyzer.stats['total_reps'] * 100):.0f}%"
        cv2.putText(image, form_percentage, (120, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, quality_color, 2, cv2.LINE_AA)
        
        # Current State
        cv2.putText(image, 'STATE', (15, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(image, state.upper(), (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

        # Dynamic Feedback Box
        cv2.rectangle(image, (250, 0), (640, 120), feedback_box_color, -1)
        (text_width, _), _ = cv2.getTextSize(feedback, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
        text_x = 250 + (390 - text_width) // 2
        cv2.putText(image, feedback, (text_x, 45), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
        
        # Timer display
        if state in ['ready', 'down']:
            elapsed_time = time.time() - analyzer.rep_start_time
            timer_color = (255, 255, 255) if elapsed_time < CONFIG['rep_timeout'] - 3 else (0, 0, 255)
            cv2.putText(image, f"Time: {elapsed_time:.1f}s", (text_x, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, timer_color, 2, cv2.LINE_AA)
        
        # Technical Data (Debug view)
        cv2.putText(image, f"Back: {int(avg_back_angle)}°", (15, frame_height - 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(image, f"Elbow: {int(avg_elbow_angle)}°", (15, frame_height - 45), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(image, f"Last Rep: {analyzer.stats['last_rep_duration']:.1f}s", (15, frame_height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                                  mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                                  mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2))

        out.write(image)
        cv2.imshow('Smart Push-Up Trainer', image)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

cap.release()
out.release()
cv2.destroyAllWindows()
