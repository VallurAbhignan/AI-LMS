#!/usr/bin/env python3
"""
AI-Powered Learning Management System - ML Service
Flask application providing machine learning services for the AI LMS
"""

import os
import json
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Import ML modules
from ml_models.recommendation_engine import RecommendationEngine
from ml_models.analytics_engine import AnalyticsEngine
from ml_models.prediction_engine import PredictionEngine
from ml_models.content_analyzer import ContentAnalyzer
from ai_services.database_service import DatabaseService
from ai_services.openai_service import OpenAIService

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize services
db_service = DatabaseService()
openai_service = OpenAIService()
recommendation_engine = RecommendationEngine()
analytics_engine = AnalyticsEngine()
prediction_engine = PredictionEngine()
content_analyzer = ContentAnalyzer()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    """Get personalized course recommendations for a user"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        limit = data.get('limit', 10)
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        # Get user data
        user_data = db_service.get_user_data(user_id)
        if not user_data:
            return jsonify({'error': 'User not found'}), 404
        
        # Generate recommendations
        recommendations = recommendation_engine.get_recommendations(
            user_id=user_id,
            user_data=user_data,
            limit=limit
        )
        
        return jsonify({
            'success': True,
            'recommendations': recommendations,
            'algorithm': 'collaborative_filtering',
            'confidence_score': 0.85
        })
        
    except Exception as e:
        logger.error(f"Error in recommendations: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/analytics/user/<int:user_id>', methods=['GET'])
def get_user_analytics(user_id):
    """Get comprehensive analytics for a user"""
    try:
        analytics_type = request.args.get('type', 'all')
        
        # Get user analytics
        analytics_data = analytics_engine.get_user_analytics(
            user_id=user_id,
            analytics_type=analytics_type
        )
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'analytics': analytics_data,
            'generated_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in analytics: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/predictions/performance', methods=['POST'])
def predict_performance():
    """Predict student performance and success probability"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        course_id = data.get('course_id')
        
        if not user_id or not course_id:
            return jsonify({'error': 'user_id and course_id are required'}), 400
        
        # Get prediction
        prediction = prediction_engine.predict_performance(
            user_id=user_id,
            course_id=course_id
        )
        
        return jsonify({
            'success': True,
            'prediction': prediction,
            'confidence': prediction.get('confidence', 0.85),
            'model_version': '1.0.0'
        })
        
    except Exception as e:
        logger.error(f"Error in performance prediction: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/content/analyze', methods=['POST'])
def analyze_content():
    """Analyze course content for quality and engagement"""
    try:
        data = request.get_json()
        content = data.get('content')
        content_type = data.get('content_type', 'lesson')
        
        if not content:
            return jsonify({'error': 'content is required'}), 400
        
        # Analyze content
        analysis = content_analyzer.analyze_content(
            content=content,
            content_type=content_type
        )
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'quality_score': analysis.get('quality_score', 0.0),
            'engagement_score': analysis.get('engagement_score', 0.0)
        })
        
    except Exception as e:
        logger.error(f"Error in content analysis: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/learning-path/generate', methods=['POST'])
def generate_learning_path():
    """Generate personalized learning path for a user"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        goals = data.get('goals', [])
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        # Generate learning path
        learning_path = recommendation_engine.generate_learning_path(
            user_id=user_id,
            goals=goals
        )
        
        return jsonify({
            'success': True,
            'learning_path': learning_path,
            'estimated_duration': learning_path.get('estimated_duration', 0),
            'difficulty_progression': learning_path.get('difficulty_progression', [])
        })
        
    except Exception as e:
        logger.error(f"Error in learning path generation: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/engagement/analyze', methods=['POST'])
def analyze_engagement():
    """Analyze user engagement patterns"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        time_period = data.get('time_period', '30d')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        # Analyze engagement
        engagement_data = analytics_engine.analyze_engagement(
            user_id=user_id,
            time_period=time_period
        )
        
        return jsonify({
            'success': True,
            'engagement': engagement_data,
            'engagement_score': engagement_data.get('engagement_score', 0.0),
            'recommendations': engagement_data.get('recommendations', [])
        })
        
    except Exception as e:
        logger.error(f"Error in engagement analysis: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/assessment/auto-grade', methods=['POST'])
def auto_grade_assessment():
    """Auto-grade assessment using AI"""
    try:
        data = request.get_json()
        student_answers = data.get('student_answers', [])
        correct_answers = data.get('correct_answers', [])
        assessment_type = data.get('assessment_type', 'quiz')
        
        if not student_answers or not correct_answers:
            return jsonify({'error': 'student_answers and correct_answers are required'}), 400
        
        # Auto-grade assessment
        grading_result = prediction_engine.auto_grade_assessment(
            student_answers=student_answers,
            correct_answers=correct_answers,
            assessment_type=assessment_type
        )
        
        return jsonify({
            'success': True,
            'grading_result': grading_result,
            'accuracy': grading_result.get('accuracy', 0.85),
            'feedback': grading_result.get('feedback', [])
        })
        
    except Exception as e:
        logger.error(f"Error in auto-grading: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/models/train', methods=['POST'])
def train_models():
    """Train or retrain ML models"""
    try:
        data = request.get_json()
        model_type = data.get('model_type', 'all')
        
        # Train models
        training_results = {}
        
        if model_type in ['recommendation', 'all']:
            training_results['recommendation'] = recommendation_engine.train_model()
        
        if model_type in ['prediction', 'all']:
            training_results['prediction'] = prediction_engine.train_model()
        
        if model_type in ['analytics', 'all']:
            training_results['analytics'] = analytics_engine.train_model()
        
        return jsonify({
            'success': True,
            'training_results': training_results,
            'message': 'Models trained successfully'
        })
        
    except Exception as e:
        logger.error(f"Error in model training: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/models/status', methods=['GET'])
def get_model_status():
    """Get status of ML models"""
    try:
        model_status = {
            'recommendation_engine': recommendation_engine.get_model_status(),
            'prediction_engine': prediction_engine.get_model_status(),
            'analytics_engine': analytics_engine.get_model_status(),
            'content_analyzer': content_analyzer.get_model_status()
        }
        
        return jsonify({
            'success': True,
            'model_status': model_status,
            'last_updated': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in model status: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/insights/generate', methods=['POST'])
def generate_insights():
    """Generate insights from user data"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        insight_type = data.get('insight_type', 'learning_patterns')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        # Generate insights
        insights = analytics_engine.generate_insights(
            user_id=user_id,
            insight_type=insight_type
        )
        
        return jsonify({
            'success': True,
            'insights': insights,
            'generated_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in insights generation: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/optimization/suggest', methods=['POST'])
def suggest_optimizations():
    """Suggest optimizations for learning experience"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        optimization_type = data.get('optimization_type', 'learning_path')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        # Generate optimization suggestions
        optimizations = recommendation_engine.suggest_optimizations(
            user_id=user_id,
            optimization_type=optimization_type
        )
        
        return jsonify({
            'success': True,
            'optimizations': optimizations,
            'expected_improvement': optimizations.get('expected_improvement', 0.0)
        })
        
    except Exception as e:
        logger.error(f"Error in optimization suggestions: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Run the Flask app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting AI LMS ML Service on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug) 