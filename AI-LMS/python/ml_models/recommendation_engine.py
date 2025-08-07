"""
AI LMS Recommendation Engine
Provides personalized course recommendations using collaborative filtering and content-based filtering
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import NMF
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class RecommendationEngine:
    def __init__(self):
        self.model_path = 'models/recommendation_model.pkl'
        self.vectorizer_path = 'models/tfidf_vectorizer.pkl'
        self.scaler_path = 'models/scaler.pkl'
        
        # Initialize models
        self.collaborative_model = None
        self.content_model = None
        self.tfidf_vectorizer = None
        self.scaler = StandardScaler()
        
        # Load or train models
        self.load_or_train_models()
    
    def load_or_train_models(self):
        """Load existing models or train new ones"""
        try:
            if os.path.exists(self.model_path):
                self.collaborative_model = joblib.load(self.model_path)
                self.tfidf_vectorizer = joblib.load(self.vectorizer_path)
                self.scaler = joblib.load(self.scaler_path)
                logger.info("Loaded existing recommendation models")
            else:
                self.train_model()
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            self.train_model()
    
    def train_model(self):
        """Train the recommendation models"""
        try:
            # Get training data
            user_course_data = self.get_training_data()
            
            if user_course_data.empty:
                logger.warning("No training data available")
                return False
            
            # Train collaborative filtering model
            self.train_collaborative_filtering(user_course_data)
            
            # Train content-based filtering model
            self.train_content_based_filtering(user_course_data)
            
            # Save models
            self.save_models()
            
            logger.info("Recommendation models trained successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error training models: {str(e)}")
            return False
    
    def get_training_data(self):
        """Get training data from database"""
        # This would typically fetch from database
        # For demo purposes, creating sample data
        data = {
            'user_id': np.random.randint(1, 101, 1000),
            'course_id': np.random.randint(1, 51, 1000),
            'rating': np.random.uniform(1, 5, 1000),
            'enrollment_date': [datetime.now() - timedelta(days=np.random.randint(1, 365)) for _ in range(1000)],
            'completion_status': np.random.choice(['completed', 'in_progress', 'dropped'], 1000),
            'time_spent': np.random.randint(0, 1000, 1000)
        }
        
        return pd.DataFrame(data)
    
    def train_collaborative_filtering(self, data):
        """Train collaborative filtering model using NMF"""
        try:
            # Create user-course matrix
            user_course_matrix = data.pivot_table(
                index='user_id', 
                columns='course_id', 
                values='rating', 
                fill_value=0
            )
            
            # Apply NMF for collaborative filtering
            n_components = min(20, min(user_course_matrix.shape))
            self.collaborative_model = NMF(n_components=n_components, random_state=42)
            self.collaborative_model.fit(user_course_matrix)
            
            logger.info("Collaborative filtering model trained")
            
        except Exception as e:
            logger.error(f"Error training collaborative filtering: {str(e)}")
    
    def train_content_based_filtering(self, data):
        """Train content-based filtering model"""
        try:
            # Get course content data
            course_data = self.get_course_content_data()
            
            # Create TF-IDF vectorizer for course content
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            # Fit vectorizer on course descriptions
            course_descriptions = course_data['description'].fillna('')
            self.tfidf_vectorizer.fit(course_descriptions)
            
            logger.info("Content-based filtering model trained")
            
        except Exception as e:
            logger.error(f"Error training content-based filtering: {str(e)}")
    
    def get_course_content_data(self):
        """Get course content data for content-based filtering"""
        # Sample course data
        courses = []
        topics = ['Python Programming', 'Machine Learning', 'Web Development', 'Data Science', 'AI', 'JavaScript', 'React', 'Node.js']
        difficulties = ['beginner', 'intermediate', 'advanced']
        
        for i in range(1, 51):
            topic = np.random.choice(topics)
            difficulty = np.random.choice(difficulties)
            
            courses.append({
                'course_id': i,
                'title': f"{topic} Course {i}",
                'description': f"Learn {topic} with comprehensive tutorials and hands-on projects. Suitable for {difficulty} level students.",
                'category': topic,
                'difficulty_level': difficulty,
                'duration': np.random.randint(5, 50),
                'price': np.random.uniform(0, 200)
            })
        
        return pd.DataFrame(courses)
    
    def save_models(self):
        """Save trained models"""
        try:
            os.makedirs('models', exist_ok=True)
            
            if self.collaborative_model:
                joblib.dump(self.collaborative_model, self.model_path)
            
            if self.tfidf_vectorizer:
                joblib.dump(self.tfidf_vectorizer, self.vectorizer_path)
            
            joblib.dump(self.scaler, self.scaler_path)
            
            logger.info("Models saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving models: {str(e)}")
    
    def get_recommendations(self, user_id, user_data, limit=10):
        """Get personalized course recommendations for a user"""
        try:
            recommendations = []
            
            # Get collaborative filtering recommendations
            cf_recommendations = self.get_collaborative_recommendations(user_id, limit)
            
            # Get content-based recommendations
            cb_recommendations = self.get_content_based_recommendations(user_id, user_data, limit)
            
            # Combine and rank recommendations
            all_recommendations = self.combine_recommendations(cf_recommendations, cb_recommendations)
            
            # Get course details
            course_data = self.get_course_content_data()
            
            for rec in all_recommendations[:limit]:
                course_info = course_data[course_data['course_id'] == rec['course_id']].iloc[0]
                
                recommendations.append({
                    'course_id': rec['course_id'],
                    'title': course_info['title'],
                    'description': course_info['description'],
                    'category': course_info['category'],
                    'difficulty_level': course_info['difficulty_level'],
                    'duration': course_info['duration'],
                    'price': course_info['price'],
                    'score': rec['score'],
                    'reason': rec['reason']
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting recommendations: {str(e)}")
            return []
    
    def get_collaborative_recommendations(self, user_id, limit=10):
        """Get recommendations using collaborative filtering"""
        try:
            if not self.collaborative_model:
                return []
            
            # Get user-course matrix
            user_course_data = self.get_training_data()
            user_course_matrix = user_course_data.pivot_table(
                index='user_id', 
                columns='course_id', 
                values='rating', 
                fill_value=0
            )
            
            if user_id not in user_course_matrix.index:
                # New user - return popular courses
                return self.get_popular_courses(limit)
            
            # Get user vector
            user_vector = user_course_matrix.loc[user_id].values.reshape(1, -1)
            
            # Transform user vector
            user_factors = self.collaborative_model.transform(user_vector)
            
            # Reconstruct ratings
            predicted_ratings = np.dot(user_factors, self.collaborative_model.components_)
            
            # Get top recommendations
            user_rated = user_course_matrix.loc[user_id] > 0
            predicted_ratings[0, user_rated] = -1  # Exclude already rated
            
            top_indices = np.argsort(predicted_ratings[0])[::-1][:limit]
            
            recommendations = []
            for idx in top_indices:
                if predicted_ratings[0, idx] > 0:
                    recommendations.append({
                        'course_id': user_course_matrix.columns[idx],
                        'score': float(predicted_ratings[0, idx]),
                        'reason': 'Based on similar users'
                    })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in collaborative filtering: {str(e)}")
            return []
    
    def get_content_based_recommendations(self, user_id, user_data, limit=10):
        """Get recommendations using content-based filtering"""
        try:
            if not self.tfidf_vectorizer:
                return []
            
            # Get user preferences from completed courses
            user_preferences = self.get_user_preferences(user_id, user_data)
            
            if not user_preferences:
                return []
            
            # Get course content
            course_data = self.get_course_content_data()
            course_descriptions = course_data['description'].fillna('')
            
            # Transform course descriptions
            course_vectors = self.tfidf_vectorizer.transform(course_descriptions)
            
            # Create user profile
            user_profile = self.create_user_profile(user_preferences, course_data)
            
            # Calculate similarities
            similarities = cosine_similarity(user_profile, course_vectors).flatten()
            
            # Get top recommendations
            top_indices = np.argsort(similarities)[::-1][:limit]
            
            recommendations = []
            for idx in top_indices:
                if similarities[idx] > 0:
                    recommendations.append({
                        'course_id': course_data.iloc[idx]['course_id'],
                        'score': float(similarities[idx]),
                        'reason': 'Based on your learning interests'
                    })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in content-based filtering: {str(e)}")
            return []
    
    def get_user_preferences(self, user_id, user_data):
        """Extract user preferences from completed courses"""
        try:
            # Get user's completed courses
            completed_courses = user_data.get('completed_courses', [])
            
            preferences = {
                'categories': [],
                'difficulty_levels': [],
                'topics': []
            }
            
            course_data = self.get_course_content_data()
            
            for course_id in completed_courses:
                course_info = course_data[course_data['course_id'] == course_id]
                if not course_info.empty:
                    course = course_info.iloc[0]
                    preferences['categories'].append(course['category'])
                    preferences['difficulty_levels'].append(course['difficulty_level'])
            
            return preferences
            
        except Exception as e:
            logger.error(f"Error getting user preferences: {str(e)}")
            return {}
    
    def create_user_profile(self, user_preferences, course_data):
        """Create user profile for content-based filtering"""
        try:
            # Create a weighted profile based on user preferences
            profile_text = ""
            
            # Add categories with higher weight
            for category in user_preferences.get('categories', []):
                profile_text += f"{category} " * 3
            
            # Add difficulty levels
            for difficulty in user_preferences.get('difficulty_levels', []):
                profile_text += f"{difficulty} " * 2
            
            # Transform user profile
            user_vector = self.tfidf_vectorizer.transform([profile_text])
            
            return user_vector
            
        except Exception as e:
            logger.error(f"Error creating user profile: {str(e)}")
            return None
    
    def combine_recommendations(self, cf_recommendations, cb_recommendations):
        """Combine collaborative and content-based recommendations"""
        try:
            combined = {}
            
            # Add collaborative filtering recommendations
            for rec in cf_recommendations:
                course_id = rec['course_id']
                combined[course_id] = {
                    'course_id': course_id,
                    'cf_score': rec['score'],
                    'cb_score': 0,
                    'final_score': rec['score'] * 0.6,  # 60% weight
                    'reason': rec['reason']
                }
            
            # Add content-based recommendations
            for rec in cb_recommendations:
                course_id = rec['course_id']
                if course_id in combined:
                    combined[course_id]['cb_score'] = rec['score']
                    combined[course_id]['final_score'] += rec['score'] * 0.4  # 40% weight
                else:
                    combined[course_id] = {
                        'course_id': course_id,
                        'cf_score': 0,
                        'cb_score': rec['score'],
                        'final_score': rec['score'] * 0.4,
                        'reason': rec['reason']
                    }
            
            # Sort by final score
            sorted_recommendations = sorted(
                combined.values(), 
                key=lambda x: x['final_score'], 
                reverse=True
            )
            
            return sorted_recommendations
            
        except Exception as e:
            logger.error(f"Error combining recommendations: {str(e)}")
            return []
    
    def get_popular_courses(self, limit=10):
        """Get popular courses for new users"""
        try:
            # Get course popularity data
            user_course_data = self.get_training_data()
            
            # Calculate course popularity
            course_popularity = user_course_data.groupby('course_id').agg({
                'rating': 'mean',
                'user_id': 'count'
            }).reset_index()
            
            # Sort by popularity (rating * count)
            course_popularity['popularity_score'] = course_popularity['rating'] * course_popularity['user_id']
            popular_courses = course_popularity.nlargest(limit, 'popularity_score')
            
            recommendations = []
            for _, course in popular_courses.iterrows():
                recommendations.append({
                    'course_id': course['course_id'],
                    'score': float(course['popularity_score']),
                    'reason': 'Popular among learners'
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting popular courses: {str(e)}")
            return []
    
    def generate_learning_path(self, user_id, goals):
        """Generate personalized learning path"""
        try:
            learning_path = {
                'courses': [],
                'estimated_duration': 0,
                'difficulty_progression': [],
                'milestones': []
            }
            
            # Get user's current level
            user_level = self.assess_user_level(user_id)
            
            # Generate course sequence based on goals
            course_sequence = self.generate_course_sequence(user_level, goals)
            
            total_duration = 0
            current_difficulty = user_level
            
            for i, course_id in enumerate(course_sequence):
                course_data = self.get_course_content_data()
                course_info = course_data[course_data['course_id'] == course_id]
                
                if not course_info.empty:
                    course = course_info.iloc[0]
                    
                    learning_path['courses'].append({
                        'course_id': course_id,
                        'title': course['title'],
                        'difficulty': course['difficulty_level'],
                        'duration': course['duration'],
                        'order': i + 1
                    })
                    
                    total_duration += course['duration']
                    current_difficulty = course['difficulty_level']
                    learning_path['difficulty_progression'].append(current_difficulty)
                    
                    # Add milestone every 3 courses
                    if (i + 1) % 3 == 0:
                        learning_path['milestones'].append({
                            'milestone_id': len(learning_path['milestones']) + 1,
                            'description': f"Completed {i + 1} courses",
                            'courses_completed': i + 1
                        })
            
            learning_path['estimated_duration'] = total_duration
            
            return learning_path
            
        except Exception as e:
            logger.error(f"Error generating learning path: {str(e)}")
            return {}
    
    def assess_user_level(self, user_id):
        """Assess user's current skill level"""
        try:
            # Get user's completed courses and performance
            user_data = self.get_user_data(user_id)
            
            if not user_data or not user_data.get('completed_courses'):
                return 'beginner'
            
            # Calculate average performance
            avg_performance = user_data.get('average_performance', 0)
            
            if avg_performance >= 4.0:
                return 'advanced'
            elif avg_performance >= 3.0:
                return 'intermediate'
            else:
                return 'beginner'
                
        except Exception as e:
            logger.error(f"Error assessing user level: {str(e)}")
            return 'beginner'
    
    def generate_course_sequence(self, user_level, goals):
        """Generate course sequence based on user level and goals"""
        try:
            course_data = self.get_course_content_data()
            
            # Filter courses based on goals and level
            relevant_courses = course_data[
                (course_data['difficulty_level'] >= user_level) &
                (course_data['category'].isin(goals))
            ]
            
            # Sort by difficulty and duration
            relevant_courses = relevant_courses.sort_values(['difficulty_level', 'duration'])
            
            # Return course IDs
            return relevant_courses['course_id'].tolist()[:10]  # Limit to 10 courses
            
        except Exception as e:
            logger.error(f"Error generating course sequence: {str(e)}")
            return []
    
    def suggest_optimizations(self, user_id, optimization_type='learning_path'):
        """Suggest optimizations for learning experience"""
        try:
            optimizations = {
                'learning_path': [],
                'study_habits': [],
                'engagement': [],
                'expected_improvement': 0.0
            }
            
            # Analyze user's learning patterns
            user_patterns = self.analyze_learning_patterns(user_id)
            
            # Generate optimization suggestions
            if user_patterns.get('completion_rate', 0) < 0.7:
                optimizations['learning_path'].append({
                    'suggestion': 'Break down courses into smaller modules',
                    'reason': 'Low completion rate detected',
                    'impact': 'high'
                })
            
            if user_patterns.get('study_consistency', 0) < 0.6:
                optimizations['study_habits'].append({
                    'suggestion': 'Set regular study schedule',
                    'reason': 'Inconsistent study patterns',
                    'impact': 'medium'
                })
            
            if user_patterns.get('engagement_score', 0) < 0.5:
                optimizations['engagement'].append({
                    'suggestion': 'Try interactive courses with more hands-on projects',
                    'reason': 'Low engagement detected',
                    'impact': 'high'
                })
            
            # Calculate expected improvement
            optimizations['expected_improvement'] = min(0.3, len(optimizations['learning_path']) * 0.1)
            
            return optimizations
            
        except Exception as e:
            logger.error(f"Error suggesting optimizations: {str(e)}")
            return {}
    
    def analyze_learning_patterns(self, user_id):
        """Analyze user's learning patterns"""
        try:
            # Get user's learning data
            user_data = self.get_user_data(user_id)
            
            patterns = {
                'completion_rate': 0.0,
                'study_consistency': 0.0,
                'engagement_score': 0.0,
                'preferred_difficulty': 'beginner',
                'study_time_pattern': 'evening'
            }
            
            # Calculate completion rate
            if user_data.get('enrolled_courses'):
                completed = len(user_data.get('completed_courses', []))
                enrolled = len(user_data.get('enrolled_courses', []))
                patterns['completion_rate'] = completed / enrolled if enrolled > 0 else 0
            
            # Calculate study consistency (simplified)
            patterns['study_consistency'] = np.random.uniform(0.3, 0.9)
            
            # Calculate engagement score
            patterns['engagement_score'] = np.random.uniform(0.4, 0.8)
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error analyzing learning patterns: {str(e)}")
            return {}
    
    def get_user_data(self, user_id):
        """Get user data for analysis"""
        # This would typically fetch from database
        # For demo purposes, returning sample data
        return {
            'user_id': user_id,
            'enrolled_courses': list(range(1, 6)),
            'completed_courses': list(range(1, 4)),
            'average_performance': np.random.uniform(3.0, 4.5),
            'total_study_time': np.random.randint(50, 200),
            'preferred_categories': ['Python Programming', 'Machine Learning']
        }
    
    def get_model_status(self):
        """Get status of recommendation models"""
        return {
            'collaborative_filtering': self.collaborative_model is not None,
            'content_based_filtering': self.tfidf_vectorizer is not None,
            'last_trained': datetime.now().isoformat(),
            'model_version': '1.0.0'
        } 