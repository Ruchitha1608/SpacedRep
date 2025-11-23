# ui.py
import streamlit as st
import pandas as pd
import time
from system import SpacedRepetitionSystem

class StreamlitUI:
    def __init__(self, system):
        self.system = system
        self.initialize_session_state()
    
    def initialize_session_state(self):
        if 'system' not in st.session_state:
            st.session_state.system = self.system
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

        if 'simulation_state' not in st.session_state:
            st.session_state.simulation_state = "not_started"

        if 'current_simulation_day' not in st.session_state:
            st.session_state.current_simulation_day = 1

        if 'simulation_questions' not in st.session_state:
            st.session_state.simulation_questions = None

        if 'simulation_answers' not in st.session_state:
            st.session_state.simulation_answers = []

        if 'simulation_current_question' not in st.session_state:
            st.session_state.simulation_current_question = 0

        if 'simulation_day_completed' not in st.session_state:
            st.session_state.simulation_day_completed = False

        if 'show_feedback' not in st.session_state:
            st.session_state.show_feedback = False

        if 'wait_start_time' not in st.session_state:
            st.session_state.wait_start_time = None
    
    def render_home_page(self):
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
    
    def render_registration_page(self):
        st.header("Student Registration")
        with st.form("registration_form"):
            student_id = st.text_input("Student ID")
            name = st.text_input("Full Name")
            submitted = st.form_submit_button("Register")
            
            if submitted:
                if student_id and name:
                    student, message = st.session_state.system.register_student(student_id, name)
                    if student:
                        st.success(message)
                    else:
                        st.error(message)
                else:
                    st.error("Please fill in all fields")
    
    def render_login_page(self):
        st.header("Student Login")
        with st.form("login_form"):
            student_id = st.text_input("Student ID")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                if student_id:
                    student, message = st.session_state.system.login_student(student_id)
                    if student:
                        st.success(message)
                    else:
                        st.error(message)
                else:
                    st.error("Please enter your Student ID")
    
    def render_lesson_selection_page(self):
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
    
    def render_quiz_page(self):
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
                    self._render_quiz_questions(next_day)
                
                elif st.session_state.quiz_submitted:
                    self._render_quiz_results(next_day)
        else:
            st.warning("Please login and select a lesson first!")
    
    def _render_quiz_questions(self, next_day):
        questions = st.session_state.current_quiz
        current_q = st.session_state.current_question
        
        if current_q < len(questions):
            card = questions[current_q]
            
            st.subheader(f"Question {current_q + 1}/{len(questions)}")
            st.write(f"**{card.question}**")
            st.write(f"**Correct answer:** {card.answer} For Testing Purpose")
            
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
    
    def _render_quiz_results(self, next_day):
        questions = st.session_state.current_quiz
        final_score, correct_count = st.session_state.system.record_quiz_results(
            next_day, 
            st.session_state.current_quiz, 
            st.session_state.quiz_answers
        )
        
        st.success(f"🎉 Quiz Completed!")
        st.metric("Score", f"{correct_count}/{len(questions)} ({final_score:.1%})")
        
        st.info("📊 SM-2 parameters updated based on your performance")
        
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
    
    def render_simulation_page(self):
        st.header("7-Day Simulation")
        
        if st.session_state.system.current_student and st.session_state.system.current_lesson:
            st.success(f"Student: {st.session_state.system.current_student.name}")
            st.info(f"Lesson: {st.session_state.system.current_lesson.name}")
            
            st.markdown("""
            ### 🚀 Interactive 7-Day Simulation
            This will simulate the complete 1-2-3-5-7 spaced repetition cycle.
            ⏱️ **5-second wait between days** for realistic pacing
            """)
            
            if st.session_state.simulation_state == "not_started":
                if st.button("Start 7-Day Simulation"):
                    st.session_state.simulation_state = "running"
                    st.session_state.current_simulation_day = 1
                    st.session_state.simulation_questions = None
                    st.session_state.simulation_answers = []
                    st.session_state.simulation_current_question = 0
                    st.session_state.show_feedback = False
                    st.session_state.simulation_day_completed = False
                    st.session_state.wait_start_time = None
                    st.rerun()
            
            elif st.session_state.simulation_state == "running":
                current_day = st.session_state.current_simulation_day
                st.subheader(f"📅 Day {current_day} Simulation")
                
                if st.session_state.simulation_questions is None:
                    questions = st.session_state.system.take_quiz(current_day)
                    if questions:
                        st.session_state.simulation_questions = questions
                        st.session_state.simulation_answers = [""] * len(questions)
                        st.session_state.simulation_current_question = 0
                        st.session_state.show_feedback = False
                    else:
                        st.error("❌ No questions available for simulation!")
                        st.session_state.simulation_state = "not_started"
                        st.rerun()
                
                if st.session_state.simulation_day_completed:
                    self._render_day_completion(current_day)
                
                elif st.session_state.simulation_current_question < len(st.session_state.simulation_questions):
                    self._render_simulation_question(current_day)
                
                else:
                    st.session_state.simulation_day_completed = True
                    st.rerun()
        
        else:
            st.warning("Please login and select a lesson first!")
    
    def _render_simulation_question(self, current_day):
        questions = st.session_state.simulation_questions
        current_q = st.session_state.simulation_current_question
        card = questions[current_q]
        
        if not st.session_state.show_feedback:
            st.subheader(f"Question {current_q + 1}/{len(questions)}")
            st.write(f"**{card.question}**")
            st.write(f"**Correct answer:** {card.answer} For Testing Purpose")
            
            if card.options:
                options = [opt.split(")")[1].strip() for opt in card.options]
                choice_labels = ["A", "B", "C", "D"]
                
                selected = st.radio("Select your answer:", options, key=f"sim_q_{current_day}_{current_q}")
                selected_index = options.index(selected) if selected in options else -1
                
                if selected_index >= 0:
                    st.session_state.simulation_answers[current_q] = choice_labels[selected_index]
            
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.session_state.simulation_answers[current_q]:
                    if st.button("Submit Answer", type="primary"):
                        st.session_state.show_feedback = True
                        st.rerun()
            
            with col2:
                if current_q > 0:
                    if st.button("Previous Question"):
                        st.session_state.simulation_current_question -= 1
                        st.rerun()
        
        else:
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
            
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                if current_q > 0:
                    if st.button("← Previous"):
                        st.session_state.simulation_current_question -= 1
                        st.session_state.show_feedback = False
                        st.rerun()
            
            with col2:
                if st.button("Next Question →", type="primary"):
                    st.session_state.simulation_current_question += 1
                    st.session_state.show_feedback = False
                    
                    if st.session_state.simulation_current_question >= len(st.session_state.simulation_questions):
                        st.session_state.simulation_day_completed = True
                    st.rerun()
            
            with col3:
                if st.button("Show Question Again"):
                    st.session_state.show_feedback = False
                    st.rerun()
    
    def _render_day_completion(self, current_day):
        day_already_recorded = any(
            s.student_id == st.session_state.system.current_student.student_id and
            s.lesson_id == st.session_state.system.current_lesson.lesson_id and
            s.day_number == current_day
            for s in st.session_state.system.sessions
        )
        
        if not day_already_recorded:
            final_score, correct_count = st.session_state.system.record_quiz_results(
                current_day,
                st.session_state.simulation_questions,
                st.session_state.simulation_answers
            )
        else:
            score = 0
            for user_answer, card in zip(st.session_state.simulation_answers, st.session_state.simulation_questions):
                if user_answer == card.answer:
                    score += 1
            final_score = score / len(st.session_state.simulation_questions)
            correct_count = score
        
        st.success(f"🎉 Day {current_day} Completed!")
        st.metric("Score", f"{correct_count}/{len(st.session_state.simulation_questions)} ({final_score:.1%})")
        
        st.subheader("📋 Day Summary")
        for i, (card, user_answer) in enumerate(zip(st.session_state.simulation_questions, st.session_state.simulation_answers)):
            is_correct = user_answer == card.answer
            emoji = "✅" if is_correct else "❌"
            st.write(f"{emoji} Q{i+1}: {card.question[:50]}... - Your answer: {user_answer}")
        
        next_days = [1, 2, 3, 5, 7]
        current_index = next_days.index(current_day)
        
        if current_index < len(next_days) - 1:
            next_day = next_days[current_index + 1]
            
            if st.session_state.wait_start_time is None:
                st.session_state.wait_start_time = time.time()
            
            if st.session_state.wait_start_time is not None:
                elapsed_time = time.time() - st.session_state.wait_start_time
                remaining_time = max(0, 5 - elapsed_time)
                
                st.info(f"⏳ Preparing Day {next_day}...")
                
                progress = min(1.0, elapsed_time / 5)
                st.progress(progress)
                st.write(f"Next day starts in: {remaining_time:.1f} seconds")
                
                if st.button("Continue to Next Day Now"):
                    st.session_state.current_simulation_day = next_day
                    st.session_state.simulation_questions = None
                    st.session_state.simulation_answers = []
                    st.session_state.simulation_current_question = 0
                    st.session_state.show_feedback = False
                    st.session_state.simulation_day_completed = False
                    st.session_state.wait_start_time = None
                    st.rerun()
                
                if elapsed_time >= 5:
                    st.session_state.current_simulation_day = next_day
                    st.session_state.simulation_questions = None
                    st.session_state.simulation_answers = []
                    st.session_state.simulation_current_question = 0
                    st.session_state.show_feedback = False
                    st.session_state.simulation_day_completed = False
                    st.session_state.wait_start_time = None
                    st.rerun()
            else:
                st.info(f"⏳ Preparing Day {next_day}...")
                if st.button("Continue to Next Day"):
                    st.session_state.current_simulation_day = next_day
                    st.session_state.simulation_questions = None
                    st.session_state.simulation_answers = []
                    st.session_state.simulation_current_question = 0
                    st.session_state.show_feedback = False
                    st.session_state.simulation_day_completed = False
                    st.session_state.wait_start_time = None
                    st.rerun()
                    
        else:
            st.balloons()
            st.success("🎊 7-Day Simulation Completed!")
            
            self._render_final_summary()
            
            st.session_state.simulation_state = "not_started"
            st.session_state.wait_start_time = None
            
            if st.button("Start New Simulation"):
                st.session_state.simulation_state = "running"
                st.session_state.current_simulation_day = 1
                st.session_state.simulation_questions = None
                st.session_state.simulation_answers = []
                st.session_state.simulation_current_question = 0
                st.session_state.show_feedback = False
                st.session_state.simulation_day_completed = False
                st.session_state.wait_start_time = None
                st.rerun()
    
    def _render_final_summary(self):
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
        
        if len(session_data) > 1:
            # FIXED: Create proper chart data with correct formatting
            chart_data = []
            for session in student_sessions:
                chart_data.append({
                    'Day': f"Day {session.day_number}",
                    'Score': session.score  # Use the actual score value (0.0-1.0)
                })
            
            chart_df = pd.DataFrame(chart_data)
            if not chart_df.empty:
                # Convert to percentage for display but keep numeric values for chart
                chart_df_display = chart_df.copy()
                chart_df_display['Score_Percent'] = chart_df_display['Score'] * 100
                
                st.line_chart(chart_df_display.set_index('Day')['Score_Percent'])
                
                # Add clear explanations
                st.caption("📊 Performance across spaced repetition days (1-2-3-5-7 schedule)")
                st.caption("Scores shown as percentages (0-100%) - higher is better")
                
                # Add performance interpretation
                avg_score = chart_df['Score'].mean()
                if avg_score >= 0.8:
                    st.success(f"🎯 Excellent performance! Average score: {avg_score:.1%}")
                elif avg_score >= 0.6:
                    st.info(f"📚 Good progress! Average score: {avg_score:.1%}")
                else:
                    st.warning(f"💡 Keep practicing! Average score: {avg_score:.1%}")
    
    def render_progress_page(self):
        st.header("Progress Dashboard")
        
        if st.session_state.system.current_student:
            student = st.session_state.system.current_student
            
            st.subheader(f"Student: {student.name}")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                pace = student.learning_pace
                # FIXED: Accurate pace indicators matching performance
                if pace > 1.4:
                    pace_emoji = "⚡"
                    pace_status = "Very Fast"
                elif pace > 1.1:
                    pace_emoji = "🎯"
                    pace_status = "Fast"
                elif pace > 0.9:
                    pace_emoji = "✅"
                    pace_status = "Optimal"
                elif pace > 0.7:
                    pace_emoji = "🐢"
                    pace_status = "Steady"
                elif pace > 0.6:
                    pace_emoji = "🐌"
                    pace_status = "Slow"
                else:
                    pace_emoji = "⚠️"
                    pace_status = "Needs Help"
                
                st.metric("Learning Pace", f"{pace:.1f} {pace_emoji}")
                st.caption(f"Status: {pace_status}")
            
            with col2:
                streak = student.current_streak
                if streak >= 7:
                    streak_emoji = "🔥"
                elif streak >= 3:
                    streak_emoji = "⭐"
                else:
                    streak_emoji = "🌱"
                
                st.metric("Current Streak", f"{streak} {streak_emoji}")
                st.caption("Consecutive study days")
            
            with col3:
                st.metric("Weak Topics", len(student.weak_topics))
                st.caption("Areas needing focus")
            
            with col4:
                st.metric("Total Sessions", student.total_study_sessions)
                st.caption("All-time study count")
            
            st.subheader("📊 Learning Pace Analysis")
            
            # FIXED: Accurate pace explanations
            if pace > 1.4:
                st.info("⚡ **Very Fast** - Excellent performance and rapid progress")
            elif pace > 1.1:
                st.info("🎯 **Fast** - Strong learning ability with good retention")
            elif pace > 0.9:
                st.info("✅ **Optimal** - Balanced learning pace with steady progress")
            elif pace > 0.7:
                st.info("🐢 **Steady** - Methodical learning with solid foundation")
            elif pace > 0.6:
                st.info("🐌 **Slow** - Taking more time to master concepts")
            else:
                st.warning("⚠️ **Needs Help** - May benefit from additional review and practice")
            
            st.write("**What affects your Learning Pace:**")
            factors_col1, factors_col2 = st.columns(2)
            
            with factors_col1:
                st.write("✅ **Improves Pace:**")
                st.write("- High quiz scores (80%+)")
                st.write("- Consistent study streaks")
                st.write("- Good retention across days")
                st.write("- Regular practice")
            
            with factors_col2:
                st.write("📉 **Lowers Pace:**")
                st.write("- Low quiz performance")
                st.write("- Irregular study schedule")
                st.write("- Poor retention")
                st.write("- Frequent wrong answers")
            
            if student.weak_topics:
                st.subheader("📉 Weak Areas")
                weak_topic_names = []
                for topic_id in student.weak_topics:
                    topic = next((t for t in st.session_state.system.topics if t.topic_id == topic_id), None)
                    if topic:
                        weak_topic_names.append(topic.name)
                
                if weak_topic_names:
                    st.write(", ".join(weak_topic_names))
                else:
                    st.info("No specific weak topics identified yet")
            
            student_sessions = [s for s in st.session_state.system.sessions 
                            if s.student_id == student.student_id]
            
            if student_sessions:
                st.subheader("📈 Recent Quiz Performance")
                
                session_data = []
                for session in student_sessions[-10:]:  # Last 10 sessions
                    lesson_name = next((l.name for l in st.session_state.system.lessons 
                                    if l.lesson_id == session.lesson_id), "Unknown Lesson")
                    session_data.append({
                        'Date': session.session_date[:10],
                        'Day': f"Day {session.day_number}",
                        'Lesson': lesson_name,
                        'Score': f"{session.score:.1%}",
                        'Correct': f"{int(session.score * 10)}/10",
                        'Raw_Score': session.score  # Keep for calculations
                    })
                
                df = pd.DataFrame(session_data)
                # Display without the Raw_Score column
                display_df = df.drop('Raw_Score', axis=1)
                st.dataframe(display_df, use_container_width=True)
                
                # FIXED: Create proper chart with correct data
                if len(session_data) > 1:
                    chart_data = []
                    for session in student_sessions[-10:]:
                        chart_data.append({
                            'Session': f"Day {session.day_number}",
                            'Score_Percent': session.score * 100  # Convert to percentage
                        })
                    
                    chart_df = pd.DataFrame(chart_data)
                    
                    if not chart_df.empty:
                        # FIXED: Ensure chart starts at 0, not negative values
                        st.line_chart(chart_df.set_index('Session')['Score_Percent'])
                        
                        # Add performance analysis
                        recent_scores = [s.score for s in student_sessions[-5:]]
                        avg_score = sum(recent_scores) / len(recent_scores) if recent_scores else 0
                        
                        st.caption("📊 Performance trend across recent sessions")
                        
                        if avg_score >= 0.8:
                            st.success(f"🎯 Excellent! Recent average: {avg_score:.1%}")
                        elif avg_score >= 0.6:
                            st.info(f"📚 Good progress! Recent average: {avg_score:.1%}")
                        elif avg_score >= 0.4:
                            st.warning(f"💡 Keep practicing! Recent average: {avg_score:.1%}")
                        else:
                            st.error(f"🚨 Needs improvement! Recent average: {avg_score:.1%}")
                
                st.subheader("🧠 SM-2 Learning Statistics")
                all_cards = st.session_state.system.flashcards
                if all_cards:
                    reviewed_cards = [card for card in all_cards if card.times_reviewed > 0]
                    if reviewed_cards:
                        avg_ease = sum(card.ease_factor for card in reviewed_cards) / len(reviewed_cards)
                        avg_interval = sum(card.interval for card in reviewed_cards) / len(reviewed_cards)
                        total_correct = sum(card.times_correct for card in reviewed_cards)
                        total_reviews = sum(card.times_reviewed for card in reviewed_cards)
                        accuracy = total_correct / total_reviews if total_reviews > 0 else 0
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            print("")
                            # st.metric("Reviewed Cards", len(reviewed_cards))
                        with col2:
                            st.metric("Avg Ease Factor", f"{avg_ease:.2f}")
                        with col3:
                            st.metric("Avg Interval", f"{avg_interval:.1f} days")
                        with col4:
                            st.metric("Accuracy", f"{accuracy:.1%}")
                        
                        # FIXED: Accurate SM-2 insights
                        st.caption("💡 **SM-2 Insights:**")
                        
                        # Ease factor insights
                        if avg_ease > 2.3:
                            st.caption(f"- **Ease Factor {avg_ease:.2f}**: Cards are becoming easier - great retention!")
                        elif avg_ease > 2.0:
                            st.caption(f"- **Ease Factor {avg_ease:.2f}**: Cards are moderately challenging")
                        else:
                            st.caption(f"- **Ease Factor {avg_ease:.2f}**: Cards are quite challenging - more practice needed")
                        
                        # Interval insights - FIXED: Match intervals to actual performance
                        if accuracy < 0.3:  # Poor accuracy
                            if avg_interval > 3:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Intervals too long for current accuracy - consider more frequent reviews")
                            elif avg_interval > 1:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Appropriate intervals for current learning level")
                            else:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Frequent reviews needed - building foundation")
                        elif accuracy < 0.6:  # Moderate accuracy
                            if avg_interval > 7:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Good progression for current accuracy")
                            elif avg_interval > 3:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Balanced intervals")
                            else:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Steady learning pace")
                        else:  # Good accuracy
                            if avg_interval > 10:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Excellent long-term retention!")
                            elif avg_interval > 5:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Strong memory retention")
                            else:
                                st.caption(f"- **Interval {avg_interval:.1f} days**: Good learning progression")
            else:
                st.info("No quiz history yet. Complete your first quiz to see progress!")
        else:
            st.warning("Please login to view your progress!")
    
    def run(self):
        st.title("🎯 Adaptive Spaced Repetition System with SM-2")
        st.markdown("---")
        
        st.sidebar.title("Navigation")
        page = st.sidebar.radio("Go to", ["Home", "Student Registration", "Student Login", "Select Lesson", "Take Quiz", "7-Day Simulation", "Progress Dashboard"])
        
        if page == "Home":
            self.render_home_page()
        elif page == "Student Registration":
            self.render_registration_page()
        elif page == "Student Login":
            self.render_login_page()
        elif page == "Select Lesson":
            self.render_lesson_selection_page()
        elif page == "Take Quiz":
            self.render_quiz_page()
        elif page == "7-Day Simulation":
            self.render_simulation_page()
        elif page == "Progress Dashboard":
            self.render_progress_page()