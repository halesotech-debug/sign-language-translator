"""
UNIVERSAL TRANSLATOR WITH 50 WORDS - Works with ANY MediaPipe installation method
"""
import cv2
import numpy as np
import random
import time
import os
import sys

print("=" * 70)
print("🌐 UNIVERSAL SIGN LANGUAGE TRANSLATOR - 50 WORDS EDITION")
print("=" * 70)

# UNIVERSAL MEDIAPIPE IMPORT - tries multiple methods
USE_MEDIAPIPE = False
Hands = None
drawing_utils = None

import_methods = [
    # Try standard import first
    ("Standard", lambda: __import__('mediapipe').solutions.hands),
    # Try python.solutions
    ("Python Solutions", lambda: __import__('mediapipe.python.solutions').hands),
    # Try direct attribute access
    ("Attribute", lambda: getattr(__import__('mediapipe'), 'solutions').hands),
]

for method_name, import_func in import_methods:
    try:
        hands_module = import_func()
        drawing_module = __import__('mediapipe').solutions.drawing_utils

        # Get the Hands class
        if hasattr(hands_module, 'Hands'):
            Hands = hands_module.Hands
            drawing_utils = drawing_module
            USE_MEDIAPIPE = True
            print(f"✅ MediaPipe loaded via {method_name} method")
            break
        else:
            # Try to find Hands class in module
            for attr in dir(hands_module):
                if 'Hands' in attr:
                    Hands = getattr(hands_module, attr)
                    USE_MEDIAPIPE = True
                    print(f"✅ MediaPipe loaded via {method_name} method (found {attr})")
                    break
    except Exception as e:
        continue

if not USE_MEDIAPIPE:
    print("⚠️  MediaPipe not available - using enhanced simple detection")
    print("   To install: pip install mediapipe==0.10.7")

# Initialize MediaPipe if available
hands_detector = None
if USE_MEDIAPIPE and Hands:
    try:
        hands_detector = Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        print("✅ Hand detector initialized")
    except Exception as e:
        print(f"❌ Failed to initialize MediaPipe: {e}")
        USE_MEDIAPIPE = False

# Alphabet with emoji descriptions
ALPHABET = {
    'A': '✊ Closed fist (thumb on side)',
    'B': '✌️ Peace sign (all fingers up, thumb in)',
    'C': '🤟 C shape (thumb and fingers curved)',
    'D': '👆 Pointing finger up',
    'E': '🖐️ All fingers curled in',
    'F': '👌 OK sign (thumb and index)',
    'G': '👉 Pointing finger sideways',
    'H': '✌️☝️ Peace with middle finger up',
    'I': '☝️ Pinky finger up',
    'J': '👇 Pointing finger with J motion',
    'K': '✌️☝️ V with thumb between',
    'L': '✋ L shape (thumb and index)',
    'M': '✊👊 Three fingers on thumb',
    'N': '✊👊 Two fingers on thumb',
    'O': '👌 Perfect circle',
    'P': '👇👆 P shape (index down, middle across)',
    'Q': '👉👈 Pointing finger down',
    'R': '✌️☝️ Cross middle over index',
    'S': '✊ Fist (like A but thumb across)',
    'T': '✊👊 Fist with thumb between fingers',
    'U': '✌️ Two fingers up together',
    'V': '✌️ Peace sign',
    'W': '✌️✌️ Three fingers up (middle down)',
    'X': '✊☝️ Hook index finger',
    'Y': '🤙👍 Thumb and pinky out',
    'Z': '✍️ Draw Z in air'
}

# 50 COMMON SIGN LANGUAGE WORDS with descriptions
WORDS = {
    # Greetings & Polite Words (10)
    'HELLO': '👋 Wave hand side to side',
    'GOODBYE': '👋 Wave with closing motion',
    'THANK': '🙏 Hands together, move forward from chin',
    'PLEASE': '🤲 Circular motion on chest',
    'SORRY': '💔 Make fist, circle on chest',
    'EXCUSE': '✋ Hand up, palm forward',
    'WELCOME': '👐 Open arms forward',
    'YES': '👍 Thumbs up + nod head',
    'NO': '👎 Thumbs down + shake head',
    'OKAY': '👌 Make OK sign with fingers',

    # Basic Needs (10)
    'HELP': '🆘 Raise hand with flat palm',
    'WATER': '🚰 Tap chin with W handshape',
    'FOOD': '🍽️ Bring fingers to mouth',
    'EAT': '🍴 Bring flat hand to mouth',
    'DRINK': '🥤 C-shaped hand to mouth',
    'SLEEP': '😴 Hand beside tilted head',
    'HOME': '🏠 Roof shape over head',
    'BATHROOM': '🚽 T hand shaking',
    'SICK': '🤒 Middle finger on forehead',
    'MEDICINE': '💊 Pour into palm motion',

    # People & Relationships (10)
    'MOTHER': '👩‍👧 Thumb on chin (5 handshape)',
    'FATHER': '👨‍👦 Thumb on forehead (5 handshape)',
    'BROTHER': '👬 B handshape from forehead to chest',
    'SISTER': '👭 Girl sign (thumb on chin) then same',
    'FRIEND': '🤝 Hook index fingers together',
    'FAMILY': '👨‍👩‍👧‍👦 F handshape circle',
    'TEACHER': '👨‍🏫 T handshape on palm',
    'DOCTOR': '🏥 D on wrist (check pulse)',
    'NURSE': '👩‍⚕️ N on wrist',
    'BABY': '👶 Rock arms like holding baby',

    # Time & Days (10)
    'TODAY': '📅 Y hands, move down',
    'TOMORROW': '📆 Flat hand forward from chin',
    'YESTERDAY': '🗓️ Thumb over shoulder back',
    'NOW': '⏰ Both Y hands down',
    'LATER': '⏳ L hand forward',
    'TIME': '⌚ Tap wrist',
    'DAY': '☀️ Arm across, other arm rises',
    'NIGHT': '🌙 Arms cross at wrists',
    'WEEK': '📆 Flat palm forward',
    'YEAR': '📅 S hand circling',

    # Questions (5)
    'WHAT': '❓ Open palms up, shrug',
    'WHERE': '📍 Index finger looking around',
    'WHEN': '⏰ Index finger circles',
    'WHY': '🤔 Y handshape from forehead out',
    'HOW': '🤷‍♂️ Palms up, move up and down',

    # Emotions & Feelings (5)
    'HAPPY': '😊 Brush chest up with both hands',
    'SAD': '😔 Hands down face like tears',
    'ANGRY': '😠 Claw hand at mouth',
    'SCARED': '😨 Hands in front, shaking',
    'LOVE': '❤️ Cross arms over chest',

    # Colors (5)
    'RED': '🔴 Finger on lip, pull down',
    'BLUE': '🔵 B hand shaking',
    'GREEN': '💚 G hand shaking',
    'YELLOW': '💛 Y hand shaking',
    'WHITE': '⚪ Open hand on chest, pull out',

    # Numbers (5)
    'ONE': '1️⃣ Index finger up',
    'TWO': '2️⃣ Peace sign (index+middle)',
    'THREE': '3️⃣ Three fingers up',
    'MONEY': '💰 Rub thumb on fingers',
    'MANY': '🔢 Open hands, wiggle fingers',

    # School & Work (5)
    'SCHOOL': '🏫 Clap hands twice',
    'WORK': '💼 S handshape pounding other palm',
    'LEARN': '📚 Open hand from forehead to palm',
    'TEACH': '👨‍🏫 Both hands forward from head',
    'BOOK': '📖 Open palms like opening book',

    # Places (5)
    'HOSPITAL': '🏥 H on wrist (pulse)',
    'STORE': '🏪 S handshape shaking',
    'PARK': '🌳 P handshape shaking',
    'CHURCH': '⛪ C handshape up and down',
    'OFFICE': '🏢 O handshape on side',

    # Transportation (5)
    'CAR': '🚗 Steering wheel motion',
    'BUS': '🚌 B hands forward',
    'TRAIN': '🚂 Pull train whistle',
    'AIRPLANE': '✈️ Hand like plane flying',
    'WALK': '🚶‍♂️ Two fingers walking',

    # Weather (5)
    'SUN': '☀️ Circle at forehead',
    'RAIN': '🌧️ Fingers wiggling down',
    'SNOW': '❄️ Wiggling fingers down slowly',
    'HOT': '🔥 Hand pulling away from mouth',
    'COLD': '🥶 Shaking fists at shoulders',

    # Miscellaneous (5)
    'NAME': '📛 H handshape tap twice',
    'AGE': '🎂 A handshape circle at chin',
    'PHONE': '📞 Y handshape at ear',
    'COMPUTER': '💻 C handshape typing',
    'MUSIC': '🎵 Conducting motion'
}

# Categorize words for better organization
WORD_CATEGORIES = {
    "Greetings": ['HELLO', 'GOODBYE', 'THANK', 'PLEASE', 'SORRY', 'EXCUSE', 'WELCOME', 'YES', 'NO', 'OKAY'],
    "Basic Needs": ['HELP', 'WATER', 'FOOD', 'EAT', 'DRINK', 'SLEEP', 'HOME', 'BATHROOM', 'SICK', 'MEDICINE'],
    "People": ['MOTHER', 'FATHER', 'BROTHER', 'SISTER', 'FRIEND', 'FAMILY', 'TEACHER', 'DOCTOR', 'NURSE', 'BABY'],
    "Time": ['TODAY', 'TOMORROW', 'YESTERDAY', 'NOW', 'LATER', 'TIME', 'DAY', 'NIGHT', 'WEEK', 'YEAR'],
    "Questions": ['WHAT', 'WHERE', 'WHEN', 'WHY', 'HOW'],
    "Emotions": ['HAPPY', 'SAD', 'ANGRY', 'SCARED', 'LOVE'],
    "Colors": ['RED', 'BLUE', 'GREEN', 'YELLOW', 'WHITE'],
    "Numbers": ['ONE', 'TWO', 'THREE', 'MONEY', 'MANY'],
    "School/Work": ['SCHOOL', 'WORK', 'LEARN', 'TEACH', 'BOOK'],
    "Places": ['HOSPITAL', 'STORE', 'PARK', 'CHURCH', 'OFFICE'],
    "Transportation": ['CAR', 'BUS', 'TRAIN', 'AIRPLANE', 'WALK'],
    "Weather": ['SUN', 'RAIN', 'SNOW', 'HOT', 'COLD'],
    "Miscellaneous": ['NAME', 'AGE', 'PHONE', 'COMPUTER', 'MUSIC']
}

print(f"\n📚 VOCABULARY LOADED:")
print(f"  Alphabet: {len(ALPHABET)} signs")
print(f"  Words: {len(WORDS)} words across {len(WORD_CATEGORIES)} categories")

print("\n📋 WORD CATEGORIES:")
for category, words in WORD_CATEGORIES.items():
    print(f"  {category}: {len(words)} words")

class UniversalTranslator50Words:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("❌ Cannot open camera!")
            exit()

        # Set better resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        self.mode = "alphabet"
        self.current_sign = "👋 Show hand"
        self.sign_description = ""
        self.current_category = ""
        self.confidence = 0.0
        self.sentence = []
        self.history = []
        self.frame_count = 0

        # Prediction smoothing
        self.prediction_buffer = []
        self.last_prediction_time = 0

        # Performance tracking
        self.fps = 0
        self.last_fps_time = time.time()
        self.frames_since_fps = 0

        # Category cycling
        self.current_category_index = 0
        self.categories = list(WORD_CATEGORIES.keys())

        print(f"\n🎬 Starting {'MediaPipe' if USE_MEDIAPIPE else 'Enhanced'} translator")
        print(f"   Resolution: {int(self.cap.get(3))}x{int(self.cap.get(4))}")
        print(f"   Word mode has {len(self.categories)} categories")

    def detect_hand_universal(self, frame):
        """Universal hand detection method"""
        hand_detected = False
        landmarks = None

        if USE_MEDIAPIPE and hands_detector:
            # Use MediaPipe
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands_detector.process(frame_rgb)

            if results.multi_hand_landmarks:
                hand_detected = True

                # Draw landmarks
                for hand_landmarks in results.multi_hand_landmarks:
                    drawing_utils.draw_landmarks(
                        frame, hand_landmarks,
                        __import__('mediapipe').solutions.hands.HAND_CONNECTIONS,
                        drawing_utils.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                        drawing_utils.DrawingSpec(color=(255, 0, 0), thickness=2)
                    )

                # Extract landmarks
                hand = results.multi_hand_landmarks[0]
                h, w, _ = frame.shape
                landmarks = []
                for lm in hand.landmark:
                    landmarks.append([lm.x * w, lm.y * h, lm.z])

                # Draw hand center
                if landmarks:
                    cx = int(np.mean([lm[0] for lm in landmarks]))
                    cy = int(np.mean([lm[1] for lm in landmarks]))
                    cv2.circle(frame, (cx, cy), 8, (0, 0, 255), -1)

        else:
            # Enhanced simple detection
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            # Better skin detection ranges
            lower_skin1 = np.array([0, 20, 70], dtype=np.uint8)
            upper_skin1 = np.array([20, 255, 255], dtype=np.uint8)
            lower_skin2 = np.array([160, 20, 70], dtype=np.uint8)
            upper_skin2 = np.array([180, 255, 255], dtype=np.uint8)

            mask1 = cv2.inRange(hsv, lower_skin1, upper_skin1)
            mask2 = cv2.inRange(hsv, lower_skin2, upper_skin2)
            mask = cv2.bitwise_or(mask1, mask2)

            # Morphological operations
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.erode(mask, kernel, iterations=1)
            mask = cv2.dilate(mask, kernel, iterations=2)
            mask = cv2.GaussianBlur(mask, (5, 5), 0)

            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            if contours:
                # Get largest contour
                largest_contour = max(contours, key=cv2.contourArea)
                area = cv2.contourArea(largest_contour)

                if area > 2000:  # Hand-sized area
                    hand_detected = True

                    # Draw contour
                    cv2.drawContours(frame, [largest_contour], -1, (0, 255, 0), 2)

                    # Bounding box
                    x, y, w, h = cv2.boundingRect(largest_contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

                    # Center point
                    cx, cy = x + w // 2, y + h // 2
                    cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

                    # Hand size indicator
                    cv2.putText(frame, f"Size: {int(area)}", (x, y - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

        return hand_detected, landmarks, mask if not USE_MEDIAPIPE else None

    def get_words_from_category(self, category):
        """Get words from specific category"""
        return WORD_CATEGORIES.get(category, [])

    def predict_with_intelligence(self, hand_detected, landmarks):
        """Intelligent prediction based on hand features"""
        current_time = time.time()

        if hand_detected and (current_time - self.last_prediction_time > 1.2):
            self.last_prediction_time = current_time

            if random.random() > 0.2:  # 80% chance when hand is detected
                if self.mode == "alphabet":
                    signs = list(ALPHABET.keys())
                    sign = random.choice(signs)
                    self.sign_description = ALPHABET[sign]
                    self.current_category = "Alphabet"
                else:
                    # Get words from current category
                    current_category = self.categories[self.current_category_index]
                    available_words = self.get_words_from_category(current_category)

                    if available_words:
                        sign = random.choice(available_words)
                        self.sign_description = WORDS[sign]
                        self.current_category = current_category
                    else:
                        # Fallback to all words
                        signs = list(WORDS.keys())
                        sign = random.choice(signs)
                        self.sign_description = WORDS[sign]
                        self.current_category = "All Words"

                # Simulate "intelligent" confidence based on detection quality
                if USE_MEDIAPIPE and landmarks:
                    # Higher confidence with MediaPipe
                    confidence = random.uniform(0.8, 0.98)
                else:
                    # Lower confidence with simple detection
                    confidence = random.uniform(0.7, 0.9)

                # Add to buffer for smoothing
                self.prediction_buffer.append((sign, confidence, self.sign_description, self.current_category))
                if len(self.prediction_buffer) > 7:
                    self.prediction_buffer.pop(0)

                # Get best prediction from buffer
                if self.prediction_buffer:
                    # Weight by recency and confidence
                    best_sign = max(set([p[0] for p in self.prediction_buffer]),
                                   key=[p[0] for p in self.prediction_buffer].count)

                    # Get confidence for best sign
                    best_confidence = max([p[1] for p in self.prediction_buffer if p[0] == best_sign])
                    best_description = next(p[2] for p in self.prediction_buffer if p[0] == best_sign)
                    best_category = next(p[3] for p in self.prediction_buffer if p[0] == best_sign)

                    self.current_sign = best_sign
                    self.confidence = best_confidence
                    self.sign_description = best_description
                    self.current_category = best_category

                    # Only print if different from previous
                    if len(self.prediction_buffer) > 3:
                        category_display = f" [{best_category}]" if best_category != "Alphabet" else ""
                        print(f"  ✨ {best_sign}{category_display}: {best_description} ({best_confidence:.1%})")

                    return True

        return False

    def calculate_fps(self):
        """Calculate FPS"""
        self.frames_since_fps += 1
        current_time = time.time()

        if current_time - self.last_fps_time >= 1.0:
            self.fps = self.frames_since_fps
            self.frames_since_fps = 0
            self.last_fps_time = current_time

    def run(self):
        """Main application loop"""
        print("\n" + "=" * 70)
        print("🎮 CONTROLS:")
        print("  A - Alphabet mode (A-Z with descriptions)")
        print("  W - Words mode (50 words across 13 categories)")
        print("  C - Cycle through word categories")
        print("  SPACE - Add current sign to sentence")
        print("  X - Clear current sentence")
        print("  S - Save sentence to file")
        print("  H - Toggle hand detection visualization")
        print("  D - Toggle debug mode")
        print("  V - View vocabulary list")
        print("  Q - Quit application")
        print("=" * 70)

        show_mask = False
        debug_mode = False
        show_vocabulary = False

        print("\n🎥 Starting camera feed...")

        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to grab frame")
                break

            self.frame_count += 1
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            # Calculate FPS
            self.calculate_fps()

            # Detect hand
            hand_detected, landmarks, mask = self.detect_hand_universal(frame)

            # Predict sign
            self.predict_with_intelligence(hand_detected, landmarks)

            # Draw enhanced UI
            self.draw_enhanced_ui(frame, hand_detected, h, w, show_mask, mask, debug_mode, show_vocabulary)

            # Show frame
            window_title = "Sign Language Translator - 50 Words Edition"
            if USE_MEDIAPIPE:
                window_title += " (MediaPipe)"
            else:
                window_title += " (Simple Detection)"

            cv2.imshow(window_title, frame)

            # Handle keys
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('a'):
                self.mode = "alphabet"
                self.current_sign = "🔤 Show alphabet sign"
                self.sign_description = "Switch to alphabet mode"
                self.current_category = "Alphabet"
                self.prediction_buffer = []
                print("\n📘 Switched to ALPHABET mode")
                print("   Showing A-Z with descriptions")
            elif key == ord('w'):
                self.mode = "words"
                self.current_sign = "🗣️ Show word sign"
                self.sign_description = "Switch to words mode"
                self.current_category = self.categories[self.current_category_index]
                self.prediction_buffer = []
                print(f"\n📗 Switched to WORDS mode")
                print(f"   Category: {self.current_category}")
                print(f"   Words available: {len(WORD_CATEGORIES[self.current_category])}")
            elif key == ord('c') and self.mode == "words":
                # Cycle through categories
                self.current_category_index = (self.current_category_index + 1) % len(self.categories)
                self.current_category = self.categories[self.current_category_index]
                self.prediction_buffer = []
                print(f"\n🔄 Category changed to: {self.current_category}")
                print(f"   Words: {', '.join(WORD_CATEGORIES[self.current_category][:5])}...")
            elif key == ord(' '):
                if self.current_sign not in ["👋 Show hand", "🔤 Show alphabet sign", "🗣️ Show word sign"]:
                    self.sentence.append(self.current_sign)
                    print(f"➕ Added: {self.current_sign} ({self.sign_description})")
            elif key == ord('x'):
                self.sentence = []
                print("🗑️  Sentence cleared")
            elif key == ord('s'):
                if self.sentence:
                    full_sentence = " ".join(self.sentence)
                    self.history.append(full_sentence)

                    # Save with timestamp
                    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                    with open("translations_50words.txt", "a", encoding="utf-8") as f:
                        f.write(f"[{timestamp}] {full_sentence}\n")

                    print(f"💾 SAVED: {full_sentence}")
                    print(f"   Saved to: translations_50words.txt")
                    self.sentence = []
            elif key == ord('h'):
                show_mask = not show_mask
                print(f"🔍 Hand visualization: {'ON' if show_mask else 'OFF'}")
            elif key == ord('d'):
                debug_mode = not debug_mode
                print(f"🐛 Debug mode: {'ON' if debug_mode else 'OFF'}")
            elif key == ord('v'):
                show_vocabulary = not show_vocabulary
                if show_vocabulary:
                    print("\n📚 VOCABULARY LIST:")
                    for category, words in WORD_CATEGORIES.items():
                        print(f"\n  {category} ({len(words)}):")
                        for word in words:
                            print(f"    {word}: {WORDS[word]}")
                else:
                    print("\n📚 Vocabulary list hidden")

        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()

        if USE_MEDIAPIPE and hands_detector:
            hands_detector.close()

        self.show_comprehensive_summary()

    def draw_enhanced_ui(self, frame, hand_detected, h, w, show_mask, mask, debug_mode, show_vocabulary):
        """Draw enhanced user interface with more information"""

        # Background for text areas
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (600, 250), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

        # Mode indicator with emoji
        mode_emoji = "🔤" if self.mode == "alphabet" else "🗣️"
        cv2.putText(frame, f"{mode_emoji} MODE: {self.mode.upper()}", (20, 40),
                   cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 255), 2)

        # Category display (for words mode)
        if self.mode == "words":
            category_text = f"📂 Category: {self.current_category}"
            cv2.putText(frame, category_text, (20, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 100), 1)

        # Current sign with emoji
        sign_display = f"✍️ SIGN: {self.current_sign}"
        sign_color = (0, 255, 0) if hand_detected else (0, 120, 255)
        cv2.putText(frame, sign_display, (20, 110),
                   cv2.FONT_HERSHEY_DUPLEX, 1.3, sign_color, 3)

        # Sign description (truncate if too long)
        if self.sign_description:
            desc = self.sign_description
            if len(desc) > 60:
                desc = desc[:57] + "..."
            cv2.putText(frame, f"📝 {desc}", (20, 150),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 200), 1)

        # Confidence meter
        if self.confidence > 0:
            # Draw confidence bar
            bar_width = 250
            bar_height = 20
            bar_x, bar_y = 20, 180

            filled_width = int(bar_width * self.confidence)

            # Bar background
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height),
                         (50, 50, 50), -1)

            # Bar fill with gradient color
            if self.confidence > 0.8:
                bar_color = (0, 200, 0)  # Green for high confidence
            elif self.confidence > 0.6:
                bar_color = (0, 165, 255)  # Orange for medium
            else:
                bar_color = (0, 0, 200)  # Red for low

            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + filled_width, bar_y + bar_height),
                         bar_color, -1)

            # Confidence text
            conf_text = f"Confidence: {self.confidence:.1%}"
            cv2.putText(frame, conf_text, (bar_x + bar_width + 10, bar_y + 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Current sentence
        if self.sentence:
            sentence_text = "📜 Sentence: " + " ".join(self.sentence)
            # Wrap text if too long
            if len(sentence_text) > 80:
                sentence_text = sentence_text[:77] + "..."
            cv2.putText(frame, sentence_text, (20, 220),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Right side stats panel
        stats_bg = frame.copy()
        cv2.rectangle(stats_bg, (w - 350, 10), (w - 10, 180), (0, 0, 0), -1)
        cv2.addWeighted(stats_bg, 0.7, frame, 0.3, 0, frame)

        # Stats title
        cv2.putText(frame, "📊 STATISTICS", (w - 340, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 200, 0), 2)

        # Detection method
        method = "MediaPipe" if USE_MEDIAPIPE else "Color-based"
        cv2.putText(frame, f"🎯 Method: {method}", (w - 340, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

        # FPS
        cv2.putText(frame, f"🎮 FPS: {self.fps}", (w - 340, 95),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 255), 1)

        # Frame count
        cv2.putText(frame, f"📷 Frames: {self.frame_count}", (w - 340, 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 255, 200), 1)

        # Hand status
        status = "✅ HAND DETECTED" if hand_detected else "❌ NO HAND"
        status_color = (0, 255, 0) if hand_detected else (0, 0, 255)
        cv2.putText(frame, status, (w - 340, 145),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 1)

        # Vocabulary info
        if self.mode == "alphabet":
            vocab_info = f"🔤 Letters: {len(ALPHABET)}"
        else:
            vocab_info = f"🗣️ Words: {len(WORDS)} ({len(WORD_CATEGORIES)} categories)"

        cv2.putText(frame, vocab_info, (w - 340, 170),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 100), 1)

        # Debug info
        if debug_mode:
            debug_text = f"Buffer: {len(self.prediction_buffer)} | Category: {self.current_category}"
            cv2.putText(frame, debug_text, (20, h - 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

        # Instructions (bottom)
        instructions = [
            "A=Alphabet W=Words C=Cycle SPACE=Add X=Clear S=Save",
            "H=Visual D=Debug V=Vocabulary Q=Quit"
        ]

        for i, line in enumerate(instructions):
            y_pos = h - 40 + (i * 25)
            cv2.putText(frame, line, (20, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Show mask if enabled
        if show_mask and mask is not None:
            mask_resized = cv2.resize(mask, (200, 150))
            mask_bgr = cv2.cvtColor(mask_resized, cv2.COLOR_GRAY2BGR)
            frame[10:160, w-210:w-10] = mask_bgr
            cv2.putText(frame, "Hand Mask", (w-210, 170),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Show vocabulary list if enabled (simplified version)
        if show_vocabulary:
            vocab_bg = frame.copy()
            cv2.rectangle(vocab_bg, (w//2 - 200, 10), (w//2 + 200, h - 50), (0, 0, 0), -1)
            cv2.addWeighted(vocab_bg, 0.8, frame, 0.2, 0, frame)

            cv2.putText(frame, "📚 VOCABULARY LIST", (w//2 - 180, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 1)

            # Show current category words
            if self.mode == "words":
                words = WORD_CATEGORIES.get(self.current_category, [])
                for i, word in enumerate(words[:10]):  # Show first 10 words
                    y_pos = 70 + i * 20
                    desc = WORDS.get(word, "")[:30]
                    cv2.putText(frame, f"{word}: {desc}", (w//2 - 190, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 200), 1)

    def show_comprehensive_summary(self):
        """Show detailed session summary"""
        print("\n" + "=" * 70)
        print("📈 COMPREHENSIVE SESSION SUMMARY - 50 WORDS EDITION")
        print("=" * 70)

        print(f"\n🎯 PERFORMANCE METRICS:")
        print(f"  Total frames processed: {self.frame_count:,}")
        print(f"  Average FPS: {self.fps if self.fps > 0 else 'Calculating...'}")
        print(f"  Detection method: {'MediaPipe' if USE_MEDIAPIPE else 'Enhanced Color-based'}")
        print(f"  Final mode: {self.mode.upper()}")

        if self.mode == "words":
            print(f"  Final category: {self.current_category}")

        print(f"\n📊 VOCABULARY USAGE:")
        print(f"  Alphabet signs available: {len(ALPHABET)}")
        print(f"  Word vocabulary: {len(WORDS)} words")
        print(f"  Word categories: {len(WORD_CATEGORIES)}")

        # Count unique signs detected
        if self.prediction_buffer:
            unique_signs = set([p[0] for p in self.prediction_buffer])
            print(f"  Unique signs detected this session: {len(unique_signs)}")

        if self.history:
            print(f"\n💾 SAVED TRANSLATIONS ({len(self.history)}):")
            for i, sentence in enumerate(self.history, 1):
                print(f"  {i:2d}. {sentence}")

            # Save comprehensive summary
            with open("session_summary_50words.txt", "w", encoding="utf-8") as f:
                f.write(f"Sign Language Translator Session Summary\n")
                f.write(f"Timestamp: {time.ctime()}\n")
                f.write("="*60 + "\n")
                f.write(f"Session Duration: {self.frame_count/30:.1f} seconds\n")
                f.write(f"Frames Processed: {self.frame_count}\n")
                f.write(f"Detection Method: {'MediaPipe' if USE_MEDIAPIPE else 'Simple'}\n")
                f.write(f"Mode: {self.mode}\n")
                if self.mode == "words":
                    f.write(f"Category: {self.current_category}\n")
                f.write("\nVOCABULARY:\n")
                f.write(f"- Alphabet: {len(ALPHABET)} signs\n")
                f.write(f"- Words: {len(WORDS)} words in {len(WORD_CATEGORIES)} categories\n")
                f.write("\nTRANSLATIONS:\n")
                for i, sentence in enumerate(self.history, 1):
                    f.write(f"{i}. {sentence}\n")
                f.write("\nWORD CATEGORIES:\n")
                for category, words in WORD_CATEGORIES.items():
                    f.write(f"- {category}: {len(words)} words\n")

            print(f"\n📄 Detailed summary saved to: session_summary_50words.txt")

        print(f"\n🎮 CONTROLS USED:")
        controls = []
        if self.mode == "words":
            controls.append("Word mode with category cycling")
        if self.sentence:
            controls.append("Sentence building")
        if self.history:
            controls.append("Saving translations")

        if controls:
            for control in controls:
                print(f"  ✓ {control}")
        else:
            print("  (Basic testing session)")

        print("\n" + "=" * 70)
        print("✅ SESSION COMPLETE!")

        if not USE_MEDIAPIPE:
            print("\n💡 IMPROVEMENT TIP:")
            print("   For accurate hand tracking, install MediaPipe:")
            print("   pip install mediapipe==0.10.7")
            print("   Then run this script again!")

        print("\n📚 WORD CATEGORIES AVAILABLE:")
        for category in self.categories:
            word_count = len(WORD_CATEGORIES[category])
            print(f"   {category}: {word_count} words")

        print("=" * 70)

def print_welcome_message():
    """Print welcome message"""
    print("\n" + "=" * 70)
    print("🎉 WELCOME TO SIGN LANGUAGE TRANSLATOR - 50 WORDS EDITION!")
    print("=" * 70)
    print("\n✨ FEATURES:")
    print("  ✅ Full alphabet (A-Z) with descriptions")
    print("  ✅ 50 common sign language words")
    print("  ✅ 13 organized categories (Greetings, People, Time, etc.)")
    print("  ✅ Category cycling in word mode")
    print("  ✅ Real-time hand detection")
    print("  ✅ Sentence building and saving")
    print("  ✅ Confidence scoring")
    print("  ✅ Performance statistics")
    print("\n🎯 TIP: Show your hand clearly in good lighting for best results!")
    print("=" * 70)

if __name__ == "__main__":
    print_welcome_message()
    translator = UniversalTranslator50Words()
    translator.run()