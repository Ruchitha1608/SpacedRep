# system.py
import json
import random
import os
from datetime import datetime
from models import Student, Topic, Flashcard, Lesson, ReviewSession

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
        encodings = ['utf-8', 'utf-16', 'latin-1']
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return json.load(f)
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
            except Exception:
                continue
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return json.load(f)
        except Exception as e:
            print(f"Failed to load {file_path}: {e}")
            return None
    
    def load_data_from_json(self):
        try:
            if not os.path.exists(self.data_folder):
                os.makedirs(self.data_folder)
                print(f"📁 Created {self.data_folder} folder")

            # Load topics
            topics_path = self.get_file_path('topics.json')
            if os.path.exists(topics_path):
                data = self.load_json_with_fallback(topics_path)
                if data:
                    self.topics = []
                    for item in data.get('topics', []):
                        try:
                            known_fields = {k: v for k, v in item.items() 
                                          if k in ['topic_id', 'name', 'description', 'subject']}
                            topic = Topic(**known_fields)
                            self.topics.append(topic)
                        except Exception as e:
                            print(f"⚠️ Warning: Could not load topic {item.get('topic_id', 'unknown')}: {e}")
                            continue
                    print(f"✅ Loaded {len(self.topics)} topics")

            # Load lessons
            lessons_path = self.get_file_path('lessons.json')
            if os.path.exists(lessons_path):
                data = self.load_json_with_fallback(lessons_path)
                if data:
                    self.lessons = []
                    for item in data.get('lessons', []):
                        try:
                            known_fields = {k: v for k, v in item.items() 
                                          if k in ['lesson_id', 'name', 'description', 'subject', 'topics']}
                            lesson = Lesson(**known_fields)
                            self.lessons.append(lesson)
                        except Exception as e:
                            print(f"⚠️ Warning: Could not load lesson {item.get('lesson_id', 'unknown')}: {e}")
                            continue
                    print(f"✅ Loaded {len(self.lessons)} lessons")

            # Load flashcards
            flashcards_path = self.get_file_path('flashcards.json')
            if os.path.exists(flashcards_path):
                data = self.load_json_with_fallback(flashcards_path)
                if data:
                    flashcards_data = []
                    for item in data.get('flashcards', []):
                        try:
                            if 'ease_factor' not in item:
                                item['ease_factor'] = 2.5
                            if 'interval' not in item:
                                item['interval'] = 0
                            # Include question_variations in known fields
                            known_fields = {k: v for k, v in item.items() 
                                          if k in ['flashcard_id', 'question', 'answer', 'topic_id', 
                                                  'options', 'explanation', 'ease_factor', 'interval',
                                                  'consecutive_correct', 'times_reviewed', 'times_correct',
                                                  'next_review_date', 'question_variations']}
                            flashcards_data.append(known_fields)
                        except Exception as e:
                            print(f"⚠️ Warning: Could not load flashcard {item.get('flashcard_id', 'unknown')}: {e}")
                            continue
                    
                    self.flashcards = [Flashcard(**item) for item in flashcards_data]
                    print(f"✅ Loaded {len(self.flashcards)} flashcards")

            # Load students
            students_path = self.get_file_path('students.json')
            if os.path.exists(students_path) and os.path.getsize(students_path) > 0:
                data = self.load_json_with_fallback(students_path)
                if data:
                    students_data = []
                    for item in data.get('students', []):
                        try:
                            # Ensure all required fields exist with proper defaults
                            if 'total_study_sessions' not in item:
                                item['total_study_sessions'] = len(item.get('performance_history', []))
                            if 'average_retention' not in item:
                                item['average_retention'] = 0.0
                            if 'learning_velocity' not in item:
                                item['learning_velocity'] = 1.0
                            if 'last_study_date' not in item:
                                item['last_study_date'] = None
                            if 'learning_pace' not in item:
                                item['learning_pace'] = 1.0
                            if 'current_streak' not in item:
                                item['current_streak'] = 0
                            if 'weak_topics' not in item:
                                item['weak_topics'] = []
                            if 'performance_history' not in item:
                                item['performance_history'] = []
                                
                            known_fields = {k: v for k, v in item.items() 
                                          if k in ['student_id', 'name', 'learning_pace', 'current_streak',
                                                  'weak_topics', 'performance_history', 'last_study_date',
                                                  'total_study_sessions', 'average_retention', 'learning_velocity']}
                            students_data.append(known_fields)
                        except Exception as e:
                            print(f"⚠️ Warning: Could not load student {item.get('student_id', 'unknown')}: {e}")
                            continue
                    
                    self.students = [Student(**item) for item in students_data]
                    print(f"✅ Loaded {len(self.students)} students")
                else:
                    self.students = []
            else:
                self.students = []

            # Load sessions
            sessions_path = self.get_file_path('sessions.json')
            if os.path.exists(sessions_path) and os.path.getsize(sessions_path) > 0:
                data = self.load_json_with_fallback(sessions_path)
                if data:
                    sessions_data = []
                    for item in data.get('sessions', []):
                        try:
                            known_fields = {k: v for k, v in item.items() 
                                          if k in ['session_id', 'student_id', 'lesson_id', 'session_date',
                                                  'day_number', 'score', 'questions_asked', 'answers_given',
                                                  'correct_answers']}
                            sessions_data.append(known_fields)
                        except Exception as e:
                            print(f"⚠️ Warning: Could not load session {item.get('session_id', 'unknown')}: {e}")
                            continue
                    
                    self.sessions = [ReviewSession(**item) for item in sessions_data]
                    print(f"✅ Loaded {len(self.sessions)} sessions")
                else:
                    self.sessions = []
            else:
                self.sessions = []

            return True
        except Exception as e:
            print(f"❌ Unexpected error loading data: {e}")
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
            
            print("💾 Data saved successfully!")
            return True
        except Exception as e:
            print(f"❌ Error saving data: {e}")
            return False
    
    def register_student(self, student_id, name):
        if any(s.student_id == student_id for s in self.students):
            return None, "❌ Student ID already exists!"
        
        new_student = Student(student_id=student_id, name=name)
        self.students.append(new_student)
        self.current_student = new_student
        self.save_student_data()
        return new_student, f"✅ Student {name} registered successfully!"
    
    def login_student(self, student_id):
        for student in self.students:
            if student.student_id == student_id:
                self.current_student = student
                return student, f"✅ Welcome back, {student.name}!"
        return None, "❌ Student not found!"
    
    def update_sm2_parameters(self, card, quality):
        """FIXED: Proper SM-2 algorithm implementation"""
        # Update ease factor first
        card.ease_factor = max(1.3, card.ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
        
        if quality >= 3:  # Correct response
            if card.consecutive_correct == 0:
                card.interval = 1
            elif card.consecutive_correct == 1:
                card.interval = 6
            else:
                card.interval = round(card.interval * card.ease_factor)
            
            card.consecutive_correct += 1
        else:  # Incorrect response
            card.consecutive_correct = 0
            card.interval = 1
            # Only reduce ease factor for very poor performance (quality 0-2)
            if quality < 3:
                card.ease_factor = max(1.3, card.ease_factor - 0.2)
        
        # Set next review date
        if card.interval > 0:
            next_review = datetime.now().timestamp() + (card.interval * 86400)
            card.next_review_date = datetime.fromtimestamp(next_review).isoformat()
        
        print(f"🔍 SM-2 Update - Quality: {quality}, New Interval: {card.interval}, New Ease: {card.ease_factor:.2f}")

    def get_random_question_variation(self, card):
        """Get a random question variation for the card"""
        if hasattr(card, 'question_variations') and card.question_variations:
            # Return a random variation from the list
            return random.choice(card.question_variations)
        else:
            # Fallback to original question
            return card.question

    def calculate_learning_pace(self, student):
        """FIXED: Accurate learning pace calculation matching performance"""
        if not student.performance_history:
            return 1.0  # Default for new students
        
        # Get recent sessions for this student
        student_sessions = [s for s in self.sessions 
                        if s.student_id == student.student_id]
        
        if not student_sessions:
            return 1.0
        
        # Calculate average score from actual sessions
        recent_sessions = student_sessions[-5:]  # Last 5 sessions
        if not recent_sessions:
            return 1.0
            
        avg_score = sum(session.score for session in recent_sessions) / len(recent_sessions)
        
        print(f"🔍 DEBUG - Recent session scores: {[s.score for s in recent_sessions]}")
        print(f"🔍 DEBUG - Average score: {avg_score:.2f}")
        
        # FIXED: Realistic pace calculation based on actual performance
        # 76% average should give ~1.0-1.1 pace
        if avg_score >= 0.9:    # 90%+ = Very Fast
            base_pace = 1.4
        elif avg_score >= 0.8:  # 80-89% = Fast
            base_pace = 1.2
        elif avg_score >= 0.7:  # 70-79% = Optimal  
            base_pace = 1.0
        elif avg_score >= 0.6:  # 60-69% = Good
            base_pace = 0.9
        elif avg_score >= 0.5:  # 50-59% = Steady
            base_pace = 0.8
        elif avg_score >= 0.4:  # 40-49% = Slow
            base_pace = 0.7
        elif avg_score >= 0.3:  # 30-39% = Very Slow
            base_pace = 0.6
        else:                   # <30% = Needs Help
            base_pace = 0.5
        
        # Apply small streak bonus
        streak_bonus = min(0.1, student.current_streak * 0.01)
        
        learning_pace = base_pace + streak_bonus
        
        # Cap the range
        learning_pace = max(0.5, min(2.0, learning_pace))
        
        print(f"🔍 DEBUG - Score: {avg_score:.2f}, Base: {base_pace:.2f}, Streak: {streak_bonus:.2f}, Final: {learning_pace:.2f}")
        return round(learning_pace, 2)
    def update_streak_and_pace(self, student):
        today = datetime.now().date()
        
        if student.last_study_date:
            last_date = datetime.fromisoformat(student.last_study_date).date()
            days_since_last = (today - last_date).days
            
            if days_since_last == 1:
                student.current_streak += 1
            elif days_since_last > 1:
                student.current_streak = 1
        else:
            student.current_streak = 1
        
        student.last_study_date = today.isoformat()
        student.total_study_sessions += 1
        
        # Update learning pace based on actual performance
        student.learning_pace = self.calculate_learning_pace(student)
    
    def get_questions_for_day(self, day_number):
        if not self.current_lesson:
            return []
            
        lesson_cards = [card for card in self.flashcards 
                       if card.topic_id in self.current_lesson.topics]
        
        if len(lesson_cards) < 10:
            return lesson_cards
        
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
        
        available_cards = due_cards + new_cards
        
        if len(available_cards) < 10:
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
            return None
        
        questions = self.get_questions_for_day(day_number)
        
        # Create a copy of questions with random variations
        varied_questions = []
        for card in questions:
            # Create a copy of the card with a random question variation
            varied_card = Flashcard(
                flashcard_id=card.flashcard_id,
                question=self.get_random_question_variation(card),
                answer=card.answer,
                topic_id=card.topic_id,
                options=card.options.copy(),
                explanation=card.explanation,
                ease_factor=card.ease_factor,
                interval=card.interval,
                consecutive_correct=card.consecutive_correct,
                times_reviewed=card.times_reviewed,
                times_correct=card.times_correct,
                next_review_date=card.next_review_date
            )
            varied_questions.append(varied_card)
        
        return varied_questions
        
    def record_quiz_results(self, day_number, questions, user_answers):
        # Use the varied questions directly - they have the correct answers that match the displayed questions
        existing_session = next((s for s in self.sessions 
                            if (s.student_id == self.current_student.student_id and 
                                s.lesson_id == self.current_lesson.lesson_id and 
                                s.day_number == day_number)), None)
        
        if existing_session:
            existing_session.session_date = datetime.now().isoformat()
            existing_session.questions_asked = [card.question for card in questions]
            existing_session.answers_given = user_answers
            existing_session.correct_answers = [card.answer for card in questions]  # Use varied card answers
            
            score = 0
            for user_answer, card in zip(user_answers, questions):
                if user_answer == card.answer:  # Check against varied card's answer
                    score += 1
                    # Find original card to update SM-2 parameters
                    original_card = next((c for c in self.flashcards 
                                        if c.flashcard_id == card.flashcard_id), card)
                    original_card.times_correct += 1
                    quality = 4
                else:
                    quality = 2
                    original_card = next((c for c in self.flashcards 
                                        if c.flashcard_id == card.flashcard_id), card)
                    original_card.consecutive_correct = 0
                
                self.update_sm2_parameters(original_card, quality)
                original_card.times_reviewed += 1
            
            final_score = score / len(questions)
            existing_session.score = final_score
            
        else:
            score = 0
            questions_asked = []
            answers_given = []
            correct_answers = []
            
            for card, user_answer in zip(questions, user_answers):
                questions_asked.append(card.question)
                answers_given.append(user_answer)
                correct_answers.append(card.answer)
                
                # Find original card to update SM-2 parameters
                original_card = next((c for c in self.flashcards 
                                    if c.flashcard_id == card.flashcard_id), card)
                original_card.times_reviewed += 1
                
                if user_answer == card.answer:  # Check against varied card's answer
                    score += 1
                    original_card.times_correct += 1
                    quality = 4
                else:
                    quality = 2
                    original_card.consecutive_correct = 0
                
                self.update_sm2_parameters(original_card, quality)
            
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
        
        # FIXED: Create proper performance history entry
        performance_entry = {
            'lesson_id': self.current_lesson.lesson_id,
            'day': day_number,
            'score': final_score,
            'date': datetime.now().isoformat()
        }
        
        # Remove existing entry for this day if it exists
        self.current_student.performance_history = [
            entry for entry in self.current_student.performance_history 
            if not (entry.get('lesson_id') == self.current_lesson.lesson_id and entry.get('day') == day_number)
        ]
        
        self.current_student.performance_history.append(performance_entry)
        
        # FIXED: Update weak topics with better threshold
        if final_score < 0.7:
            for card in questions:
                original_card = next((c for c in self.flashcards 
                                    if c.flashcard_id == card.flashcard_id), card)
                if original_card.topic_id not in self.current_student.weak_topics:
                    self.current_student.weak_topics.append(original_card.topic_id)
        
        # Update learning pace and streak
        self.update_streak_and_pace(self.current_student)
        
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