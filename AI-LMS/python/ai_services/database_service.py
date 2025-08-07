"""
Database Service for AI LMS
Handles all database operations for the Python ML service
"""

import os
import pymysql
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

class DatabaseService:
    """Database service for AI LMS operations"""
    
    def __init__(self):
        """Initialize database connection"""
        self.logger = logging.getLogger(__name__)
        self.connection = None
        self.engine = None
        self.Session = None
        self._connect()
    
    def _connect(self):
        """Establish database connection"""
        try:
            # Get database configuration from environment
            db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'user': os.getenv('DB_USER', 'root'),
                'password': os.getenv('DB_PASSWORD', ''),
                'database': os.getenv('DB_NAME', 'ai_lms_db'),
                'charset': 'utf8mb4',
                'autocommit': True
            }
            
            # Create connection
            self.connection = pymysql.connect(**db_config)
            
            # Create SQLAlchemy engine for advanced operations
            connection_string = f"mysql+pymysql://{db_config['user']}:{db_config['password']}@{db_config['host']}/{db_config['database']}"
            self.engine = create_engine(connection_string)
            self.Session = sessionmaker(bind=self.engine)
            
            self.logger.info("Database connection established successfully")
            
        except Exception as e:
            self.logger.error(f"Database connection failed: {str(e)}")
            raise
    
    def get_user_data(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user data for ML processing"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # Get user basic info
                cursor.execute("""
                    SELECT u.ID, u.user_login, u.user_email, u.display_name,
                           u.created, u.user_registered
                    FROM wp_users u
                    WHERE u.ID = %s
                """, (user_id,))
                user_data = cursor.fetchone()
                
                if not user_data:
                    return None
                
                # Get user preferences and learning data
                cursor.execute("""
                    SELECT role, preferences, learning_goals, skill_level,
                           total_courses_enrolled, total_courses_completed,
                           total_points_earned, current_streak
                    FROM wp_ai_lms_users
                    WHERE user_id = %s
                """, (user_id,))
                lms_data = cursor.fetchone()
                
                if lms_data:
                    user_data.update(lms_data)
                
                return user_data
                
        except Exception as e:
            self.logger.error(f"Error getting user data: {str(e)}")
            return None
    
    def get_user_enrollments(self, user_id: int) -> List[Dict[str, Any]]:
        """Get user course enrollments"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT e.*, c.title, c.description, c.category, c.difficulty_level,
                           c.duration_hours, c.price, c.instructor_id
                    FROM wp_ai_lms_enrollments e
                    JOIN wp_ai_lms_courses c ON e.course_id = c.id
                    WHERE e.user_id = %s
                    ORDER BY e.enrolled_at DESC
                """, (user_id,))
                return cursor.fetchall()
                
        except Exception as e:
            self.logger.error(f"Error getting user enrollments: {str(e)}")
            return []
    
    def get_user_progress(self, user_id: int) -> List[Dict[str, Any]]:
        """Get user learning progress"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT p.*, c.title as course_title, c.category
                    FROM wp_ai_lms_progress p
                    JOIN wp_ai_lms_courses c ON p.course_id = c.id
                    WHERE p.user_id = %s
                    ORDER BY p.updated_at DESC
                """, (user_id,))
                return cursor.fetchall()
                
        except Exception as e:
            self.logger.error(f"Error getting user progress: {str(e)}")
            return []
    
    def get_user_assessments(self, user_id: int) -> List[Dict[str, Any]]:
        """Get user assessment results"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT a.*, c.title as course_title
                    FROM wp_ai_lms_assessments a
                    JOIN wp_ai_lms_courses c ON a.course_id = c.id
                    WHERE a.user_id = %s
                    ORDER BY a.submitted_at DESC
                """, (user_id,))
                return cursor.fetchall()
                
        except Exception as e:
            self.logger.error(f"Error getting user assessments: {str(e)}")
            return []
    
    def get_user_analytics(self, user_id: int) -> Dict[str, Any]:
        """Get comprehensive user analytics"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # Get engagement metrics
                cursor.execute("""
                    SELECT 
                        COUNT(DISTINCT course_id) as total_courses_enrolled,
                        COUNT(DISTINCT CASE WHEN progress_percentage >= 100 THEN course_id END) as completed_courses,
                        AVG(progress_percentage) as avg_progress,
                        SUM(time_spent_minutes) as total_time_spent,
                        MAX(updated_at) as last_activity
                    FROM wp_ai_lms_progress
                    WHERE user_id = %s
                """, (user_id,))
                engagement = cursor.fetchone()
                
                # Get assessment performance
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_assessments,
                        AVG(score_percentage) as avg_score,
                        MAX(score_percentage) as best_score,
                        MIN(score_percentage) as worst_score
                    FROM wp_ai_lms_assessments
                    WHERE user_id = %s
                """, (user_id,))
                assessments = cursor.fetchone()
                
                # Get achievements
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_achievements,
                        SUM(points) as total_points,
                        MAX(earned_at) as latest_achievement
                    FROM wp_ai_lms_achievements
                    WHERE user_id = %s
                """, (user_id,))
                achievements = cursor.fetchone()
                
                return {
                    'engagement': engagement or {},
                    'assessments': assessments or {},
                    'achievements': achievements or {}
                }
                
        except Exception as e:
            self.logger.error(f"Error getting user analytics: {str(e)}")
            return {}
    
    def get_course_data(self, course_id: int) -> Optional[Dict[str, Any]]:
        """Get course data for ML processing"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT c.*, 
                           COUNT(DISTINCT e.user_id) as total_enrollments,
                           AVG(p.progress_percentage) as avg_progress,
                           COUNT(DISTINCT a.user_id) as total_assessments,
                           AVG(a.score_percentage) as avg_score
                    FROM wp_ai_lms_courses c
                    LEFT JOIN wp_ai_lms_enrollments e ON c.id = e.course_id
                    LEFT JOIN wp_ai_lms_progress p ON c.id = p.course_id
                    LEFT JOIN wp_ai_lms_assessments a ON c.id = a.course_id
                    WHERE c.id = %s
                    GROUP BY c.id
                """, (course_id,))
                return cursor.fetchone()
                
        except Exception as e:
            self.logger.error(f"Error getting course data: {str(e)}")
            return None
    
    def get_all_courses(self) -> List[Dict[str, Any]]:
        """Get all courses for recommendation engine"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT c.*, 
                           COUNT(DISTINCT e.user_id) as total_enrollments,
                           AVG(p.progress_percentage) as avg_progress,
                           COUNT(DISTINCT a.user_id) as total_assessments,
                           AVG(a.score_percentage) as avg_score
                    FROM wp_ai_lms_courses c
                    LEFT JOIN wp_ai_lms_enrollments e ON c.id = e.course_id
                    LEFT JOIN wp_ai_lms_progress p ON c.id = p.course_id
                    LEFT JOIN wp_ai_lms_assessments a ON c.id = a.course_id
                    WHERE c.status = 'published'
                    GROUP BY c.id
                    ORDER BY c.created_at DESC
                """)
                return cursor.fetchall()
                
        except Exception as e:
            self.logger.error(f"Error getting all courses: {str(e)}")
            return []
    
    def get_user_recommendations(self, user_id: int) -> List[Dict[str, Any]]:
        """Get existing recommendations for user"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT r.*, c.title, c.description, c.category, c.difficulty_level
                    FROM wp_ai_lms_recommendations r
                    JOIN wp_ai_lms_courses c ON r.course_id = c.id
                    WHERE r.user_id = %s
                    ORDER BY r.recommendation_score DESC
                """, (user_id,))
                return cursor.fetchall()
                
        except Exception as e:
            self.logger.error(f"Error getting user recommendations: {str(e)}")
            return []
    
    def save_recommendations(self, user_id: int, recommendations: List[Dict[str, Any]]) -> bool:
        """Save new recommendations for user"""
        try:
            with self.connection.cursor() as cursor:
                # Clear existing recommendations
                cursor.execute("DELETE FROM wp_ai_lms_recommendations WHERE user_id = %s", (user_id,))
                
                # Insert new recommendations
                for rec in recommendations:
                    cursor.execute("""
                        INSERT INTO wp_ai_lms_recommendations 
                        (user_id, course_id, recommendation_score, algorithm_used, created_at)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        user_id,
                        rec['course_id'],
                        rec['score'],
                        rec.get('algorithm', 'collaborative_filtering'),
                        datetime.now()
                    ))
                
                self.connection.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Error saving recommendations: {str(e)}")
            return False
    
    def save_analytics(self, user_id: int, analytics_data: Dict[str, Any]) -> bool:
        """Save analytics data for user"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO wp_ai_lms_analytics 
                    (user_id, analytics_type, data, created_at)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    data = VALUES(data),
                    updated_at = NOW()
                """, (
                    user_id,
                    analytics_data.get('type', 'general'),
                    json.dumps(analytics_data),
                    datetime.now()
                ))
                
                self.connection.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Error saving analytics: {str(e)}")
            return False
    
    def get_learning_patterns(self, user_id: int) -> Dict[str, Any]:
        """Get user learning patterns for ML analysis"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # Get time-based learning patterns
                cursor.execute("""
                    SELECT 
                        HOUR(updated_at) as hour_of_day,
                        DAYOFWEEK(updated_at) as day_of_week,
                        AVG(progress_percentage) as avg_progress,
                        COUNT(*) as activity_count
                    FROM wp_ai_lms_progress
                    WHERE user_id = %s
                    GROUP BY HOUR(updated_at), DAYOFWEEK(updated_at)
                    ORDER BY activity_count DESC
                """, (user_id,))
                time_patterns = cursor.fetchall()
                
                # Get category preferences
                cursor.execute("""
                    SELECT 
                        c.category,
                        COUNT(*) as enrollment_count,
                        AVG(p.progress_percentage) as avg_progress,
                        AVG(a.score_percentage) as avg_score
                    FROM wp_ai_lms_enrollments e
                    JOIN wp_ai_lms_courses c ON e.course_id = c.id
                    LEFT JOIN wp_ai_lms_progress p ON e.course_id = p.course_id AND e.user_id = p.user_id
                    LEFT JOIN wp_ai_lms_assessments a ON e.course_id = a.course_id AND e.user_id = a.user_id
                    WHERE e.user_id = %s
                    GROUP BY c.category
                    ORDER BY enrollment_count DESC
                """, (user_id,))
                category_patterns = cursor.fetchall()
                
                return {
                    'time_patterns': time_patterns,
                    'category_patterns': category_patterns
                }
                
        except Exception as e:
            self.logger.error(f"Error getting learning patterns: {str(e)}")
            return {}
    
    def update_user_ml_profile(self, user_id: int, profile_data: Dict[str, Any]) -> bool:
        """Update user ML profile with new insights"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE wp_ai_lms_users
                    SET 
                        ml_profile = %s,
                        last_ml_update = %s
                    WHERE user_id = %s
                """, (
                    json.dumps(profile_data),
                    datetime.now(),
                    user_id
                ))
                
                self.connection.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Error updating user ML profile: {str(e)}")
            return False
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system-wide statistics for ML models"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # User statistics
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_users,
                        COUNT(CASE WHEN role = 'student' THEN 1 END) as total_students,
                        COUNT(CASE WHEN role = 'instructor' THEN 1 END) as total_instructors
                    FROM wp_ai_lms_users
                """)
                user_stats = cursor.fetchone()
                
                # Course statistics
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_courses,
                        COUNT(CASE WHEN status = 'published' THEN 1 END) as published_courses,
                        AVG(duration_hours) as avg_course_duration,
                        AVG(price) as avg_course_price
                    FROM wp_ai_lms_courses
                """)
                course_stats = cursor.fetchone()
                
                # Engagement statistics
                cursor.execute("""
                    SELECT 
                        COUNT(DISTINCT user_id) as active_users,
                        AVG(progress_percentage) as avg_progress,
                        SUM(time_spent_minutes) as total_time_spent
                    FROM wp_ai_lms_progress
                    WHERE updated_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                """)
                engagement_stats = cursor.fetchone()
                
                return {
                    'users': user_stats or {},
                    'courses': course_stats or {},
                    'engagement': engagement_stats or {}
                }
                
        except Exception as e:
            self.logger.error(f"Error getting system stats: {str(e)}")
            return {}
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
        if self.engine:
            self.engine.dispose()
        self.logger.info("Database connection closed")
    
    def __del__(self):
        """Destructor to ensure connection is closed"""
        self.close() 