"""
OpenAI Service for AI LMS
Handles all interactions with OpenAI API for content generation and AI features
"""

import os
import openai
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

class OpenAIService:
    """OpenAI service for AI LMS operations"""
    
    def __init__(self):
        """Initialize OpenAI service"""
        self.logger = logging.getLogger(__name__)
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.api_url = os.getenv('OPENAI_API_URL', 'https://api.openai.com/v1')
        
        if not self.api_key:
            self.logger.warning("OpenAI API key not found in environment variables")
        
        # Configure OpenAI client
        openai.api_key = self.api_key
        openai.api_base = self.api_url
        
        # Define model configurations
        self.models = {
            'gpt-4': 'gpt-4',
            'gpt-3.5-turbo': 'gpt-3.5-turbo',
            'text-davinci-003': 'text-davinci-003'
        }
        
        # Content generation templates
        self.templates = {
            'course_content': {
                'system': "You are an expert educational content creator. Create engaging, informative, and well-structured course content.",
                'user_template': "Create {content_type} for a course about '{topic}' at {difficulty_level} level. Include: {requirements}"
            },
            'assessment': {
                'system': "You are an expert assessment creator. Generate high-quality, diverse assessment questions.",
                'user_template': "Create {question_type} questions for '{topic}' at {difficulty_level} level. Include {num_questions} questions with answers."
            },
            'feedback': {
                'system': "You are an expert educational mentor. Provide personalized, constructive feedback.",
                'user_template': "Provide personalized feedback for a student with {performance_data} in {course_topic}."
            },
            'tutoring': {
                'system': "You are an expert tutor. Help students understand concepts clearly and provide step-by-step guidance.",
                'user_template': "Help a student understand '{concept}' in {subject}. Student level: {student_level}. Question: {question}"
            }
        }
    
    def generate_course_content(self, topic: str, content_type: str, difficulty_level: str = 'beginner', requirements: str = '') -> Optional[Dict[str, Any]]:
        """Generate course content using OpenAI"""
        try:
            if not self.api_key:
                return self._get_sample_content(topic, content_type, difficulty_level)
            
            prompt = self.templates['course_content']['user_template'].format(
                content_type=content_type,
                topic=topic,
                difficulty_level=difficulty_level,
                requirements=requirements
            )
            
            response = openai.ChatCompletion.create(
                model=self.models['gpt-4'],
                messages=[
                    {"role": "system", "content": self.templates['course_content']['system']},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            
            return {
                'content': content,
                'model_used': 'gpt-4',
                'tokens_used': response.usage.total_tokens,
                'cost_estimate': self._estimate_cost(response.usage.total_tokens, 'gpt-4'),
                'generated_at': datetime.now().isoformat(),
                'topic': topic,
                'content_type': content_type,
                'difficulty_level': difficulty_level
            }
            
        except Exception as e:
            self.logger.error(f"Error generating course content: {str(e)}")
            return self._get_sample_content(topic, content_type, difficulty_level)
    
    def generate_assessment_questions(self, topic: str, question_type: str, difficulty_level: str = 'beginner', num_questions: int = 5) -> Optional[Dict[str, Any]]:
        """Generate assessment questions using OpenAI"""
        try:
            if not self.api_key:
                return self._get_sample_assessment(topic, question_type, difficulty_level, num_questions)
            
            prompt = self.templates['assessment']['user_template'].format(
                question_type=question_type,
                topic=topic,
                difficulty_level=difficulty_level,
                num_questions=num_questions
            )
            
            response = openai.ChatCompletion.create(
                model=self.models['gpt-4'],
                messages=[
                    {"role": "system", "content": self.templates['assessment']['system']},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.6
            )
            
            content = response.choices[0].message.content
            
            # Parse questions from response
            questions = self._parse_assessment_questions(content)
            
            return {
                'questions': questions,
                'raw_content': content,
                'model_used': 'gpt-4',
                'tokens_used': response.usage.total_tokens,
                'cost_estimate': self._estimate_cost(response.usage.total_tokens, 'gpt-4'),
                'generated_at': datetime.now().isoformat(),
                'topic': topic,
                'question_type': question_type,
                'difficulty_level': difficulty_level,
                'num_questions': len(questions)
            }
            
        except Exception as e:
            self.logger.error(f"Error generating assessment questions: {str(e)}")
            return self._get_sample_assessment(topic, question_type, difficulty_level, num_questions)
    
    def generate_personalized_feedback(self, performance_data: Dict[str, Any], course_topic: str) -> Optional[Dict[str, Any]]:
        """Generate personalized feedback using OpenAI"""
        try:
            if not self.api_key:
                return self._get_sample_feedback(performance_data, course_topic)
            
            # Format performance data for the prompt
            performance_summary = self._format_performance_data(performance_data)
            
            prompt = self.templates['feedback']['user_template'].format(
                performance_data=performance_summary,
                course_topic=course_topic
            )
            
            response = openai.ChatCompletion.create(
                model=self.models['gpt-4'],
                messages=[
                    {"role": "system", "content": self.templates['feedback']['system']},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            feedback = response.choices[0].message.content
            
            return {
                'feedback': feedback,
                'model_used': 'gpt-4',
                'tokens_used': response.usage.total_tokens,
                'cost_estimate': self._estimate_cost(response.usage.total_tokens, 'gpt-4'),
                'generated_at': datetime.now().isoformat(),
                'course_topic': course_topic,
                'performance_data': performance_data
            }
            
        except Exception as e:
            self.logger.error(f"Error generating personalized feedback: {str(e)}")
            return self._get_sample_feedback(performance_data, course_topic)
    
    def create_tutoring_session(self, concept: str, subject: str, student_level: str, question: str) -> Optional[Dict[str, Any]]:
        """Create AI tutoring session using OpenAI"""
        try:
            if not self.api_key:
                return self._get_sample_tutoring(concept, subject, student_level, question)
            
            prompt = self.templates['tutoring']['user_template'].format(
                concept=concept,
                subject=subject,
                student_level=student_level,
                question=question
            )
            
            response = openai.ChatCompletion.create(
                model=self.models['gpt-4'],
                messages=[
                    {"role": "system", "content": self.templates['tutoring']['system']},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.8
            )
            
            tutoring_response = response.choices[0].message.content
            
            return {
                'response': tutoring_response,
                'model_used': 'gpt-4',
                'tokens_used': response.usage.total_tokens,
                'cost_estimate': self._estimate_cost(response.usage.total_tokens, 'gpt-4'),
                'generated_at': datetime.now().isoformat(),
                'concept': concept,
                'subject': subject,
                'student_level': student_level,
                'question': question
            }
            
        except Exception as e:
            self.logger.error(f"Error creating tutoring session: {str(e)}")
            return self._get_sample_tutoring(concept, subject, student_level, question)
    
    def generate_course_recommendations(self, user_profile: Dict[str, Any], available_courses: List[Dict[str, Any]]) -> Optional[List[Dict[str, Any]]]:
        """Generate course recommendations using OpenAI"""
        try:
            if not self.api_key:
                return self._get_sample_recommendations(user_profile, available_courses)
            
            # Format user profile and courses for the prompt
            profile_summary = self._format_user_profile(user_profile)
            courses_summary = self._format_courses_list(available_courses)
            
            prompt = f"""
            Based on the following user profile and available courses, recommend the top 5 most suitable courses.
            
            User Profile:
            {profile_summary}
            
            Available Courses:
            {courses_summary}
            
            Provide recommendations in JSON format with course_id and reasoning.
            """
            
            response = openai.ChatCompletion.create(
                model=self.models['gpt-4'],
                messages=[
                    {"role": "system", "content": "You are an expert educational advisor. Provide personalized course recommendations based on user profiles and learning goals."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.6
            )
            
            recommendations = self._parse_recommendations(response.choices[0].message.content)
            
            return {
                'recommendations': recommendations,
                'model_used': 'gpt-4',
                'tokens_used': response.usage.total_tokens,
                'cost_estimate': self._estimate_cost(response.usage.total_tokens, 'gpt-4'),
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error generating course recommendations: {str(e)}")
            return self._get_sample_recommendations(user_profile, available_courses)
    
    def auto_grade_assessment(self, questions: List[Dict[str, Any]], student_answers: List[str]) -> Optional[Dict[str, Any]]:
        """Auto-grade assessment using OpenAI"""
        try:
            if not self.api_key:
                return self._get_sample_grading(questions, student_answers)
            
            # Format questions and answers for grading
            grading_prompt = self._format_grading_prompt(questions, student_answers)
            
            response = openai.ChatCompletion.create(
                model=self.models['gpt-4'],
                messages=[
                    {"role": "system", "content": "You are an expert teacher. Grade student answers fairly and provide constructive feedback."},
                    {"role": "user", "content": grading_prompt}
                ],
                max_tokens=1500,
                temperature=0.3
            )
            
            grading_result = self._parse_grading_result(response.choices[0].message.content)
            
            return {
                'grading_result': grading_result,
                'model_used': 'gpt-4',
                'tokens_used': response.usage.total_tokens,
                'cost_estimate': self._estimate_cost(response.usage.total_tokens, 'gpt-4'),
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error auto-grading assessment: {str(e)}")
            return self._get_sample_grading(questions, student_answers)
    
    def _estimate_cost(self, tokens: int, model: str) -> float:
        """Estimate cost of API call"""
        # Approximate costs per 1K tokens (as of 2023)
        costs = {
            'gpt-4': 0.03,  # $0.03 per 1K tokens
            'gpt-3.5-turbo': 0.002,  # $0.002 per 1K tokens
            'text-davinci-003': 0.02  # $0.02 per 1K tokens
        }
        
        return (tokens / 1000) * costs.get(model, 0.03)
    
    def _format_performance_data(self, performance_data: Dict[str, Any]) -> str:
        """Format performance data for prompts"""
        return f"""
        - Average Score: {performance_data.get('avg_score', 'N/A')}%
        - Total Assessments: {performance_data.get('total_assessments', 0)}
        - Best Score: {performance_data.get('best_score', 'N/A')}%
        - Progress: {performance_data.get('progress', 'N/A')}%
        - Time Spent: {performance_data.get('time_spent', 'N/A')} minutes
        """
    
    def _format_user_profile(self, user_profile: Dict[str, Any]) -> str:
        """Format user profile for prompts"""
        return f"""
        - Skill Level: {user_profile.get('skill_level', 'beginner')}
        - Learning Goals: {user_profile.get('learning_goals', 'N/A')}
        - Interests: {user_profile.get('interests', [])}
        - Completed Courses: {user_profile.get('completed_courses', 0)}
        - Average Score: {user_profile.get('avg_score', 'N/A')}%
        """
    
    def _format_courses_list(self, courses: List[Dict[str, Any]]) -> str:
        """Format courses list for prompts"""
        courses_text = ""
        for course in courses[:10]:  # Limit to top 10 courses
            courses_text += f"- {course.get('title', 'Unknown')} ({course.get('category', 'General')}, {course.get('difficulty_level', 'Beginner')})\n"
        return courses_text
    
    def _parse_assessment_questions(self, content: str) -> List[Dict[str, Any]]:
        """Parse assessment questions from AI response"""
        # Simple parsing - in production, use more robust parsing
        questions = []
        lines = content.split('\n')
        current_question = None
        
        for line in lines:
            line = line.strip()
            if line.startswith(('Q:', 'Question:', '1.', '2.', '3.', '4.', '5.')):
                if current_question:
                    questions.append(current_question)
                current_question = {
                    'question': line,
                    'options': [],
                    'correct_answer': '',
                    'explanation': ''
                }
            elif line.startswith(('A:', 'Answer:', 'Correct:')):
                if current_question:
                    current_question['correct_answer'] = line
            elif line and current_question:
                current_question['options'].append(line)
        
        if current_question:
            questions.append(current_question)
        
        return questions
    
    def _parse_recommendations(self, content: str) -> List[Dict[str, Any]]:
        """Parse recommendations from AI response"""
        try:
            # Try to parse as JSON
            return json.loads(content)
        except:
            # Fallback to simple parsing
            recommendations = []
            lines = content.split('\n')
            for line in lines:
                if 'course_id' in line.lower():
                    recommendations.append({
                        'course_id': 1,  # Default fallback
                        'reasoning': line
                    })
            return recommendations
    
    def _parse_grading_result(self, content: str) -> Dict[str, Any]:
        """Parse grading result from AI response"""
        try:
            return json.loads(content)
        except:
            return {
                'total_score': 0,
                'percentage': 0,
                'feedback': content,
                'question_scores': []
            }
    
    def _format_grading_prompt(self, questions: List[Dict[str, Any]], answers: List[str]) -> str:
        """Format grading prompt"""
        prompt = "Please grade the following assessment:\n\n"
        
        for i, (question, answer) in enumerate(zip(questions, answers)):
            prompt += f"Question {i+1}: {question.get('question', '')}\n"
            prompt += f"Student Answer: {answer}\n"
            prompt += f"Correct Answer: {question.get('correct_answer', '')}\n\n"
        
        prompt += "Provide grading in JSON format with total_score, percentage, and feedback."
        return prompt
    
    # Sample data methods for when API is not available
    def _get_sample_content(self, topic: str, content_type: str, difficulty_level: str) -> Dict[str, Any]:
        """Get sample content when API is not available"""
        sample_content = {
            'course_content': f"# {topic}\n\nThis is a {difficulty_level} level course about {topic}. Here you will learn the fundamentals and advanced concepts.",
            'lesson': f"## Lesson: Introduction to {topic}\n\nIn this lesson, we will cover the basics of {topic}.",
            'quiz': f"## Quiz: {topic}\n\nTest your knowledge with these questions about {topic}."
        }
        
        return {
            'content': sample_content.get(content_type, f"Sample {content_type} for {topic}"),
            'model_used': 'sample',
            'tokens_used': 0,
            'cost_estimate': 0.0,
            'generated_at': datetime.now().isoformat(),
            'topic': topic,
            'content_type': content_type,
            'difficulty_level': difficulty_level
        }
    
    def _get_sample_assessment(self, topic: str, question_type: str, difficulty_level: str, num_questions: int) -> Dict[str, Any]:
        """Get sample assessment when API is not available"""
        questions = []
        for i in range(num_questions):
            questions.append({
                'question': f"Sample question {i+1} about {topic}",
                'options': ['Option A', 'Option B', 'Option C', 'Option D'],
                'correct_answer': 'Option A',
                'explanation': f"This is the correct answer for question {i+1}"
            })
        
        return {
            'questions': questions,
            'raw_content': f"Sample {question_type} questions for {topic}",
            'model_used': 'sample',
            'tokens_used': 0,
            'cost_estimate': 0.0,
            'generated_at': datetime.now().isoformat(),
            'topic': topic,
            'question_type': question_type,
            'difficulty_level': difficulty_level,
            'num_questions': len(questions)
        }
    
    def _get_sample_feedback(self, performance_data: Dict[str, Any], course_topic: str) -> Dict[str, Any]:
        """Get sample feedback when API is not available"""
        return {
            'feedback': f"Great work on {course_topic}! Keep up the good progress and continue practicing.",
            'model_used': 'sample',
            'tokens_used': 0,
            'cost_estimate': 0.0,
            'generated_at': datetime.now().isoformat(),
            'course_topic': course_topic,
            'performance_data': performance_data
        }
    
    def _get_sample_tutoring(self, concept: str, subject: str, student_level: str, question: str) -> Dict[str, Any]:
        """Get sample tutoring when API is not available"""
        return {
            'response': f"Let me help you understand {concept} in {subject}. Based on your {student_level} level, here's a clear explanation...",
            'model_used': 'sample',
            'tokens_used': 0,
            'cost_estimate': 0.0,
            'generated_at': datetime.now().isoformat(),
            'concept': concept,
            'subject': subject,
            'student_level': student_level,
            'question': question
        }
    
    def _get_sample_recommendations(self, user_profile: Dict[str, Any], available_courses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get sample recommendations when API is not available"""
        recommendations = []
        for i, course in enumerate(available_courses[:5]):
            recommendations.append({
                'course_id': course.get('id', i+1),
                'reasoning': f"Recommended based on your {user_profile.get('skill_level', 'beginner')} level"
            })
        
        return {
            'recommendations': recommendations,
            'model_used': 'sample',
            'tokens_used': 0,
            'cost_estimate': 0.0,
            'generated_at': datetime.now().isoformat()
        }
    
    def _get_sample_grading(self, questions: List[Dict[str, Any]], student_answers: List[str]) -> Dict[str, Any]:
        """Get sample grading when API is not available"""
        total_score = len(questions)
        percentage = 85  # Sample percentage
        
        return {
            'grading_result': {
                'total_score': total_score,
                'percentage': percentage,
                'feedback': "Good work! You showed understanding of the concepts.",
                'question_scores': [1] * len(questions)
            },
            'model_used': 'sample',
            'tokens_used': 0,
            'cost_estimate': 0.0,
            'generated_at': datetime.now().isoformat()
        } 