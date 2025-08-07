"""
Prediction Engine for AI LMS
Handles student performance predictions and learning outcome forecasting
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report
import joblib
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class PredictionEngine:
    """Prediction engine for student performance and learning outcomes"""
    
    def __init__(self):
        """Initialize prediction engine"""
        self.logger = logging.getLogger(__name__)
        self.models = {}
        self.scalers = {}
        self.label_encoders = {}
        self.model_path = 'models/'
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize prediction models"""
        try:
            # Performance prediction model
            self.models['performance'] = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            
            # Dropout prediction model
            self.models['dropout'] = LogisticRegression(
                random_state=42,
                max_iter=1000
            )
            
            # Completion time prediction model
            self.models['completion_time'] = GradientBoostingRegressor(
                n_estimators=100,
                max_depth=6,
                random_state=42
            )
            
            # Success probability model
            self.models['success_probability'] = RandomForestRegressor(
                n_estimators=100,
                max_depth=8,
                random_state=42
            )
            
            # Initialize scalers
            self.scalers['performance'] = StandardScaler()
            self.scalers['dropout'] = StandardScaler()
            self.scalers['completion_time'] = StandardScaler()
            self.scalers['success_probability'] = StandardScaler()
            
            # Initialize label encoders
            self.label_encoders['difficulty_level'] = LabelEncoder()
            self.label_encoders['category'] = LabelEncoder()
            self.label_encoders['skill_level'] = LabelEncoder()
            
            self.logger.info("Prediction models initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing prediction models: {str(e)}")
    
    def prepare_features(self, user_data: Dict[str, Any], course_data: Dict[str, Any], 
                        progress_data: List[Dict[str, Any]], assessment_data: List[Dict[str, Any]]) -> np.ndarray:
        """Prepare features for prediction models"""
        try:
            features = []
            
            # User features
            features.extend([
                user_data.get('total_courses_enrolled', 0),
                user_data.get('total_courses_completed', 0),
                user_data.get('total_points_earned', 0),
                user_data.get('current_streak', 0),
                user_data.get('avg_progress', 0),
                user_data.get('avg_score', 0),
                user_data.get('total_time_spent', 0)
            ])
            
            # Course features
            features.extend([
                course_data.get('duration_hours', 0),
                course_data.get('price', 0),
                course_data.get('total_enrollments', 0),
                course_data.get('avg_progress', 0),
                course_data.get('avg_score', 0)
            ])
            
            # Progress features
            if progress_data:
                latest_progress = progress_data[0]
                features.extend([
                    latest_progress.get('progress_percentage', 0),
                    latest_progress.get('time_spent_minutes', 0),
                    len(progress_data)  # Number of progress entries
                ])
            else:
                features.extend([0, 0, 0])
            
            # Assessment features
            if assessment_data:
                features.extend([
                    len(assessment_data),
                    np.mean([a.get('score_percentage', 0) for a in assessment_data]),
                    np.max([a.get('score_percentage', 0) for a in assessment_data]),
                    np.min([a.get('score_percentage', 0) for a in assessment_data])
                ])
            else:
                features.extend([0, 0, 0, 0])
            
            # Categorical features (encoded)
            difficulty_level = course_data.get('difficulty_level', 'beginner')
            category = course_data.get('category', 'general')
            skill_level = user_data.get('skill_level', 'beginner')
            
            features.extend([
                self._encode_categorical('difficulty_level', difficulty_level),
                self._encode_categorical('category', category),
                self._encode_categorical('skill_level', skill_level)
            ])
            
            return np.array(features).reshape(1, -1)
            
        except Exception as e:
            self.logger.error(f"Error preparing features: {str(e)}")
            return np.zeros((1, 20))  # Default feature vector
    
    def predict_performance(self, user_data: Dict[str, Any], course_data: Dict[str, Any],
                          progress_data: List[Dict[str, Any]], assessment_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Predict student performance in a course"""
        try:
            features = self.prepare_features(user_data, course_data, progress_data, assessment_data)
            
            # Use sample data for demonstration
            if not self._is_model_trained('performance'):
                return self._get_sample_performance_prediction(user_data, course_data)
            
            # Scale features
            features_scaled = self.scalers['performance'].transform(features)
            
            # Make prediction
            predicted_score = self.models['performance'].predict(features_scaled)[0]
            
            # Ensure prediction is within reasonable bounds
            predicted_score = max(0, min(100, predicted_score))
            
            # Calculate confidence based on model uncertainty
            confidence = self._calculate_confidence(features_scaled, 'performance')
            
            return {
                'predicted_score': round(predicted_score, 2),
                'confidence': round(confidence, 2),
                'model_used': 'RandomForest',
                'features_used': len(features[0]),
                'prediction_timestamp': datetime.now().isoformat(),
                'interpretation': self._interpret_performance_prediction(predicted_score, confidence)
            }
            
        except Exception as e:
            self.logger.error(f"Error predicting performance: {str(e)}")
            return self._get_sample_performance_prediction(user_data, course_data)
    
    def predict_dropout_risk(self, user_data: Dict[str, Any], course_data: Dict[str, Any],
                           progress_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Predict dropout risk for a student"""
        try:
            features = self.prepare_features(user_data, course_data, progress_data, [])
            
            # Use sample data for demonstration
            if not self._is_model_trained('dropout'):
                return self._get_sample_dropout_prediction(user_data, course_data)
            
            # Scale features
            features_scaled = self.scalers['dropout'].transform(features)
            
            # Make prediction
            dropout_probability = self.models['dropout'].predict_proba(features_scaled)[0][1]
            
            # Determine risk level
            risk_level = self._determine_risk_level(dropout_probability)
            
            return {
                'dropout_probability': round(dropout_probability, 3),
                'risk_level': risk_level,
                'confidence': round(0.85, 2),  # Sample confidence
                'model_used': 'LogisticRegression',
                'prediction_timestamp': datetime.now().isoformat(),
                'recommendations': self._get_dropout_recommendations(risk_level)
            }
            
        except Exception as e:
            self.logger.error(f"Error predicting dropout risk: {str(e)}")
            return self._get_sample_dropout_prediction(user_data, course_data)
    
    def predict_completion_time(self, user_data: Dict[str, Any], course_data: Dict[str, Any],
                              progress_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Predict course completion time"""
        try:
            features = self.prepare_features(user_data, course_data, progress_data, [])
            
            # Use sample data for demonstration
            if not self._is_model_trained('completion_time'):
                return self._get_sample_completion_prediction(user_data, course_data)
            
            # Scale features
            features_scaled = self.scalers['completion_time'].transform(features)
            
            # Make prediction
            predicted_hours = self.models['completion_time'].predict(features_scaled)[0]
            
            # Convert to days
            predicted_days = max(1, predicted_hours / 2)  # Assuming 2 hours per day
            
            return {
                'predicted_hours': round(predicted_hours, 1),
                'predicted_days': round(predicted_days, 1),
                'confidence': round(0.80, 2),
                'model_used': 'GradientBoosting',
                'prediction_timestamp': datetime.now().isoformat(),
                'interpretation': self._interpret_completion_prediction(predicted_days)
            }
            
        except Exception as e:
            self.logger.error(f"Error predicting completion time: {str(e)}")
            return self._get_sample_completion_prediction(user_data, course_data)
    
    def predict_success_probability(self, user_data: Dict[str, Any], course_data: Dict[str, Any],
                                  progress_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Predict overall success probability"""
        try:
            features = self.prepare_features(user_data, course_data, progress_data, [])
            
            # Use sample data for demonstration
            if not self._is_model_trained('success_probability'):
                return self._get_sample_success_prediction(user_data, course_data)
            
            # Scale features
            features_scaled = self.scalers['success_probability'].transform(features)
            
            # Make prediction
            success_probability = self.models['success_probability'].predict(features_scaled)[0]
            
            # Ensure probability is between 0 and 1
            success_probability = max(0, min(1, success_probability))
            
            return {
                'success_probability': round(success_probability, 3),
                'success_percentage': round(success_probability * 100, 1),
                'confidence': round(0.82, 2),
                'model_used': 'RandomForest',
                'prediction_timestamp': datetime.now().isoformat(),
                'interpretation': self._interpret_success_prediction(success_probability)
            }
            
        except Exception as e:
            self.logger.error(f"Error predicting success probability: {str(e)}")
            return self._get_sample_success_prediction(user_data, course_data)
    
    def train_models(self, training_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Train prediction models with historical data"""
        try:
            if not training_data:
                return {'status': 'error', 'message': 'No training data provided'}
            
            # Prepare training data
            X_train, y_performance, y_dropout, y_completion, y_success = self._prepare_training_data(training_data)
            
            # Train performance model
            self.models['performance'].fit(X_train, y_performance)
            self.scalers['performance'].fit(X_train)
            
            # Train dropout model
            self.models['dropout'].fit(X_train, y_dropout)
            self.scalers['dropout'].fit(X_train)
            
            # Train completion time model
            self.models['completion_time'].fit(X_train, y_completion)
            self.scalers['completion_time'].fit(X_train)
            
            # Train success probability model
            self.models['success_probability'].fit(X_train, y_success)
            self.scalers['success_probability'].fit(X_train)
            
            # Save models
            self._save_models()
            
            return {
                'status': 'success',
                'message': 'Models trained successfully',
                'models_trained': list(self.models.keys()),
                'training_samples': len(training_data)
            }
            
        except Exception as e:
            self.logger.error(f"Error training models: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _prepare_training_data(self, training_data: List[Dict[str, Any]]) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Prepare training data for models"""
        X = []
        y_performance = []
        y_dropout = []
        y_completion = []
        y_success = []
        
        for record in training_data:
            # Extract features
            features = self.prepare_features(
                record.get('user_data', {}),
                record.get('course_data', {}),
                record.get('progress_data', []),
                record.get('assessment_data', [])
            )
            X.append(features[0])
            
            # Extract targets
            y_performance.append(record.get('final_score', 75))
            y_dropout.append(1 if record.get('dropped_out', False) else 0)
            y_completion.append(record.get('completion_hours', 20))
            y_success.append(1 if record.get('final_score', 75) >= 70 else 0)
        
        return np.array(X), np.array(y_performance), np.array(y_dropout), np.array(y_completion), np.array(y_success)
    
    def _encode_categorical(self, feature_name: str, value: str) -> int:
        """Encode categorical features"""
        try:
            if feature_name not in self.label_encoders:
                self.label_encoders[feature_name] = LabelEncoder()
                # Fit with common values
                common_values = ['beginner', 'intermediate', 'advanced', 'general', 'technology', 'programming']
                self.label_encoders[feature_name].fit(common_values)
            
            return self.label_encoders[feature_name].transform([value])[0]
        except:
            return 0  # Default encoding
    
    def _calculate_confidence(self, features: np.ndarray, model_name: str) -> float:
        """Calculate prediction confidence"""
        # Simple confidence calculation based on feature variance
        feature_variance = np.var(features)
        confidence = max(0.5, min(0.95, 1 - feature_variance * 0.1))
        return confidence
    
    def _determine_risk_level(self, probability: float) -> str:
        """Determine risk level based on probability"""
        if probability < 0.2:
            return 'low'
        elif probability < 0.5:
            return 'medium'
        else:
            return 'high'
    
    def _interpret_performance_prediction(self, score: float, confidence: float) -> str:
        """Interpret performance prediction"""
        if score >= 90:
            return f"Excellent performance expected ({score}%) with {confidence}% confidence"
        elif score >= 80:
            return f"Good performance expected ({score}%) with {confidence}% confidence"
        elif score >= 70:
            return f"Average performance expected ({score}%) with {confidence}% confidence"
        else:
            return f"Below average performance expected ({score}%) with {confidence}% confidence"
    
    def _interpret_completion_prediction(self, days: float) -> str:
        """Interpret completion time prediction"""
        if days <= 7:
            return f"Fast completion expected in {days} days"
        elif days <= 14:
            return f"Normal completion expected in {days} days"
        else:
            return f"Extended completion expected in {days} days"
    
    def _interpret_success_prediction(self, probability: float) -> str:
        """Interpret success probability prediction"""
        percentage = probability * 100
        if percentage >= 80:
            return f"High success probability ({percentage}%)"
        elif percentage >= 60:
            return f"Moderate success probability ({percentage}%)"
        else:
            return f"Low success probability ({percentage}%)"
    
    def _get_dropout_recommendations(self, risk_level: str) -> List[str]:
        """Get recommendations based on dropout risk"""
        recommendations = {
            'low': [
                "Continue with current learning pace",
                "Maintain regular study schedule",
                "Engage with course materials actively"
            ],
            'medium': [
                "Increase study frequency",
                "Seek help from instructors",
                "Join study groups",
                "Set specific learning goals"
            ],
            'high': [
                "Consider course difficulty level",
                "Seek additional support resources",
                "Review learning objectives",
                "Consider alternative learning paths"
            ]
        }
        return recommendations.get(risk_level, [])
    
    def _is_model_trained(self, model_name: str) -> bool:
        """Check if model is trained"""
        return hasattr(self.models[model_name], 'feature_importances_') or hasattr(self.models[model_name], 'coef_')
    
    def _save_models(self):
        """Save trained models"""
        try:
            import os
            os.makedirs(self.model_path, exist_ok=True)
            
            for name, model in self.models.items():
                joblib.dump(model, f"{self.model_path}/{name}_model.pkl")
            
            for name, scaler in self.scalers.items():
                joblib.dump(scaler, f"{self.model_path}/{name}_scaler.pkl")
            
            for name, encoder in self.label_encoders.items():
                joblib.dump(encoder, f"{self.model_path}/{name}_encoder.pkl")
                
        except Exception as e:
            self.logger.error(f"Error saving models: {str(e)}")
    
    # Sample prediction methods for demonstration
    def _get_sample_performance_prediction(self, user_data: Dict[str, Any], course_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get sample performance prediction"""
        base_score = 75
        skill_bonus = {'beginner': 0, 'intermediate': 5, 'advanced': 10}
        difficulty_penalty = {'beginner': 0, 'intermediate': -5, 'advanced': -10}
        
        skill_level = user_data.get('skill_level', 'beginner')
        difficulty = course_data.get('difficulty_level', 'beginner')
        
        predicted_score = base_score + skill_bonus.get(skill_level, 0) + difficulty_penalty.get(difficulty, 0)
        predicted_score = max(0, min(100, predicted_score))
        
        return {
            'predicted_score': round(predicted_score, 2),
            'confidence': 0.75,
            'model_used': 'Sample',
            'features_used': 20,
            'prediction_timestamp': datetime.now().isoformat(),
            'interpretation': self._interpret_performance_prediction(predicted_score, 0.75)
        }
    
    def _get_sample_dropout_prediction(self, user_data: Dict[str, Any], course_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get sample dropout prediction"""
        base_risk = 0.3
        skill_risk = {'beginner': 0.1, 'intermediate': 0.05, 'advanced': 0.02}
        difficulty_risk = {'beginner': 0.05, 'intermediate': 0.1, 'advanced': 0.2}
        
        skill_level = user_data.get('skill_level', 'beginner')
        difficulty = course_data.get('difficulty_level', 'beginner')
        
        dropout_probability = base_risk + skill_risk.get(skill_level, 0.1) + difficulty_risk.get(difficulty, 0.05)
        risk_level = self._determine_risk_level(dropout_probability)
        
        return {
            'dropout_probability': round(dropout_probability, 3),
            'risk_level': risk_level,
            'confidence': 0.85,
            'model_used': 'Sample',
            'prediction_timestamp': datetime.now().isoformat(),
            'recommendations': self._get_dropout_recommendations(risk_level)
        }
    
    def _get_sample_completion_prediction(self, user_data: Dict[str, Any], course_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get sample completion time prediction"""
        base_hours = course_data.get('duration_hours', 20)
        skill_multiplier = {'beginner': 1.2, 'intermediate': 1.0, 'advanced': 0.8}
        
        skill_level = user_data.get('skill_level', 'beginner')
        predicted_hours = base_hours * skill_multiplier.get(skill_level, 1.0)
        predicted_days = max(1, predicted_hours / 2)
        
        return {
            'predicted_hours': round(predicted_hours, 1),
            'predicted_days': round(predicted_days, 1),
            'confidence': 0.80,
            'model_used': 'Sample',
            'prediction_timestamp': datetime.now().isoformat(),
            'interpretation': self._interpret_completion_prediction(predicted_days)
        }
    
    def _get_sample_success_prediction(self, user_data: Dict[str, Any], course_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get sample success probability prediction"""
        base_probability = 0.7
        skill_bonus = {'beginner': -0.1, 'intermediate': 0.05, 'advanced': 0.15}
        difficulty_penalty = {'beginner': 0.05, 'intermediate': -0.05, 'advanced': -0.15}
        
        skill_level = user_data.get('skill_level', 'beginner')
        difficulty = course_data.get('difficulty_level', 'beginner')
        
        success_probability = base_probability + skill_bonus.get(skill_level, -0.1) + difficulty_penalty.get(difficulty, 0.05)
        success_probability = max(0, min(1, success_probability))
        
        return {
            'success_probability': round(success_probability, 3),
            'success_percentage': round(success_probability * 100, 1),
            'confidence': 0.82,
            'model_used': 'Sample',
            'prediction_timestamp': datetime.now().isoformat(),
            'interpretation': self._interpret_success_prediction(success_probability)
        } 