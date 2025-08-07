-- AI LMS Database Setup
-- This file creates all necessary tables for the AI-Powered Learning Management System

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS ai_lms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_lms_db;

-- Courses table
CREATE TABLE IF NOT EXISTS ai_lms_courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    instructor_id INT NOT NULL,
    category VARCHAR(100),
    difficulty_level ENUM('beginner', 'intermediate', 'advanced') DEFAULT 'beginner',
    duration_hours INT DEFAULT 0,
    price DECIMAL(10,2) DEFAULT 0.00,
    status ENUM('draft', 'published', 'archived') DEFAULT 'draft',
    ai_generated BOOLEAN DEFAULT FALSE,
    ai_accuracy DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Enrollments table
CREATE TABLE IF NOT EXISTS ai_lms_enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completion_date TIMESTAMP NULL,
    status ENUM('active', 'completed', 'dropped') DEFAULT 'active',
    progress_percentage DECIMAL(5,2) DEFAULT 0.00,
    ai_recommendation_score DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Progress tracking table
CREATE TABLE IF NOT EXISTS ai_lms_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    lesson_id INT NOT NULL,
    completion_percentage DECIMAL(5,2) DEFAULT 0.00,
    time_spent_minutes INT DEFAULT 0,
    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ai_learning_path_score DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Assessments table
CREATE TABLE IF NOT EXISTS ai_lms_assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    assessment_type ENUM('quiz', 'assignment', 'exam') DEFAULT 'quiz',
    total_questions INT DEFAULT 0,
    passing_score DECIMAL(5,2) DEFAULT 70.00,
    ai_generated BOOLEAN DEFAULT FALSE,
    ai_accuracy DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Achievements table
CREATE TABLE IF NOT EXISTS ai_lms_achievements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    achievement_type VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    points_earned INT DEFAULT 0,
    badge_icon VARCHAR(255),
    ai_generated BOOLEAN DEFAULT FALSE,
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics table
CREATE TABLE IF NOT EXISTS ai_lms_analytics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    metric_type VARCHAR(100) NOT NULL,
    metric_value DECIMAL(10,4),
    metric_data JSON,
    ai_insight TEXT,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- AI Content table
CREATE TABLE IF NOT EXISTS ai_lms_ai_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    content_type ENUM('lesson', 'quiz', 'feedback', 'recommendation') NOT NULL,
    course_id INT,
    user_id INT,
    content_data JSON,
    ai_model_used VARCHAR(100),
    accuracy_score DECIMAL(5,2) DEFAULT 0.00,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Recommendations table
CREATE TABLE IF NOT EXISTS ai_lms_recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    recommendation_type VARCHAR(100) NOT NULL,
    score DECIMAL(5,2) DEFAULT 0.00,
    reason TEXT,
    ai_model_used VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Gamification table
CREATE TABLE IF NOT EXISTS ai_lms_gamification (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    total_points INT DEFAULT 0,
    level INT DEFAULT 1,
    experience_points INT DEFAULT 0,
    badges_earned INT DEFAULT 0,
    streak_days INT DEFAULT 0,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO ai_lms_courses (title, description, instructor_id, category, difficulty_level, duration_hours, price, status, ai_generated) VALUES
('Introduction to AI', 'Learn the basics of artificial intelligence and machine learning', 1, 'Technology', 'beginner', 20, 99.99, 'published', TRUE),
('Advanced Machine Learning', 'Deep dive into ML algorithms and neural networks', 1, 'Technology', 'advanced', 40, 199.99, 'published', TRUE),
('Web Development Fundamentals', 'Build modern web applications with HTML, CSS, and JavaScript', 2, 'Programming', 'beginner', 30, 149.99, 'published', FALSE),
('Data Science Essentials', 'Master data analysis and visualization techniques', 2, 'Technology', 'intermediate', 35, 179.99, 'published', TRUE);

INSERT INTO ai_lms_achievements (user_id, achievement_type, title, description, points_earned, badge_icon) VALUES
(1, 'course_completion', 'First Course Completed', 'Completed your first course successfully', 100, 'first-course.png'),
(1, 'streak', '7-Day Streak', 'Maintained learning streak for 7 days', 50, 'streak-7.png'),
(2, 'perfect_score', 'Perfect Score', 'Achieved 100% on an assessment', 200, 'perfect-score.png');

INSERT INTO ai_lms_gamification (user_id, total_points, level, experience_points, badges_earned) VALUES
(1, 150, 2, 150, 2),
(2, 200, 3, 200, 1);

-- Create indexes for better performance
CREATE INDEX idx_courses_instructor ON ai_lms_courses(instructor_id);
CREATE INDEX idx_courses_category ON ai_lms_courses(category);
CREATE INDEX idx_enrollments_user ON ai_lms_enrollments(user_id);
CREATE INDEX idx_enrollments_course ON ai_lms_enrollments(course_id);
CREATE INDEX idx_progress_user_course ON ai_lms_progress(user_id, course_id);
CREATE INDEX idx_analytics_user ON ai_lms_analytics(user_id);
CREATE INDEX idx_recommendations_user ON ai_lms_recommendations(user_id);