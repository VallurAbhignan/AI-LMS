from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=["*"], methods=["GET", "POST", "OPTIONS"])

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'AI LMS ML Service is running',
        'version': '1.0.0'
    })

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    """Get course recommendations for a user"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)
        
        # Sample recommendations
        recommendations = [
            {
                'course_id': 1,
                'title': 'Introduction to AI',
                'score': 0.95,
                'reason': 'Based on your learning history'
            },
            {
                'course_id': 2,
                'title': 'Advanced Machine Learning',
                'score': 0.87,
                'reason': 'Matches your skill level'
            }
        ]
        
        return jsonify({
            'status': 'success',
            'recommendations': recommendations
        })
    except Exception as e:
        logger.error(f"Error in recommendations: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/analytics/user/<int:user_id>', methods=['GET'])
def get_user_analytics(user_id):
    """Get analytics for a specific user"""
    try:
        # Sample analytics data
        analytics = {
            'user_id': user_id,
            'total_courses': 5,
            'completed_courses': 3,
            'average_score': 85.5,
            'learning_streak': 7,
            'total_time_spent': 120
        }
        
        return jsonify({
            'status': 'success',
            'analytics': analytics
        })
    except Exception as e:
        logger.error(f"Error in analytics: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/predictions/performance', methods=['POST'])
def predict_performance():
    """Predict student performance"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)
        
        # Sample prediction
        prediction = {
            'user_id': user_id,
            'predicted_score': 88.5,
            'confidence': 0.85,
            'recommendations': ['Focus on practice exercises', 'Review previous lessons']
        }
        
        return jsonify({
            'status': 'success',
            'prediction': prediction
        })
    except Exception as e:
        logger.error(f"Error in prediction: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)