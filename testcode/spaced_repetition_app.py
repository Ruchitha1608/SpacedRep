import streamlit as st
import json
import random
from datetime import datetime
import time
import os
import pandas as pd

# Simple classes without dataclasses
class Student:
    def __init__(self, student_id, name, learning_pace=1.0, current_streak=0, join_date=None, weak_topics=None, performance_history=None):
        self.student_id = student_id
        self.name = name
        self.learning_pace = learning_pace
        self.current_streak = current_streak
        self.join_date = join_date or str(datetime.now().date())
        self.weak_topics = weak_topics or []
        self.performance_history = performance_history or []

class Topic:
    def __init__(self, topic_id, name, subject, description, total_cards):
        self.topic_id = topic_id
        self.name = name
        self.subject = subject
        self.description = description
        self.total_cards = total_cards

class Flashcard:
    def __init__(self, card_id, question, answer, explanation, topic_id, difficulty_level, times_reviewed=0, times_correct=0, consecutive_correct=0, next_review_date=None, ease_factor=2.5, interval=0, options=None):
        self.card_id = card_id
        self.question = question
        self.answer = answer
        self.explanation = explanation
        self.topic_id = topic_id
        self.difficulty_level = difficulty_level
        self.times_reviewed = times_reviewed
        self.times_correct = times_correct
        self.consecutive_correct = consecutive_correct
        self.next_review_date = next_review_date
        self.ease_factor = ease_factor
        self.interval = interval
        self.options = options

class Lesson:
    def __init__(self, lesson_id, name, subject, topics, start_date=None, current_day=0, completed_days=None):
        self.lesson_id = lesson_id
        self.name = name
        self.subject = subject
        self.topics = topics
        self.start_date = start_date
        self.current_day = current_day
        self.completed_days = completed_days or []

class ReviewSession:
    def __init__(self, session_id, student_id, lesson_id, session_date, day_number, score, questions_asked=None, answers_given=None, correct_answers=None):
        self.session_id = session_id
        self.student_id = student_id
        self.lesson_id = lesson_id
        self.session_date = session_date
        self.day_number = day_number
        self.score = score
        self.questions_asked = questions_asked or []
        self.answers_given = answers_given or []
        self.correct_answers = correct_answers or []

class SpacedRepetitionSystem:
    def __init__(self):
        self.students = []
        self.topics = []
        self.flashcards = []
        self.lessons = []
        self.sessions = []
        self.current_student = None
        self.current_lesson = None
        self.data_folder = "data"
        
    def get_file_path(self, filename):
        return os.path.join(self.data_folder, filename)
    
    def load_json_with_fallback(self, file_path):
        """Try multiple encodings to load JSON files"""
        encodings = ['utf-8', 'utf-16', 'latin-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return json.load(f)
            except (UnicodeDecodeError, json.JSONDecodeError) as e:
                continue
            except Exception as e:
                continue
        
        # If all encodings fail, try with error handling
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Failed to load {file_path}: {e}")
            return None
    
    def load_data_from_json(self):
        try:
            if not os.path.exists(self.data_folder):
                os.makedirs(self.data_folder)
                st.info(f"📁 Created {self.data_folder} folder")

            # Debug: Show what files exist
            if os.path.exists(self.data_folder):
                files = os.listdir(self.data_folder)
                st.info(f"Files in data folder: {files}")

            # Load topics
            topics_path = self.get_file_path('topics.json')
            if os.path.exists(topics_path):
                data = self.load_json_with_fallback(topics_path)
                if data:
                    self.topics = [Topic(**item) for item in data.get('topics', [])]
                    st.success(f"✅ Loaded {len(self.topics)} topics")
                else:
                    st.error("❌ Failed to load topics.json")
                    return False
            else:
                st.error(f"❌ {topics_path} not found!")
                return False

            # Load lessons
            lessons_path = self.get_file_path('lessons.json')
            if os.path.exists(lessons_path):
                data = self.load_json_with_fallback(lessons_path)
                if data:
                    self.lessons = [Lesson(**item) for item in data.get('lessons', [])]
                    st.success(f"✅ Loaded {len(self.lessons)} lessons")
                else:
                    st.error("❌ Failed to load lessons.json")
                    return False
            else:
                st.error(f"❌ {lessons_path} not found!")
                return False

            # Load flashcards
            flashcards_path = self.get_file_path('flashcards.json')
            if os.path.exists(flashcards_path):
                data = self.load_json_with_fallback(flashcards_path)
                if data:
                    # Ensure all flashcards have SM-2 attributes
                    flashcards_data = []
                    for item in data.get('flashcards', []):
                        # Add SM-2 default values if not present
                        if 'ease_factor' not in item:
                            item['ease_factor'] = 2.5
                        if 'interval' not in item:
                            item['interval'] = 0
                        flashcards_data.append(item)
                    
                    self.flashcards = [Flashcard(**item) for item in flashcards_data]
                    st.success(f"✅ Loaded {len(self.flashcards)} flashcards")
                else:
                    st.error("❌ Failed to load flashcards.json")
                    return False
            else:
                st.error(f"❌ {flashcards_path} not found!")
                return False

            # Load students
            students_path = self.get_file_path('students.json')
            if os.path.exists(students_path) and os.path.getsize(students_path) > 0:
                data = self.load_json_with_fallback(students_path)
                if data:
                    self.students = [Student(**item) for item in data.get('students', [])]
                    st.success(f"✅ Loaded {len(self.students)} students")
                else:
                    st.warning("⚠️ Error loading students, starting fresh")
                    self.students = []
            else:
                st.info("ℹ️ No students data found, starting fresh")
                self.students = []

            # Load sessions
            sessions_path = self.get_file_path('sessions.json')
            if os.path.exists(sessions_path) and os.path.getsize(sessions_path) > 0:
                data = self.load_json_with_fallback(sessions_path)
                if data:
                    self.sessions = [ReviewSession(**item) for item in data.get('sessions', [])]
                    st.success(f"✅ Loaded {len(self.sessions)} sessions")
                else:
                    st.warning("⚠️ Error loading sessions, starting fresh")
                    self.sessions = []
            else:
                st.info("ℹ️ No sessions data found, starting fresh")
                self.sessions = []

            return True

        except Exception as e:
            st.error(f"❌ Unexpected error loading data: {e}")
            return False
    
    def save_student_data(self):
        try:
            if not os.path.exists(self.data_folder):
                os.makedirs(self.data_folder)

            students_path = self.get_file_path('students.json')
            students_data = {'students': [s.__dict__ for s in self.students]}
            with open(students_path, 'w', encoding='utf-8') as f:
                json.dump(students_data, f, indent=2, ensure_ascii=False)
            
            sessions_path = self.get_file_path('sessions.json')
            sessions_data = {'sessions': [s.__dict__ for s in self.sessions]}
            with open(sessions_path, 'w', encoding='utf-8') as f:
                json.dump(sessions_data, f, indent=2, ensure_ascii=False)
            
            st.success("💾 Data saved successfully!")
            return True
            
        except Exception as e:
            st.error(f"❌ Error saving data: {e}")
            return False
    
    def register_student(self, student_id, name):
        if any(s.student_id == student_id for s in self.students):
            st.error("❌ Student ID already exists!")
            return None
        
        new_student = Student(student_id=student_id, name=name)
        self.students.append(new_student)
        self.current_student = new_student
        st.success(f"✅ Student {name} registered successfully!")
        self.save_student_data()
        return new_student
    
    def login_student(self, student_id):
        for student in self.students:
            if student.student_id == student_id:
                self.current_student = student
                st.success(f"✅ Welcome back, {student.name}!")
                return student
        st.error("❌ Student not found!")
        return None
    
    def update_sm2_parameters(self, card, quality):
        """
        Update SM-2 parameters for a flashcard
        quality: 0-5 (0=complete blackout, 5=perfect response)
        """
        if quality >= 3:  # Correct response
            if card.consecutive_correct == 0:
                card.interval = 1
            elif card.consecutive_correct == 1:
                card.interval = 6
            else:
                card.interval = round(card.interval * card.ease_factor)
            
            card.ease_factor = max(1.3, card.ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
            card.consecutive_correct += 1
        else:  # Incorrect response
            card.consecutive_correct = 0
            card.interval = 1
            card.ease_factor = max(1.3, card.ease_factor - 0.2)
        
        # Set next review date based on interval
        if card.interval > 0:
            next_review = datetime.now().timestamp() + (card.interval * 86400)  # Convert days to seconds
            card.next_review_date = datetime.fromtimestamp(next_review).isoformat()
    
    def get_questions_for_day(self, day_number):
        if not self.current_lesson:
            return []
            
        lesson_cards = [card for card in self.flashcards 
                       if card.topic_id in self.current_lesson.topics]
        
        if len(lesson_cards) < 10:
            st.warning(f"⚠️ Only {len(lesson_cards)} questions available!")
            return lesson_cards
        
        # Apply SM-2 filtering for due cards
        now = datetime.now().timestamp()
        due_cards = []
        new_cards = []
        
        for card in lesson_cards:
            if card.next_review_date:
                next_review_ts = datetime.fromisoformat(card.next_review_date).timestamp()
                if next_review_ts <= now:
                    due_cards.append(card)
            else:
                new_cards.append(card)
        
        # Combine due cards and new cards
        available_cards = due_cards + new_cards
        
        if len(available_cards) < 10:
            # If not enough due/new cards, add some random cards
            remaining_needed = 10 - len(available_cards)
            other_cards = [c for c in lesson_cards if c not in available_cards]
            if other_cards:
                available_cards.extend(random.sample(other_cards, min(remaining_needed, len(other_cards))))
        
        if day_number == 1:
            return random.sample(available_cards, min(10, len(available_cards)))
        elif day_number == 2:
            day1_questions = self.get_previous_session_questions(1)
            available = [c for c in available_cards if c.question not in day1_questions]
            return random.sample(available, min(10, len(available))) if available else available_cards[:10]
        elif day_number == 3:
            weak_cards = self.identify_weak_cards()
            weak_due_cards = [c for c in weak_cards if c in available_cards]
            
            if len(weak_due_cards) >= 6:
                selected = weak_due_cards[:6]
                remaining = [c for c in available_cards if c not in selected]
                selected.extend(random.sample(remaining, min(4, len(remaining))))
                return selected
            else:
                return weak_due_cards + random.sample([c for c in available_cards if c not in weak_due_cards], 
                                                    min(10 - len(weak_due_cards), len(available_cards) - len(weak_due_cards)))
        elif day_number == 5:
            weak_cards = self.identify_weak_cards()
            weak_due_cards = [c for c in weak_cards if c in available_cards]
            
            if len(weak_due_cards) >= 8:
                selected = weak_due_cards[:8]
                remaining = [c for c in available_cards if c not in selected]
                selected.extend(random.sample(remaining, min(2, len(remaining))))
                return selected
            else:
                return weak_due_cards + random.sample([c for c in available_cards if c not in weak_due_cards], 
                                                    min(10 - len(weak_due_cards), len(available_cards) - len(weak_due_cards)))
        elif day_number == 7:
            return random.sample(available_cards, min(10, len(available_cards)))
        
        return available_cards[:10]
    
    def get_previous_session_questions(self, day_number):
        if not self.current_student or not self.current_lesson:
            return []
            
        for session in self.sessions:
            if (session.student_id == self.current_student.student_id and 
                session.lesson_id == self.current_lesson.lesson_id and 
                session.day_number == day_number):
                return session.questions_asked
        return []
    
    def identify_weak_cards(self):
        weak_cards = []
        if not self.current_student or not self.current_lesson:
            return weak_cards
            
        student_sessions = [s for s in self.sessions 
                           if s.student_id == self.current_student.student_id 
                           and s.lesson_id == self.current_lesson.lesson_id]
        
        student_questions = {}
        for session in student_sessions:
            for i, question in enumerate(session.questions_asked):
                if question not in student_questions:
                    student_questions[question] = {
                        'correct': session.correct_answers[i] == session.answers_given[i],
                        'card': next((c for c in self.flashcards if c.question == question), None)
                    }
        
        for question, data in student_questions.items():
            if data['card'] and not data['correct']:
                weak_cards.append(data['card'])
        
        return weak_cards
    
    def take_quiz(self, day_number):
        if not self.current_lesson or not self.current_student:
            st.error("❌ Please select a lesson and login first!")
            return None
        
        questions = self.get_questions_for_day(day_number)
        if not questions:
            st.error("❌ No questions available!")
            return None
        
        return questions
        
    def record_quiz_results(self, day_number, questions, user_answers):
        # Check if session already exists for this day to avoid duplicates
        existing_session = next((s for s in self.sessions 
                            if (s.student_id == self.current_student.student_id and 
                                s.lesson_id == self.current_lesson.lesson_id and 
                                s.day_number == day_number)), None)
        
        if existing_session:
            # Update existing session instead of creating new one
            existing_session.session_date = datetime.now().isoformat()
            existing_session.questions_asked = [card.question for card in questions]
            existing_session.answers_given = user_answers
            existing_session.correct_answers = [card.answer for card in questions]
            
            # Recalculate score
            score = 0
            for user_answer, card in zip(user_answers, questions):
                if user_answer == card.answer:
                    score += 1
                    card.times_correct += 1
                    quality = 4  # Correct response
                else:
                    quality = 2  # Incorrect response
                    card.consecutive_correct = 0
                
                # Update SM-2 parameters
                self.update_sm2_parameters(card, quality)
            
            final_score = score / len(questions)
            existing_session.score = final_score
            
        else:
            # Create new session
            score = 0
            questions_asked = []
            answers_given = []
            correct_answers = []
            
            for i, (card, user_answer) in enumerate(zip(questions, user_answers)):
                questions_asked.append(card.question)
                answers_given.append(user_answer)
                correct_answers.append(card.answer)
                
                card.times_reviewed += 1
                
                # Determine quality for SM-2 (0-5 scale)
                if user_answer == card.answer:
                    score += 1
                    card.times_correct += 1
                    quality = 4  # Correct response
                else:
                    quality = 2  # Incorrect response
                    card.consecutive_correct = 0
                
                # Update SM-2 parameters
                self.update_sm2_parameters(card, quality)
            
            final_score = score / len(questions)
            
            session = ReviewSession(
                session_id=f"S{len(self.sessions)+1}",
                student_id=self.current_student.student_id,
                lesson_id=self.current_lesson.lesson_id,
                session_date=datetime.now().isoformat(),
                day_number=day_number,
                score=final_score,
                questions_asked=questions_asked,
                answers_given=answers_given,
                correct_answers=correct_answers
            )
            self.sessions.append(session)
        
        # Update student performance history (check for duplicates here too)
        performance_entry = {
            'lesson_id': self.current_lesson.lesson_id,
            'day': day_number,
            'score': final_score,
            'date': datetime.now().isoformat()
        }
        
        # Remove any existing entry for this day and lesson
        self.current_student.performance_history = [
            entry for entry in self.current_student.performance_history 
            if not (entry['lesson_id'] == self.current_lesson.lesson_id and entry['day'] == day_number)
        ]
        
        # Add new entry
        self.current_student.performance_history.append(performance_entry)
        
        # Update weak topics
        if final_score < 0.6:
            for card in questions:
                if card.topic_id not in self.current_student.weak_topics:
                    self.current_student.weak_topics.append(card.topic_id)
        
        self.save_student_data()
        return final_score, score
    def get_next_day(self):
        if not self.current_lesson or not self.current_student:
            return 1
            
        student_lesson_sessions = [s for s in self.sessions 
                                  if s.student_id == self.current_student.student_id 
                                  and s.lesson_id == self.current_lesson.lesson_id]
        
        completed_days = [s.day_number for s in student_lesson_sessions]
        
        if not completed_days:
            return 1
        elif 1 in completed_days and 2 not in completed_days:
            return 2
        elif 2 in completed_days and 3 not in completed_days:
            return 3
        elif 3 in completed_days and 5 not in completed_days:
            return 5
        elif 5 in completed_days and 7 not in completed_days:
            return 7
        else:
            return 0
    
    def simulate_7_day_cycle(self):
        """Simulate the complete 1-2-3-5-7 cycle with 5-second intervals"""
        if not self.current_lesson or not self.current_student:
            st.error("❌ Please select a lesson and login first!")
            return
        
        st.info("🚀 Starting 7-Day Simulation (5 seconds = 1 day)")
        
        # Create a placeholder for simulation progress
        progress_placeholder = st.empty()
        results_placeholder = st.empty()
        
        for day in [1, 2, 3, 5, 7]:
            with progress_placeholder.container():
                st.subheader(f"📅 Day {day}")
                st.info(f"Starting Day {day} quiz...")
                
                # Take quiz for current day
                questions = self.take_quiz(day)
                if not questions:
                    st.error(f"❌ No questions available for Day {day}!")
                    return
                
                # Simulate answers (for demo purposes - in real app, user would answer)
                user_answers = []
                for card in questions:
                    # Simulate user answering (80% chance of correct answer for demo)
                    if random.random() < 0.8:
                        user_answers.append(card.answer)
                    else:
                        # Choose wrong answer from options if available
                        if card.options:
                            wrong_answers = [opt.split(")")[0] for opt in card.options if opt.split(")")[0] != card.answer]
                            user_answers.append(random.choice(wrong_answers) if wrong_answers else "X")
                        else:
                            user_answers.append("X")
                
                # Record results
                final_score, correct_count = self.record_quiz_results(day, questions, user_answers)
                
                # Show results
                st.success(f"✅ Day {day} completed! Score: {correct_count}/10 ({final_score:.1%})")
                
                # Wait 5 seconds before next day
                if day < 7:
                    st.info("⏳ Waiting 5 seconds for next day...")
                    time.sleep(5)
        
        # Show final results
        with results_placeholder.container():
            st.success("🎉 7-Day Simulation Completed!")
            self.show_simulation_summary()
    
    def show_simulation_summary(self):
        """Show summary of the simulation results"""
        if not self.current_student or not self.current_lesson:
            return
        
        student_sessions = [s for s in self.sessions 
                           if s.student_id == self.current_student.student_id 
                           and s.lesson_id == self.current_lesson.lesson_id]
        
        if student_sessions:
            st.subheader("📊 Simulation Summary")
            
            session_data = []
            for session in student_sessions:
                session_data.append({
                    'Day': session.day_number,
                    'Score': f"{session.score:.1%}",
                    'Correct': f"{int(session.score * 10)}/10",
                    'Date': session.session_date[:19]
                })
            
            df = pd.DataFrame(session_data)
            st.dataframe(df, use_container_width=True)
            
            # Show SM-2 statistics
            st.subheader("🧠 SM-2 Card Statistics")
            lesson_cards = [card for card in self.flashcards 
                           if card.topic_id in self.current_lesson.topics]
            
            if lesson_cards:
                avg_ease = sum(card.ease_factor for card in lesson_cards) / len(lesson_cards)
                due_cards = sum(1 for card in lesson_cards 
                               if card.next_review_date and 
                               datetime.fromisoformat(card.next_review_date).timestamp() <= datetime.now().timestamp())
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Cards", len(lesson_cards))
                with col2:
                    st.metric("Due Cards", due_cards)
                with col3:
                    st.metric("Avg Ease Factor", f"{avg_ease:.2f}")

# Initialize the system
if 'system' not in st.session_state:
    st.session_state.system = SpacedRepetitionSystem()
    st.session_state.system.load_data_from_json()

if 'current_quiz' not in st.session_state:
    st.session_state.current_quiz = None

if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = []

if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = False

if 'current_question' not in st.session_state:
    st.session_state.current_question = 0

if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False

# Main App
st.title("🎯 Adaptive Spaced Repetition System with SM-2")
st.markdown("---")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Home", "Student Registration", "Student Login", "Select Lesson", "Take Quiz", "7-Day Simulation", "Progress Dashboard"])

# Home Page
if page == "Home":
    st.header("Welcome to the Spaced Repetition System")
    st.markdown("""
    ### 🧠 How It Works:
    - **1-2-3-5-7 Algorithm**: Reviews on Days 1, 2, 3, 5, and 7
    - **SM-2 Spaced Repetition**: Adaptive intervals based on performance
    - **Adaptive Learning**: Focuses on your weak areas
    - **Multiple Choice**: Select A, B, C, or D for each question
    - **Progress Tracking**: Monitor your learning journey
    
    ### 🚀 Get Started:
    1. Register as a new student
    2. Login with your student ID
    3. Select a lesson to study
    4. Take quizzes based on the spaced repetition schedule
    5. Track your progress and improve weak areas
    """)
    
    if st.session_state.system.topics:
        st.subheader("📚 Available Topics")
        for topic in st.session_state.system.topics:
            st.write(f"**{topic.name}** ({topic.subject}) - {topic.description}")

# Student Registration
elif page == "Student Registration":
    st.header("Student Registration")
    
    with st.form("registration_form"):
        student_id = st.text_input("Student ID")
        name = st.text_input("Full Name")
        submitted = st.form_submit_button("Register")
        
        if submitted:
            if student_id and name:
                st.session_state.system.register_student(student_id, name)
            else:
                st.error("Please fill in all fields")

# Student Login
elif page == "Student Login":
    st.header("Student Login")
    
    with st.form("login_form"):
        student_id = st.text_input("Student ID")
        submitted = st.form_submit_button("Login")
        
        if submitted:
            if student_id:
                st.session_state.system.login_student(student_id)
            else:
                st.error("Please enter your Student ID")

# Select Lesson
elif page == "Select Lesson":
    st.header("Select a Lesson")
    
    if st.session_state.system.current_student:
        st.success(f"Logged in as: {st.session_state.system.current_student.name}")
        
        lessons = st.session_state.system.lessons
        if lessons:
            lesson_names = [f"{lesson.name} ({lesson.subject})" for lesson in lessons]
            selected_lesson = st.selectbox("Choose a lesson:", lesson_names)
            
            if st.button("Select Lesson"):
                selected_index = lesson_names.index(selected_lesson)
                st.session_state.system.current_lesson = lessons[selected_index]
                st.success(f"Selected: {st.session_state.system.current_lesson.name}")
        else:
            st.error("No lessons available!")
    else:
        st.warning("Please login first!")

# Take Quiz
elif page == "Take Quiz":
    st.header("Take Quiz")
    
    if st.session_state.system.current_student and st.session_state.system.current_lesson:
        st.success(f"Student: {st.session_state.system.current_student.name}")
        st.info(f"Lesson: {st.session_state.system.current_lesson.name}")
        
        next_day = st.session_state.system.get_next_day()
        
        if next_day == 0:
            st.success("🎉 Congratulations! You've completed this lesson!")
        else:
            st.subheader(f"Day {next_day} Quiz")
            
            if st.button("Start Quiz") and not st.session_state.quiz_submitted:
                questions = st.session_state.system.take_quiz(next_day)
                if questions:
                    st.session_state.current_quiz = questions
                    st.session_state.quiz_answers = [""] * len(questions)
                    st.session_state.quiz_submitted = False
                    st.session_state.current_question = 0
                    st.rerun()
            
            if st.session_state.current_quiz and not st.session_state.quiz_submitted:
                questions = st.session_state.current_quiz
                current_q = st.session_state.current_question
                
                if current_q < len(questions):
                    card = questions[current_q]
                    
                    st.subheader(f"Question {current_q + 1}/{len(questions)}")
                    st.write(f"**{card.question}**")
                    
                    if card.options:
                        options = [opt.split(")")[1].strip() for opt in card.options]
                        choice_labels = ["A", "B", "C", "D"]
                        
                        selected = st.radio("Select your answer:", options, key=f"q_{current_q}")
                        selected_index = options.index(selected) if selected in options else -1
                        
                        if selected_index >= 0:
                            st.session_state.quiz_answers[current_q] = choice_labels[selected_index]
                    
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if current_q > 0:
                            if st.button("Previous"):
                                st.session_state.current_question -= 1
                                st.rerun()
                    
                    with col2:
                        if st.session_state.quiz_answers[current_q]:
                            if current_q < len(questions) - 1:
                                if st.button("Next"):
                                    st.session_state.current_question += 1
                                    st.rerun()
                            else:
                                if st.button("Submit Quiz"):
                                    st.session_state.quiz_submitted = True
                                    st.rerun()
                
                elif st.session_state.quiz_submitted:
                    # Calculate results
                    final_score, correct_count = st.session_state.system.record_quiz_results(
                        next_day, 
                        st.session_state.current_quiz, 
                        st.session_state.quiz_answers
                    )
                    
                    st.success(f"🎉 Quiz Completed!")
                    st.metric("Score", f"{correct_count}/{len(questions)} ({final_score:.1%})")
                    
                    # Show SM-2 info
                    st.info("📊 SM-2 parameters updated based on your performance")
                    
                    # Show results for each question
                    st.subheader("Quiz Results")
                    for i, (card, user_answer) in enumerate(zip(questions, st.session_state.quiz_answers)):
                        is_correct = user_answer == card.answer
                        emoji = "✅" if is_correct else "❌"
                        
                        with st.expander(f"Q{i+1}: {emoji} {card.question}"):
                            st.write(f"**Your answer:** {user_answer}")
                            st.write(f"**Correct answer:** {card.answer}")
                            if card.options:
                                correct_option = next((opt for opt in card.options if opt.startswith(card.answer + ")")), "")
                                st.write(f"**Correct:** {correct_option}")
                            st.write(f"**Explanation:** {card.explanation}")
                            st.write(f"**SM-2 Stats:** Ease: {card.ease_factor:.2f}, Interval: {card.interval} days")
                    
                    if st.button("Take Another Quiz"):
                        st.session_state.current_quiz = None
                        st.session_state.quiz_answers = []
                        st.session_state.quiz_submitted = False
                        st.session_state.current_question = 0
                        st.rerun()
    else:
        st.warning("Please login and select a lesson first!")
# 7-Day Simulation
elif page == "7-Day Simulation":
    st.header("7-Day Simulation")
    
    if st.session_state.system.current_student and st.session_state.system.current_lesson:
        st.success(f"Student: {st.session_state.system.current_student.name}")
        st.info(f"Lesson: {st.session_state.system.current_lesson.name}")
        
        st.markdown("""
        ### 🚀 Interactive 7-Day Simulation
        This will simulate the complete 1-2-3-5-7 spaced repetition cycle.
        ⏱️ **5-second wait between days** for realistic pacing
        """)
        
        # Initialize simulation state
        if 'simulation_state' not in st.session_state:
            st.session_state.simulation_state = "not_started"
        
        # Start simulation
        if st.session_state.simulation_state == "not_started":
            if st.button("Start 7-Day Simulation"):
                st.session_state.simulation_state = "running"
                st.session_state.current_simulation_day = 1
                st.session_state.simulation_questions = None
                st.session_state.simulation_answers = []
                st.session_state.current_question_index = 0
                st.session_state.show_feedback = False
                st.session_state.day_completed = False
                st.session_state.wait_start_time = None
                st.rerun()
        
        # Simulation running
        elif st.session_state.simulation_state == "running":
            current_day = st.session_state.current_simulation_day
            
            # Show current day progress
            st.subheader(f"📅 Day {current_day} Simulation")
            
            # Load questions for current day if not loaded
            if st.session_state.simulation_questions is None:
                questions = st.session_state.system.take_quiz(current_day)
                if questions:
                    st.session_state.simulation_questions = questions
                    st.session_state.simulation_answers = [""] * len(questions)
                    st.session_state.current_question_index = 0
                    st.session_state.show_feedback = False
                else:
                    st.error("❌ No questions available for simulation!")
                    st.session_state.simulation_state = "not_started"
                    st.rerun()
            # Check if day is completed
            if st.session_state.day_completed:
                # ADD DUPLICATE CHECK HERE
                day_already_recorded = any(
                    s.student_id == st.session_state.system.current_student.student_id and
                    s.lesson_id == st.session_state.system.current_lesson.lesson_id and
                    s.day_number == current_day
                    for s in st.session_state.system.sessions
                )
                
                # Only record results if this day hasn't been recorded yet
                if not day_already_recorded:
                    # Record results for current day
                    final_score, correct_count = st.session_state.system.record_quiz_results(
                        current_day,
                        st.session_state.simulation_questions,
                        st.session_state.simulation_answers
                    )
                else:
                    # Calculate score without recording (for display only)
                    score = 0
                    for user_answer, card in zip(st.session_state.simulation_answers, st.session_state.simulation_questions):
                        if user_answer == card.answer:
                            score += 1
                    final_score = score / len(st.session_state.simulation_questions)
                    correct_count = score
                
                st.success(f"🎉 Day {current_day} Completed!")
                st.metric("Score", f"{correct_count}/{len(st.session_state.simulation_questions)} ({final_score:.1%})")
                
                # Show day summary
                st.subheader("📋 Day Summary")
                for i, (card, user_answer) in enumerate(zip(st.session_state.simulation_questions, st.session_state.simulation_answers)):
                    is_correct = user_answer == card.answer
                    emoji = "✅" if is_correct else "❌"
                    st.write(f"{emoji} Q{i+1}: {card.question[:50]}... - Your answer: {user_answer}")
                
                # Determine next day
                next_days = [1, 2, 3, 5, 7]
                current_index = next_days.index(current_day)
                
                if current_index < len(next_days) - 1:
                    next_day = next_days[current_index + 1]
                    
                    # Initialize wait time if not set
                    if st.session_state.wait_start_time is None:
                        st.session_state.wait_start_time = time.time()
                    
                    # Calculate elapsed time safely
                    if st.session_state.wait_start_time is not None:
                        elapsed_time = time.time() - st.session_state.wait_start_time
                        remaining_time = max(0, 5 - elapsed_time)
                        
                        st.info(f"⏳ Preparing Day {next_day}...")
                        
                        # Show countdown
                        progress = min(1.0, elapsed_time / 5)
                        st.progress(progress)
                        st.write(f"Next day starts in: {remaining_time:.1f} seconds")
                        
                        # Manual continue button
                        if st.button("Continue to Next Day Now"):
                            st.session_state.current_simulation_day = next_day
                            st.session_state.simulation_questions = None
                            st.session_state.simulation_answers = []
                            st.session_state.current_question_index = 0
                            st.session_state.show_feedback = False
                            st.session_state.day_completed = False
                            st.session_state.wait_start_time = None
                            st.rerun()
                        
                        # Auto-progress after 5 seconds
                        if elapsed_time >= 5:
                            st.session_state.current_simulation_day = next_day
                            st.session_state.simulation_questions = None
                            st.session_state.simulation_answers = []
                            st.session_state.current_question_index = 0
                            st.session_state.show_feedback = False
                            st.session_state.day_completed = False
                            st.session_state.wait_start_time = None
                            st.rerun()
                    else:
                        # Fallback if wait_start_time is None
                        st.info(f"⏳ Preparing Day {next_day}...")
                        if st.button("Continue to Next Day"):
                            st.session_state.current_simulation_day = next_day
                            st.session_state.simulation_questions = None
                            st.session_state.simulation_answers = []
                            st.session_state.current_question_index = 0
                            st.session_state.show_feedback = False
                            st.session_state.day_completed = False
                            st.session_state.wait_start_time = None
                            st.rerun()
                        
                else:
                    # Simulation completed
                    st.balloons()
                    st.success("🎊 7-Day Simulation Completed!")
                    
                    # Show final summary
                    st.subheader("📊 Final Simulation Summary")
                    student_sessions = [s for s in st.session_state.system.sessions 
                                       if s.student_id == st.session_state.system.current_student.student_id 
                                       and s.lesson_id == st.session_state.system.current_lesson.lesson_id]
                    
                    session_data = []
                    for session in student_sessions:
                        session_data.append({
                            'Day': session.day_number,
                            'Score': f"{session.score:.1%}",
                            'Correct': f"{int(session.score * 10)}/10",
                            'Date': session.session_date[:19]
                        })
                    
                    df = pd.DataFrame(session_data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Reset simulation state
                    st.session_state.simulation_state = "not_started"
                    st.session_state.wait_start_time = None
                    
                    if st.button("Start New Simulation"):
                        st.session_state.simulation_state = "running"
                        st.session_state.current_simulation_day = 1
                        st.session_state.simulation_questions = None
                        st.session_state.simulation_answers = []
                        st.session_state.current_question_index = 0
                        st.session_state.show_feedback = False
                        st.session_state.day_completed = False
                        st.session_state.wait_start_time = None
                        st.rerun()
            
            # Show current question or feedback
            elif st.session_state.current_question_index < len(st.session_state.simulation_questions):
                questions = st.session_state.simulation_questions
                current_q = st.session_state.current_question_index
                card = questions[current_q]
                
                if not st.session_state.show_feedback:
                    # Show question
                    st.subheader(f"Question {current_q + 1}/{len(questions)}")
                    st.write(f"**{card.question}**")
                    
                    # Show options if available
                    if card.options:
                        options = [opt.split(")")[1].strip() for opt in card.options]
                        choice_labels = ["A", "B", "C", "D"]
                        
                        selected = st.radio("Select your answer:", options, key=f"sim_q_{current_day}_{current_q}")
                        selected_index = options.index(selected) if selected in options else -1
                        
                        if selected_index >= 0:
                            st.session_state.simulation_answers[current_q] = choice_labels[selected_index]
                    
                    # Submit button - ALWAYS show this
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if st.session_state.simulation_answers[current_q]:
                            if st.button("Submit Answer", type="primary"):
                                st.session_state.show_feedback = True
                                st.rerun()
                    
                    with col2:
                        if current_q > 0:
                            if st.button("Previous Question"):
                                st.session_state.current_question_index -= 1
                                st.rerun()
                
                else:
                    # Show feedback
                    user_answer = st.session_state.simulation_answers[current_q]
                    is_correct = user_answer == card.answer
                    
                    st.subheader(f"Question {current_q + 1}/{len(questions)} - Feedback")
                    st.write(f"**{card.question}**")
                    
                    if is_correct:
                        st.success("✅ Correct!")
                    else:
                        st.error("❌ Incorrect")
                    
                    st.write(f"**Correct answer:** {card.answer}")
                    if card.options:
                        correct_option = next((opt for opt in card.options if opt.startswith(card.answer + ")")), "")
                        st.write(f"**Correct option:** {correct_option}")
                    st.write(f"**Explanation:** {card.explanation}")
                    st.info(f"📊 SM-2 updated: Ease Factor: {card.ease_factor:.2f}, Interval: {card.interval} days")
                    
                    # Navigation buttons for feedback screen
                    col1, col2, col3 = st.columns([1, 1, 1])
                    
                    with col1:
                        if current_q > 0:
                            if st.button("← Previous"):
                                st.session_state.current_question_index -= 1
                                st.session_state.show_feedback = False
                                st.rerun()
                    
                    with col2:
                        if st.button("Next Question →", type="primary"):
                            st.session_state.current_question_index += 1
                            st.session_state.show_feedback = False
                            
                            # Check if this was the last question
                            if st.session_state.current_question_index >= len(st.session_state.simulation_questions):
                                st.session_state.day_completed = True
                            st.rerun()
                    
                    with col3:
                        if st.button("Show Question Again"):
                            st.session_state.show_feedback = False
                            st.rerun()
            
            else:
                # This should not happen, but just in case
                st.session_state.day_completed = True
                st.rerun()
    
    else:
        st.warning("Please login and select a lesson first!")
elif page == "Progress Dashboard":
    st.header("Progress Dashboard")
    
    if st.session_state.system.current_student:
        student = st.session_state.system.current_student
        
        st.subheader(f"Student: {student.name}")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Learning Pace", f"{student.learning_pace:.1f}")
        with col2:
            st.metric("Current Streak", student.current_streak)
        with col3:
            st.metric("Weak Topics", len(student.weak_topics))
        
        # Show weak topics
        if student.weak_topics:
            st.subheader("📉 Weak Areas")
            weak_topic_names = []
            for topic_id in student.weak_topics:
                topic = next((t for t in st.session_state.system.topics if t.topic_id == topic_id), None)
                if topic:
                    weak_topic_names.append(topic.name)
            st.write(", ".join(weak_topic_names))
        
        # Show recent sessions
        student_sessions = [s for s in st.session_state.system.sessions 
                           if s.student_id == student.student_id]
        
        if student_sessions:
            st.subheader("📈 Recent Quiz Performance")
            
            # Create performance data
            session_data = []
            for session in student_sessions[-10:]:  # Last 10 sessions
                lesson_name = next((l.name for l in st.session_state.system.lessons 
                                  if l.lesson_id == session.lesson_id), "Unknown")
                session_data.append({
                    'Date': session.session_date[:10],
                    'Day': session.day_number,
                    'Lesson': lesson_name,
                    'Score': f"{session.score:.1%}",
                    'Correct': int(session.score * 10)
                })
            
            df = pd.DataFrame(session_data)
            st.dataframe(df, use_container_width=True)
            
            # Progress chart
            if len(session_data) > 1:
                chart_data = pd.DataFrame({
                    'Day': [s['Day'] for s in session_data],
                    'Score': [float(s['Score'].strip('%'))/100 for s in session_data]
                })
                st.line_chart(chart_data.set_index('Day')['Score'])
            
            # SM-2 Statistics
            st.subheader("🧠 SM-2 Learning Statistics")
            all_cards = st.session_state.system.flashcards
            if all_cards:
                reviewed_cards = [card for card in all_cards if card.times_reviewed > 0]
                if reviewed_cards:
                    avg_ease = sum(card.ease_factor for card in reviewed_cards) / len(reviewed_cards)
                    avg_interval = sum(card.interval for card in reviewed_cards) / len(reviewed_cards)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Reviewed Cards", len(reviewed_cards))
                    with col2:
                        st.metric("Avg Ease Factor", f"{avg_ease:.2f}")
                    with col3:
                        st.metric("Avg Interval", f"{avg_interval:.1f} days")
        else:
            st.info("No quiz history yet. Complete your first quiz to see progress!")
    else:
        st.warning("Please login to view your progress!")