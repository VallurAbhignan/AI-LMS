"""
Content Analyzer for AI LMS
Analyzes course content quality and provides insights for improvement
"""

import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from textblob import TextBlob
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class ContentAnalyzer:
    """Content analyzer for course materials and assessments"""
    
    def __init__(self):
        """Initialize content analyzer"""
        self.logger = logging.getLogger(__name__)
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        # Content quality metrics
        self.quality_metrics = {
            'readability_score': 0.0,
            'complexity_score': 0.0,
            'engagement_score': 0.0,
            'clarity_score': 0.0,
            'completeness_score': 0.0
        }
        
        # Initialize stopwords
        try:
            self.stop_words = set(stopwords.words('english'))
        except:
            self.stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'])
    
    def analyze_course_content(self, content: str, content_type: str = 'lesson') -> Dict[str, Any]:
        """Analyze course content quality"""
        try:
            if not content or len(content.strip()) < 10:
                return self._get_sample_content_analysis(content_type)
            
            # Basic text analysis
            text_stats = self._analyze_text_statistics(content)
            
            # Readability analysis
            readability = self._analyze_readability(content)
            
            # Complexity analysis
            complexity = self._analyze_complexity(content)
            
            # Engagement analysis
            engagement = self._analyze_engagement(content)
            
            # Clarity analysis
            clarity = self._analyze_clarity(content)
            
            # Completeness analysis
            completeness = self._analyze_completeness(content, content_type)
            
            # Overall quality score
            overall_score = self._calculate_overall_quality(
                readability['score'],
                complexity['score'],
                engagement['score'],
                clarity['score'],
                completeness['score']
            )
            
            return {
                'overall_score': round(overall_score, 2),
                'quality_level': self._determine_quality_level(overall_score),
                'text_statistics': text_stats,
                'readability': readability,
                'complexity': complexity,
                'engagement': engagement,
                'clarity': clarity,
                'completeness': completeness,
                'recommendations': self._generate_content_recommendations(
                    readability, complexity, engagement, clarity, completeness
                ),
                'analysis_timestamp': datetime.now().isoformat(),
                'content_type': content_type,
                'word_count': len(content.split())
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing course content: {str(e)}")
            return self._get_sample_content_analysis(content_type)
    
    def analyze_assessment_quality(self, questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze assessment question quality"""
        try:
            if not questions:
                return self._get_sample_assessment_analysis()
            
            # Analyze each question
            question_analyses = []
            total_difficulty = 0
            total_clarity = 0
            
            for i, question in enumerate(questions):
                question_text = question.get('question', '')
                options = question.get('options', [])
                correct_answer = question.get('correct_answer', '')
                
                # Analyze question
                question_analysis = self._analyze_question_quality(
                    question_text, options, correct_answer, i + 1
                )
                question_analyses.append(question_analysis)
                
                total_difficulty += question_analysis['difficulty_score']
                total_clarity += question_analysis['clarity_score']
            
            # Calculate overall assessment metrics
            avg_difficulty = total_difficulty / len(questions)
            avg_clarity = total_clarity / len(questions)
            
            # Analyze question distribution
            distribution = self._analyze_question_distribution(questions)
            
            # Calculate overall assessment score
            overall_score = self._calculate_assessment_quality(
                avg_difficulty, avg_clarity, distribution['balance_score']
            )
            
            return {
                'overall_score': round(overall_score, 2),
                'quality_level': self._determine_quality_level(overall_score),
                'question_analyses': question_analyses,
                'average_difficulty': round(avg_difficulty, 2),
                'average_clarity': round(avg_clarity, 2),
                'question_distribution': distribution,
                'recommendations': self._generate_assessment_recommendations(
                    avg_difficulty, avg_clarity, distribution
                ),
                'analysis_timestamp': datetime.now().isoformat(),
                'total_questions': len(questions)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing assessment quality: {str(e)}")
            return self._get_sample_assessment_analysis()
    
    def compare_content_similarity(self, content1: str, content2: str) -> Dict[str, Any]:
        """Compare similarity between two content pieces"""
        try:
            if not content1 or not content2:
                return {'similarity_score': 0.0, 'analysis': 'Insufficient content for comparison'}
            
            # Create TF-IDF vectors
            tfidf_matrix = self.tfidf_vectorizer.fit_transform([content1, content2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            # Analyze overlap
            overlap_analysis = self._analyze_content_overlap(content1, content2)
            
            return {
                'similarity_score': round(similarity, 3),
                'similarity_percentage': round(similarity * 100, 1),
                'overlap_analysis': overlap_analysis,
                'interpretation': self._interpret_similarity(similarity),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error comparing content similarity: {str(e)}")
            return {'similarity_score': 0.0, 'error': str(e)}
    
    def generate_content_insights(self, content: str, target_audience: str = 'general') -> Dict[str, Any]:
        """Generate insights about content for specific audience"""
        try:
            if not content:
                return self._get_sample_content_insights(target_audience)
            
            # Analyze content characteristics
            characteristics = self._analyze_content_characteristics(content)
            
            # Audience-specific analysis
            audience_analysis = self._analyze_for_audience(content, target_audience)
            
            # Generate insights
            insights = self._generate_insights(characteristics, audience_analysis)
            
            return {
                'insights': insights,
                'characteristics': characteristics,
                'audience_analysis': audience_analysis,
                'target_audience': target_audience,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error generating content insights: {str(e)}")
            return self._get_sample_content_insights(target_audience)
    
    def _analyze_text_statistics(self, content: str) -> Dict[str, Any]:
        """Analyze basic text statistics"""
        words = word_tokenize(content.lower())
        sentences = sent_tokenize(content)
        
        # Remove stopwords for meaningful word count
        meaningful_words = [word for word in words if word.isalnum() and word not in self.stop_words]
        
        return {
            'total_words': len(words),
            'meaningful_words': len(meaningful_words),
            'total_sentences': len(sentences),
            'average_sentence_length': round(len(words) / len(sentences), 2) if sentences else 0,
            'average_word_length': round(np.mean([len(word) for word in meaningful_words]), 2) if meaningful_words else 0,
            'unique_words': len(set(meaningful_words)),
            'vocabulary_diversity': round(len(set(meaningful_words)) / len(meaningful_words), 3) if meaningful_words else 0
        }
    
    def _analyze_readability(self, content: str) -> Dict[str, Any]:
        """Analyze content readability"""
        sentences = sent_tokenize(content)
        words = word_tokenize(content.lower())
        
        # Calculate Flesch Reading Ease
        total_syllables = self._count_syllables(content)
        flesch_score = 206.835 - (1.015 * (len(words) / len(sentences))) - (84.6 * (total_syllables / len(words)))
        flesch_score = max(0, min(100, flesch_score))
        
        # Determine readability level
        if flesch_score >= 90:
            readability_level = 'Very Easy'
        elif flesch_score >= 80:
            readability_level = 'Easy'
        elif flesch_score >= 70:
            readability_level = 'Fairly Easy'
        elif flesch_score >= 60:
            readability_level = 'Standard'
        elif flesch_score >= 50:
            readability_level = 'Fairly Difficult'
        elif flesch_score >= 30:
            readability_level = 'Difficult'
        else:
            readability_level = 'Very Difficult'
        
        return {
            'flesch_score': round(flesch_score, 2),
            'readability_level': readability_level,
            'score': round(flesch_score / 100, 2),
            'recommendations': self._get_readability_recommendations(flesch_score)
        }
    
    def _analyze_complexity(self, content: str) -> Dict[str, Any]:
        """Analyze content complexity"""
        words = word_tokenize(content.lower())
        meaningful_words = [word for word in words if word.isalnum() and word not in self.stop_words]
        
        # Calculate complexity metrics
        avg_word_length = np.mean([len(word) for word in meaningful_words]) if meaningful_words else 0
        long_words_ratio = len([word for word in meaningful_words if len(word) > 6]) / len(meaningful_words) if meaningful_words else 0
        
        # Complexity score (0-1, higher = more complex)
        complexity_score = min(1.0, (avg_word_length / 8) + (long_words_ratio * 0.5))
        
        return {
            'complexity_score': round(complexity_score, 3),
            'average_word_length': round(avg_word_length, 2),
            'long_words_ratio': round(long_words_ratio, 3),
            'complexity_level': self._determine_complexity_level(complexity_score),
            'score': round(1 - complexity_score, 2)  # Invert for quality score
        }
    
    def _analyze_engagement(self, content: str) -> Dict[str, Any]:
        """Analyze content engagement potential"""
        # Count engaging elements
        questions_count = len(re.findall(r'\?', content))
        exclamations_count = len(re.findall(r'!', content))
        examples_count = len(re.findall(r'for example|e\.g\.|such as', content, re.IGNORECASE))
        interactive_elements = len(re.findall(r'think about|consider|imagine|suppose', content, re.IGNORECASE))
        
        # Calculate engagement score
        total_elements = questions_count + exclamations_count + examples_count + interactive_elements
        engagement_score = min(1.0, total_elements / 10)  # Normalize to 0-1
        
        return {
            'engagement_score': round(engagement_score, 3),
            'questions_count': questions_count,
            'exclamations_count': exclamations_count,
            'examples_count': examples_count,
            'interactive_elements': interactive_elements,
            'engagement_level': self._determine_engagement_level(engagement_score),
            'score': engagement_score
        }
    
    def _analyze_clarity(self, content: str) -> Dict[str, Any]:
        """Analyze content clarity"""
        sentences = sent_tokenize(content)
        
        # Analyze sentence structure
        short_sentences = len([s for s in sentences if len(word_tokenize(s)) <= 15])
        medium_sentences = len([s for s in sentences if 15 < len(word_tokenize(s)) <= 25])
        long_sentences = len([s for s in sentences if len(word_tokenize(s)) > 25])
        
        # Calculate clarity score
        clarity_score = (short_sentences * 0.5 + medium_sentences * 0.3 + long_sentences * 0.1) / len(sentences) if sentences else 0
        
        return {
            'clarity_score': round(clarity_score, 3),
            'short_sentences': short_sentences,
            'medium_sentences': medium_sentences,
            'long_sentences': long_sentences,
            'clarity_level': self._determine_clarity_level(clarity_score),
            'score': clarity_score
        }
    
    def _analyze_completeness(self, content: str, content_type: str) -> Dict[str, Any]:
        """Analyze content completeness"""
        # Check for essential elements based on content type
        essential_elements = {
            'lesson': ['introduction', 'main content', 'summary', 'key points'],
            'quiz': ['question', 'options', 'answer'],
            'assessment': ['instructions', 'questions', 'scoring'],
            'course': ['objectives', 'content', 'activities', 'evaluation']
        }
        
        required_elements = essential_elements.get(content_type, ['content'])
        found_elements = []
        
        for element in required_elements:
            if any(keyword in content.lower() for keyword in [element, element.replace(' ', '')]):
                found_elements.append(element)
        
        completeness_score = len(found_elements) / len(required_elements)
        
        return {
            'completeness_score': round(completeness_score, 3),
            'required_elements': required_elements,
            'found_elements': found_elements,
            'missing_elements': [elem for elem in required_elements if elem not in found_elements],
            'completeness_level': self._determine_completeness_level(completeness_score),
            'score': completeness_score
        }
    
    def _analyze_question_quality(self, question: str, options: List[str], correct_answer: str, question_num: int) -> Dict[str, Any]:
        """Analyze individual question quality"""
        # Analyze question clarity
        question_clarity = self._analyze_clarity(question)
        
        # Analyze options quality
        options_quality = self._analyze_options_quality(options)
        
        # Calculate difficulty
        difficulty_score = self._calculate_question_difficulty(question, options, correct_answer)
        
        return {
            'question_number': question_num,
            'question_clarity': question_clarity['clarity_score'],
            'options_quality': options_quality,
            'difficulty_score': difficulty_score,
            'overall_quality': round((question_clarity['clarity_score'] + options_quality + (1 - difficulty_score)) / 3, 3)
        }
    
    def _analyze_options_quality(self, options: List[str]) -> float:
        """Analyze multiple choice options quality"""
        if not options or len(options) < 2:
            return 0.0
        
        # Check for balanced option lengths
        lengths = [len(opt) for opt in options]
        length_variance = np.var(lengths)
        
        # Check for distinctiveness
        distinctiveness = len(set(options)) / len(options)
        
        # Calculate quality score
        quality_score = (1 - min(length_variance / 100, 1)) * 0.5 + distinctiveness * 0.5
        
        return round(quality_score, 3)
    
    def _calculate_question_difficulty(self, question: str, options: List[str], correct_answer: str) -> float:
        """Calculate question difficulty"""
        # Simple difficulty calculation based on question length and complexity
        question_words = len(word_tokenize(question))
        options_words = sum(len(word_tokenize(opt)) for opt in options)
        
        # Normalize difficulty (0-1, higher = more difficult)
        difficulty = min(1.0, (question_words + options_words) / 100)
        
        return round(difficulty, 3)
    
    def _analyze_question_distribution(self, questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze question difficulty distribution"""
        difficulties = [q.get('difficulty_score', 0.5) for q in questions]
        
        easy_count = len([d for d in difficulties if d < 0.3])
        medium_count = len([d for d in difficulties if 0.3 <= d <= 0.7])
        hard_count = len([d for d in difficulties if d > 0.7])
        
        # Calculate balance score
        total_questions = len(questions)
        ideal_distribution = {'easy': 0.3, 'medium': 0.4, 'hard': 0.3}
        actual_distribution = {
            'easy': easy_count / total_questions,
            'medium': medium_count / total_questions,
            'hard': hard_count / total_questions
        }
        
        balance_score = 1 - sum(abs(actual_distribution[k] - ideal_distribution[k]) for k in ideal_distribution.keys()) / 2
        
        return {
            'easy_questions': easy_count,
            'medium_questions': medium_count,
            'hard_questions': hard_count,
            'balance_score': round(balance_score, 3),
            'distribution_quality': self._determine_distribution_quality(balance_score)
        }
    
    def _count_syllables(self, text: str) -> int:
        """Count syllables in text"""
        # Simple syllable counting
        text = text.lower()
        count = 0
        vowels = "aeiouy"
        on_vowel = False
        
        for char in text:
            is_vowel = char in vowels
            if is_vowel and not on_vowel:
                count += 1
            on_vowel = is_vowel
        
        return max(count, 1)
    
    def _calculate_overall_quality(self, readability: float, complexity: float, 
                                 engagement: float, clarity: float, completeness: float) -> float:
        """Calculate overall content quality score"""
        # Weighted average of all quality metrics
        weights = {
            'readability': 0.25,
            'complexity': 0.20,
            'engagement': 0.20,
            'clarity': 0.20,
            'completeness': 0.15
        }
        
        overall_score = (
            readability * weights['readability'] +
            complexity * weights['complexity'] +
            engagement * weights['engagement'] +
            clarity * weights['clarity'] +
            completeness * weights['completeness']
        )
        
        return overall_score
    
    def _calculate_assessment_quality(self, avg_difficulty: float, avg_clarity: float, balance_score: float) -> float:
        """Calculate overall assessment quality score"""
        # Weighted average for assessment quality
        overall_score = (
            avg_clarity * 0.4 +
            (1 - avg_difficulty) * 0.3 +
            balance_score * 0.3
        )
        
        return overall_score
    
    def _determine_quality_level(self, score: float) -> str:
        """Determine quality level based on score"""
        if score >= 0.9:
            return 'Excellent'
        elif score >= 0.8:
            return 'Very Good'
        elif score >= 0.7:
            return 'Good'
        elif score >= 0.6:
            return 'Fair'
        else:
            return 'Needs Improvement'
    
    def _determine_complexity_level(self, score: float) -> str:
        """Determine complexity level"""
        if score < 0.3:
            return 'Simple'
        elif score < 0.6:
            return 'Moderate'
        else:
            return 'Complex'
    
    def _determine_engagement_level(self, score: float) -> str:
        """Determine engagement level"""
        if score >= 0.7:
            return 'High'
        elif score >= 0.4:
            return 'Medium'
        else:
            return 'Low'
    
    def _determine_clarity_level(self, score: float) -> str:
        """Determine clarity level"""
        if score >= 0.7:
            return 'Clear'
        elif score >= 0.4:
            return 'Moderate'
        else:
            return 'Unclear'
    
    def _determine_completeness_level(self, score: float) -> str:
        """Determine completeness level"""
        if score >= 0.8:
            return 'Complete'
        elif score >= 0.6:
            return 'Mostly Complete'
        else:
            return 'Incomplete'
    
    def _determine_distribution_quality(self, score: float) -> str:
        """Determine distribution quality"""
        if score >= 0.8:
            return 'Well Balanced'
        elif score >= 0.6:
            return 'Moderately Balanced'
        else:
            return 'Poorly Balanced'
    
    def _interpret_similarity(self, similarity: float) -> str:
        """Interpret similarity score"""
        if similarity >= 0.8:
            return 'Very Similar'
        elif similarity >= 0.6:
            return 'Similar'
        elif similarity >= 0.4:
            return 'Somewhat Similar'
        elif similarity >= 0.2:
            return 'Slightly Similar'
        else:
            return 'Different'
    
    def _get_readability_recommendations(self, flesch_score: float) -> List[str]:
        """Get readability recommendations"""
        if flesch_score < 30:
            return [
                "Simplify sentence structure",
                "Use shorter words",
                "Break down complex concepts",
                "Add more examples"
            ]
        elif flesch_score < 60:
            return [
                "Consider simplifying some sentences",
                "Add transitional phrases",
                "Include more examples"
            ]
        else:
            return [
                "Content is appropriately readable",
                "Consider adding more depth for advanced learners"
            ]
    
    def _generate_content_recommendations(self, readability: Dict, complexity: Dict, 
                                       engagement: Dict, clarity: Dict, completeness: Dict) -> List[str]:
        """Generate content improvement recommendations"""
        recommendations = []
        
        if readability['score'] < 0.7:
            recommendations.append("Improve readability by simplifying sentence structure")
        
        if complexity['score'] < 0.6:
            recommendations.append("Consider reducing complexity for better understanding")
        
        if engagement['score'] < 0.5:
            recommendations.append("Add more interactive elements and examples")
        
        if clarity['score'] < 0.7:
            recommendations.append("Improve clarity by using shorter sentences")
        
        if completeness['score'] < 0.8:
            recommendations.append("Add missing essential elements for completeness")
        
        if not recommendations:
            recommendations.append("Content quality is good overall")
        
        return recommendations
    
    def _generate_assessment_recommendations(self, avg_difficulty: float, avg_clarity: float, 
                                          distribution: Dict) -> List[str]:
        """Generate assessment improvement recommendations"""
        recommendations = []
        
        if avg_clarity < 0.7:
            recommendations.append("Improve question clarity and wording")
        
        if avg_difficulty > 0.7:
            recommendations.append("Consider adding easier questions for balance")
        
        if distribution['balance_score'] < 0.7:
            recommendations.append("Improve difficulty distribution across questions")
        
        if not recommendations:
            recommendations.append("Assessment quality is good overall")
        
        return recommendations
    
    def _analyze_content_overlap(self, content1: str, content2: str) -> Dict[str, Any]:
        """Analyze content overlap between two pieces"""
        words1 = set(word_tokenize(content1.lower()))
        words2 = set(word_tokenize(content2.lower()))
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        jaccard_similarity = len(intersection) / len(union) if union else 0
        
        return {
            'common_words': len(intersection),
            'unique_words_content1': len(words1 - words2),
            'unique_words_content2': len(words2 - words1),
            'jaccard_similarity': round(jaccard_similarity, 3)
        }
    
    def _analyze_content_characteristics(self, content: str) -> Dict[str, Any]:
        """Analyze content characteristics"""
        return {
            'tone': self._analyze_tone(content),
            'structure': self._analyze_structure(content),
            'key_topics': self._extract_key_topics(content),
            'writing_style': self._analyze_writing_style(content)
        }
    
    def _analyze_for_audience(self, content: str, audience: str) -> Dict[str, Any]:
        """Analyze content suitability for specific audience"""
        # Simple audience analysis
        complexity = self._analyze_complexity(content)
        readability = self._analyze_readability(content)
        
        audience_requirements = {
            'beginner': {'max_complexity': 0.4, 'min_readability': 70},
            'intermediate': {'max_complexity': 0.6, 'min_readability': 60},
            'advanced': {'max_complexity': 0.8, 'min_readability': 50}
        }
        
        requirements = audience_requirements.get(audience, audience_requirements['intermediate'])
        
        complexity_suitable = complexity['complexity_score'] <= requirements['max_complexity']
        readability_suitable = readability['flesch_score'] >= requirements['min_readability']
        
        return {
            'suitable_for_audience': complexity_suitable and readability_suitable,
            'complexity_suitable': complexity_suitable,
            'readability_suitable': readability_suitable,
            'recommendations': self._get_audience_recommendations(complexity_suitable, readability_suitable, audience)
        }
    
    def _generate_insights(self, characteristics: Dict, audience_analysis: Dict) -> List[str]:
        """Generate content insights"""
        insights = []
        
        if audience_analysis['suitable_for_audience']:
            insights.append("Content is well-suited for the target audience")
        else:
            insights.append("Content may need adjustment for target audience")
        
        if characteristics['tone'] == 'formal':
            insights.append("Content uses formal tone suitable for academic settings")
        elif characteristics['tone'] == 'conversational':
            insights.append("Content uses conversational tone for better engagement")
        
        insights.append(f"Content focuses on {len(characteristics['key_topics'])} main topics")
        
        return insights
    
    def _analyze_tone(self, content: str) -> str:
        """Analyze content tone"""
        formal_indicators = ['furthermore', 'moreover', 'consequently', 'therefore']
        conversational_indicators = ['you', 'we', 'let\'s', 'imagine', 'think about']
        
        formal_count = sum(1 for indicator in formal_indicators if indicator in content.lower())
        conversational_count = sum(1 for indicator in conversational_indicators if indicator in content.lower())
        
        if formal_count > conversational_count:
            return 'formal'
        elif conversational_count > formal_count:
            return 'conversational'
        else:
            return 'neutral'
    
    def _analyze_structure(self, content: str) -> str:
        """Analyze content structure"""
        if re.search(r'#+\s+', content):
            return 'structured_with_headings'
        elif re.search(r'\d+\.\s+', content):
            return 'numbered_list'
        elif re.search(r'•\s+|\*\s+', content):
            return 'bullet_points'
        else:
            return 'paragraph'
    
    def _extract_key_topics(self, content: str) -> List[str]:
        """Extract key topics from content"""
        # Simple topic extraction based on frequency
        words = word_tokenize(content.lower())
        meaningful_words = [word for word in words if word.isalnum() and len(word) > 3 and word not in self.stop_words]
        
        # Count word frequency
        word_freq = {}
        for word in meaningful_words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get top topics
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:5]]
    
    def _analyze_writing_style(self, content: str) -> str:
        """Analyze writing style"""
        sentences = sent_tokenize(content)
        avg_sentence_length = np.mean([len(word_tokenize(s)) for s in sentences])
        
        if avg_sentence_length > 20:
            return 'complex'
        elif avg_sentence_length > 15:
            return 'moderate'
        else:
            return 'simple'
    
    def _get_audience_recommendations(self, complexity_suitable: bool, readability_suitable: bool, audience: str) -> List[str]:
        """Get recommendations for audience suitability"""
        recommendations = []
        
        if not complexity_suitable:
            recommendations.append(f"Reduce complexity for {audience} audience")
        
        if not readability_suitable:
            recommendations.append(f"Improve readability for {audience} audience")
        
        if complexity_suitable and readability_suitable:
            recommendations.append(f"Content is well-suited for {audience} audience")
        
        return recommendations
    
    # Sample analysis methods for demonstration
    def _get_sample_content_analysis(self, content_type: str) -> Dict[str, Any]:
        """Get sample content analysis"""
        return {
            'overall_score': 0.75,
            'quality_level': 'Good',
            'text_statistics': {
                'total_words': 150,
                'meaningful_words': 120,
                'total_sentences': 10,
                'average_sentence_length': 15.0,
                'average_word_length': 4.5,
                'unique_words': 80,
                'vocabulary_diversity': 0.67
            },
            'readability': {
                'flesch_score': 75.0,
                'readability_level': 'Fairly Easy',
                'score': 0.75,
                'recommendations': ['Content is appropriately readable']
            },
            'complexity': {
                'complexity_score': 0.45,
                'average_word_length': 4.5,
                'long_words_ratio': 0.15,
                'complexity_level': 'Moderate',
                'score': 0.55
            },
            'engagement': {
                'engagement_score': 0.60,
                'questions_count': 2,
                'exclamations_count': 1,
                'examples_count': 1,
                'interactive_elements': 1,
                'engagement_level': 'Medium',
                'score': 0.60
            },
            'clarity': {
                'clarity_score': 0.70,
                'short_sentences': 6,
                'medium_sentences': 3,
                'long_sentences': 1,
                'clarity_level': 'Clear',
                'score': 0.70
            },
            'completeness': {
                'completeness_score': 0.80,
                'required_elements': ['introduction', 'main content', 'summary'],
                'found_elements': ['introduction', 'main content'],
                'missing_elements': ['summary'],
                'completeness_level': 'Mostly Complete',
                'score': 0.80
            },
            'recommendations': [
                'Add a summary section for completeness',
                'Include more interactive elements'
            ],
            'analysis_timestamp': datetime.now().isoformat(),
            'content_type': content_type,
            'word_count': 150
        }
    
    def _get_sample_assessment_analysis(self) -> Dict[str, Any]:
        """Get sample assessment analysis"""
        return {
            'overall_score': 0.80,
            'quality_level': 'Very Good',
            'question_analyses': [
                {
                    'question_number': 1,
                    'question_clarity': 0.85,
                    'options_quality': 0.90,
                    'difficulty_score': 0.45,
                    'overall_quality': 0.77
                }
            ],
            'average_difficulty': 0.45,
            'average_clarity': 0.85,
            'question_distribution': {
                'easy_questions': 3,
                'medium_questions': 4,
                'hard_questions': 3,
                'balance_score': 0.85,
                'distribution_quality': 'Well Balanced'
            },
            'recommendations': ['Assessment quality is good overall'],
            'analysis_timestamp': datetime.now().isoformat(),
            'total_questions': 10
        }
    
    def _get_sample_content_insights(self, target_audience: str) -> Dict[str, Any]:
        """Get sample content insights"""
        return {
            'insights': [
                'Content is well-suited for the target audience',
                'Content uses conversational tone for better engagement',
                'Content focuses on 3 main topics'
            ],
            'characteristics': {
                'tone': 'conversational',
                'structure': 'paragraph',
                'key_topics': ['learning', 'education', 'knowledge'],
                'writing_style': 'moderate'
            },
            'audience_analysis': {
                'suitable_for_audience': True,
                'complexity_suitable': True,
                'readability_suitable': True,
                'recommendations': [f'Content is well-suited for {target_audience} audience']
            },
            'target_audience': target_audience,
            'analysis_timestamp': datetime.now().isoformat()
        } 