# 🤖 AI Push-Up Pro Trainer

> Transform your push-up game with real-time AI coaching! Get professional-grade form analysis, advanced stats tracking, and instant feedback - all through your webcam.

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.5+-green.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.8+-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🌟 What Makes This Unique?

Unlike other fitness trackers, our AI Push-Up Pro Trainer offers:

- **Advanced Form Analysis**: Multi-point body tracking for comprehensive form assessment
- **Intelligent Angle Smoothing**: Reduces jitter and false readings for superior accuracy
- **Dynamic Progress Tracking**: Real-time form quality percentage and session statistics
- **Smart State Management**: Prevents false counts and ensures proper exercise execution
- **Adaptive Timeout System**: Intelligently manages exercise flow and rest periods

## 🎯 Key Features

### 📊 Smart Analytics
- Form quality percentage tracking
- Good vs. poor form rep classification
- Rep duration monitoring
- Session statistics with timestamp recording

### 🎨 Enhanced Visual Feedback
- Color-coded form indicators
- Real-time angle measurements
- Dynamic timer display
- Progress indicators

### 🛡️ Form Correction
- Back alignment monitoring
- Elbow position tracking
- Body visibility validation
- Multi-point form assessment

### � Session Recording
- Automatic video capture with timestamps
- Exercise replay capability
- Progress documentation
- Form review functionality

## 🔧 Technical Specifications

### Configuration Parameters
```python
CONFIG = {
    'visibility_threshold': 0.8,    # Body landmark visibility requirement
    'elbow_angle_up': 155,         # Upper arm extension angle
    'elbow_angle_down': 90,        # Lower position angle
    'back_angle_min': 145,         # Minimum back straightness
    'elbow_tuck_angle': 65,        # Maximum elbow flare angle
    'smoothing_window': 5,         # Frames for angle smoothing
    'rep_timeout': 10,             # Reset timeout in seconds
}
```
    

### System Requirements
- Python 3.8+
- Webcam with minimum 720p resolution
- Processor: Intel i3/AMD Ryzen 3 or better
- RAM: 4GB minimum
- Well-lit exercise space

## 🚀 Quick Start

### 1. Environment Setup
```bash
# Clone repository
git clone https://github.com/yourusername/AI-Push-Up-Pro-Trainer.git
cd AI-Push-Up-Pro-Trainer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Launch Application
```bash
python pushup_trainer.py
```

### 3. Using the Trainer
1. Position yourself in pushup stance facing the camera
2. Follow the on-screen prompts and color indicators
3. Maintain proper form as indicated by the feedback system
4. Complete your set with proper form
5. Press 'q' to exit and save your session

## 📈 Features in Development

- [ ] **AI Form Learning**: Adaptive form recognition based on user patterns
- [ ] **Voice Command Integration**: Hands-free control during workouts
- [ ] **Custom Workout Programs**: AI-generated progression plans
- [ ] **Multi-Exercise Support**: Expanding to other bodyweight exercises
- [ ] **Cloud Sync**: Progress tracking across devices
- [ ] **Social Features**: Share achievements and compete with friends
    

## 🎓 Form Guide

### Perfect Push-Up Criteria:
- Back angle > 145° (straight back)
- Elbow tuck angle < 65° (elbows close to body)
- Full range of motion (90° to 155° elbow angle)
- Consistent timing between reps

### Common Issues Detected:
- Elbow flaring
- Sagging back
- Incomplete range of motion
- Inconsistent tempo

## 💡 Tips for Best Results

1. **Lighting**: Ensure good lighting for accurate pose detection
2. **Camera Position**: Place camera at hip height, 6-8 feet away
3. **Clothing**: Wear fitting clothes for better landmark detection
4. **Space**: Clear area with solid background for best visibility

## � Technical Details

### Core Components
- **MediaPipe Pose**: 33-point body tracking
- **OpenCV**: Real-time video processing
- **NumPy**: Mathematical computations
- **Custom Angle Buffer**: Smoothing algorithm

### Performance Features
- Angle calculation with error handling
- Robust visibility checking
- State machine with timeout management
- Multi-threaded video processing

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

We welcome contributions! Please check our [Contributing Guidelines](CONTRIBUTING.md) for details.

---

Made with ❤️

*"Perfect practice makes perfect" - AI Push-Up Pro Trainer*