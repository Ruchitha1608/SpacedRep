# Adaptive Spaced Repetition System 
Installation & Running
bash
```
# Install required dependencies
pip install streamlit pandas

# Run the application
streamlit run main.py
```
Fresh Start (Optional)
If you want to start with clean data, remove the student and session JSON files from the data folder:

```
# Remove existing data to start fresh
rm data/students.json data/sessions.json

```
## 📚 Project Overview

An intelligent flashcard system that uses spaced repetition algorithms to optimize your learning and improve long-term knowledge retention. The system adapts to your individual learning patterns and ensures you review material at the perfect time to prevent forgetting.

## 🎯 How It Works

### The Science Behind Spaced Repetition
Spaced repetition is based on the **"forgetting curve"** - the observation that we forget information exponentially over time. This system interrupts that curve by reminding you to review information just as you're about to forget it, strengthening your memory each time.

### Core Algorithm: SM-2
We use the proven **SM-2 algorithm** (popularized by Anki) which dynamically adjusts review intervals based on your performance:

- **Good answers** → Longer intervals between reviews
- **Difficult answers** → Shorter intervals, more frequent practice
- **Consistent success** → Cards become "easier" and appear less often

## 🚀 Key Features

### 📊 Smart Learning Analytics
- **Learning Pace**: Measures your optimal study speed (0.5-2.0 scale)
- **Performance Tracking**: Real-time progress monitoring
- **Weak Topic Identification**: Automatically flags areas needing focus
- **SM-2 Statistics**: Detailed insights into your learning patterns

### 🔄 Adaptive Question Selection
- **1-2-3-5-7 Day Schedule**: Proven spaced repetition intervals
- **Intelligent Mix**: Balances new material with review items
- **Weak Focus**: Prioritizes challenging concepts
- **Question Variations**: Prevents pattern memorization

### 🎮 Interactive Learning Modes
- **Daily Quizzes**: Regular spaced practice sessions
- **7-Day Simulation**: Complete learning cycle in one session
- **Progress Dashboard**: Comprehensive performance analytics
- **Real-time Feedback**: Immediate answer explanations

## 📈 Learning Metrics Explained

### Learning Pace (0.5-2.0)
- **⚡ 1.4+**: Very Fast - Excellent retention
- **🎯 1.1-1.4**: Fast - Strong learning ability  
- **✅ 0.9-1.1**: Optimal - Balanced progress
- **🐢 0.7-0.9**: Steady - Methodical learning
- **🐌 0.6-0.7**: Slow - Needs more time
- **⚠️ <0.6**: Needs Help - Additional support recommended

### SM-2 Statistics
- **Ease Factor**: Card difficulty (higher = easier)
- **Average Interval**: Days between reviews
- **Accuracy**: Overall correct answer percentage
- **Reviewed Cards**: Total learning interactions

## 🎯 Getting Started

### For Students:
1. **Register** with your student ID and name
2. **Select a lesson** from available topics
3. **Take daily quizzes** following the 1-2-3-5-7 schedule
4. **Track progress** on your personal dashboard
5. **Focus on weak areas** identified by the system

### Study Schedule:
- **Day 1**: Initial learning (10 questions)
- **Day 2**: First reinforcement (avoiding Day 1 questions)  
- **Day 3**: Weak topic focus (60% challenging material)
- **Day 5**: Intensive weak topic review (80% challenging material)
- **Day 7**: Comprehensive assessment

## 🔧 Technical Implementation

### Algorithm Details
- **SM-2 Spaced Repetition**: Adaptive interval calculation
- **Quality-based Learning**: 0-5 scoring system
- **Dynamic Difficulty**: Cards adjust to your performance
- **Performance Analytics**: Multi-factor pace calculation

### Data Management
- **JSON Storage**: Simple, portable data format
- **Automatic Backups**: Data persistence across sessions
- **Error Recovery**: Robust loading with multiple fallbacks
- **Student Profiles**: Individual progress tracking

## 📊 Understanding Your Progress

### What Makes Learning Pace Change?
**Improves Pace:**
- High quiz scores (80%+)
- Consistent daily study streaks  
- Good retention between reviews
- Regular practice habits

**Lowers Pace:**
- Low quiz performance
- Irregular study schedule
- Poor long-term retention
- Frequent wrong answers

### SM-2 Insights
The system provides intelligent feedback about:
- **Card difficulty trends** (are cards getting easier/harder?)
- **Optimal review timing** (are intervals too long/short?)
- **Learning patterns** (your personal retention characteristics)
- **Improvement recommendations** (based on your data)

## 💡 Best Practices

### For Optimal Results:
1. **Study Daily**: Maintain your learning streak
2. **Be Honest**: Don't cheat yourself - answer genuinely
3. **Trust the System**: The algorithm knows when you need review
4. **Focus on Weak Areas**: Use the identified topics for improvement
5. **Review Explanations**: Understand why answers are correct/incorrect

### Study Consistency:
- **🔥 7+ day streak**: Excellent consistency
- **⭐ 3-6 day streak**: Good regularity  
- **🌱 1-2 day streak**: Building habits

## 🎓 Learning Outcomes

With regular use, this system helps you:
- **Retain information longer** through optimal review timing
- **Identify knowledge gaps** automatically
- **Build consistent study habits** with streak tracking
- **Learn more efficiently** by focusing on what you don't know
- **Track measurable progress** with detailed analytics

## 🔍 Advanced Features

### Question Variation System
To ensure conceptual understanding (not just memorization):
- Multiple phrasings of the same concept
- Identical answer choices across variations
- Randomized selection each session
- Prevents pattern recognition

### 7-Day Simulation
- Experience complete learning cycle in one session
- Realistic timing between "days"
- Comprehensive progress summary
- Perfect for testing the system

---

 