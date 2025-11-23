# models.py
import json
from datetime import datetime

class Student:
    def __init__(self, student_id, name, learning_pace=1.0, current_streak=0, 
                 weak_topics=None, performance_history=None, last_study_date=None,
                 total_study_sessions=0, average_retention=0.0, learning_velocity=1.0, **kwargs):
        self.student_id = student_id
        self.name = name
        self.learning_pace = learning_pace
        self.current_streak = current_streak
        self.weak_topics = weak_topics or []
        self.performance_history = performance_history or []
        self.last_study_date = last_study_date
        self.total_study_sessions = total_study_sessions
        self.average_retention = average_retention
        self.learning_velocity = learning_velocity

class Topic:
    def __init__(self, topic_id, name, description, subject, **kwargs):
        self.topic_id = topic_id
        self.name = name
        self.description = description
        self.subject = subject

 

class Flashcard:
    def __init__(self, flashcard_id=None, card_id=None, question=None, answer=None, topic_id=None, options=None, 
                 explanation="", ease_factor=2.5, interval=0, consecutive_correct=0,
                 times_reviewed=0, times_correct=0, next_review_date=None, question_variations=None, **kwargs):
        # Handle both flashcard_id and card_id for backward compatibility
        self.flashcard_id = flashcard_id or card_id
        self.question = question
        self.answer = answer
        self.topic_id = topic_id
        self.options = options or []
        self.explanation = explanation
        self.ease_factor = ease_factor
        self.interval = interval
        self.consecutive_correct = consecutive_correct
        self.times_reviewed = times_reviewed
        self.times_correct = times_correct
        self.next_review_date = next_review_date
        self.question_variations = question_variations or []  # List of alternative questions

class Lesson:
    def __init__(self, lesson_id, name, subject, topics, **kwargs):
        self.lesson_id = lesson_id
        self.name = name
        self.subject = subject
        self.topics = topics

class ReviewSession:
    def __init__(self, session_id, student_id, lesson_id, session_date, day_number, 
                 score, questions_asked, answers_given, correct_answers, **kwargs):
        self.session_id = session_id
        self.student_id = student_id
        self.lesson_id = lesson_id
        self.session_date = session_date
        self.day_number = day_number
        self.score = score
        self.questions_asked = questions_asked
        self.answers_given = answers_given
        self.correct_answers = correct_answers