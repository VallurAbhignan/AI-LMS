<?php
/**
 * AI LMS OpenAI Integration Class
 * 
 * Handles all OpenAI API interactions for content generation, tutoring, and assessments
 */

if (!defined('ABSPATH')) {
    exit;
}

class AI_LMS_OpenAI {
    
    private $api_key;
    private $api_url;
    private $model;
    
    public function __construct() {
        $this->api_key = get_option('openai_api_key', OPENAI_API_KEY);
        $this->api_url = OPENAI_API_URL;
        $this->model = 'gpt-3.5-turbo';
    }
    
    /**
     * Generate course content using OpenAI
     */
    public function generate_course_content($topic, $difficulty_level = 'beginner', $content_type = 'lesson') {
        $prompt = $this->build_content_prompt($topic, $difficulty_level, $content_type);
        
        $response = $this->make_api_request($prompt, $content_type);
        
        if ($response && isset($response['choices'][0]['message']['content'])) {
            $content = $response['choices'][0]['message']['content'];
            
            // Store the generated content
            $this->store_generated_content($content_type, $prompt, $content, $response);
            
            return $this->format_content($content, $content_type);
        }
        
        return false;
    }
    
    /**
     * Generate assessment questions
     */
    public function generate_assessment_questions($course_topic, $difficulty_level = 'beginner', $question_count = 10) {
        $prompt = $this->build_assessment_prompt($course_topic, $difficulty_level, $question_count);
        
        $response = $this->make_api_request($prompt, 'assessment');
        
        if ($response && isset($response['choices'][0]['message']['content'])) {
            $content = $response['choices'][0]['message']['content'];
            
            // Parse questions and answers
            $parsed_content = $this->parse_assessment_content($content);
            
            // Store the generated content
            $this->store_generated_content('assessment', $prompt, $content, $response);
            
            return $parsed_content;
        }
        
        return false;
    }
    
    /**
     * Generate personalized feedback
     */
    public function generate_personalized_feedback($student_performance, $course_topic) {
        $prompt = $this->build_feedback_prompt($student_performance, $course_topic);
        
        $response = $this->make_api_request($prompt, 'feedback');
        
        if ($response && isset($response['choices'][0]['message']['content'])) {
            return $response['choices'][0]['message']['content'];
        }
        
        return false;
    }
    
    /**
     * Create AI tutoring session
     */
    public function create_tutoring_session($student_question, $course_context = '') {
        $prompt = $this->build_tutoring_prompt($student_question, $course_context);
        
        $response = $this->make_api_request($prompt, 'tutoring');
        
        if ($response && isset($response['choices'][0]['message']['content'])) {
            return $response['choices'][0]['message']['content'];
        }
        
        return false;
    }
    
    /**
     * Generate course recommendations
     */
    public function generate_course_recommendations($user_interests, $completed_courses, $skill_level) {
        $prompt = $this->build_recommendation_prompt($user_interests, $completed_courses, $skill_level);
        
        $response = $this->make_api_request($prompt, 'recommendation');
        
        if ($response && isset($response['choices'][0]['message']['content'])) {
            return $this->parse_recommendations($response['choices'][0]['message']['content']);
        }
        
        return false;
    }
    
    /**
     * Auto-grade assessment
     */
    public function auto_grade_assessment($student_answers, $correct_answers, $assessment_type = 'quiz') {
        $prompt = $this->build_grading_prompt($student_answers, $correct_answers, $assessment_type);
        
        $response = $this->make_api_request($prompt, 'grading');
        
        if ($response && isset($response['choices'][0]['message']['content'])) {
            return $this->parse_grading_result($response['choices'][0]['message']['content']);
        }
        
        return false;
    }
    
    /**
     * Build content generation prompt
     */
    private function build_content_prompt($topic, $difficulty_level, $content_type) {
        $prompt = "You are an expert educational content creator. Create high-quality educational content for the following requirements:\n\n";
        $prompt .= "Topic: {$topic}\n";
        $prompt .= "Difficulty Level: {$difficulty_level}\n";
        $prompt .= "Content Type: {$content_type}\n\n";
        
        switch ($content_type) {
            case 'lesson':
                $prompt .= "Create a comprehensive lesson that includes:\n";
                $prompt .= "- Learning objectives\n";
                $prompt .= "- Main content with clear explanations\n";
                $prompt .= "- Examples and practical applications\n";
                $prompt .= "- Summary and key takeaways\n";
                $prompt .= "- Suggested activities or exercises\n";
                break;
                
            case 'quiz':
                $prompt .= "Create a quiz with:\n";
                $prompt .= "- Multiple choice questions\n";
                $prompt .= "- True/false questions\n";
                $prompt .= "- Short answer questions\n";
                $prompt .= "- Clear explanations for each answer\n";
                break;
                
            case 'assignment':
                $prompt .= "Create an assignment that includes:\n";
                $prompt .= "- Clear instructions\n";
                $prompt .= "- Learning objectives\n";
                $prompt .= "- Assessment criteria\n";
                $prompt .= "- Submission guidelines\n";
                break;
        }
        
        $prompt .= "\nMake the content engaging, interactive, and suitable for online learning. Use clear language and provide practical examples.";
        
        return $prompt;
    }
    
    /**
     * Build assessment generation prompt
     */
    private function build_assessment_prompt($course_topic, $difficulty_level, $question_count) {
        $prompt = "Create a comprehensive assessment for the course topic: {$course_topic}\n\n";
        $prompt .= "Difficulty Level: {$difficulty_level}\n";
        $prompt .= "Number of Questions: {$question_count}\n\n";
        
        $prompt .= "Generate a mix of question types:\n";
        $prompt .= "- Multiple choice questions (60%)\n";
        $prompt .= "- True/false questions (20%)\n";
        $prompt .= "- Short answer questions (20%)\n\n";
        
        $prompt .= "For each question, provide:\n";
        $prompt .= "- The question text\n";
        $prompt .= "- Multiple choice options (if applicable)\n";
        $prompt .= "- The correct answer\n";
        $prompt .= "- A brief explanation of why the answer is correct\n\n";
        
        $prompt .= "Format the response as JSON with the following structure:\n";
        $prompt .= "{\n";
        $prompt .= "  \"questions\": [\n";
        $prompt .= "    {\n";
        $prompt .= "      \"type\": \"multiple_choice|true_false|short_answer\",\n";
        $prompt .= "      \"question\": \"Question text\",\n";
        $prompt .= "      \"options\": [\"option1\", \"option2\", \"option3\", \"option4\"],\n";
        $prompt .= "      \"correct_answer\": \"Correct answer\",\n";
        $prompt .= "      \"explanation\": \"Explanation of the answer\"\n";
        $prompt .= "    }\n";
        $prompt .= "  ]\n";
        $prompt .= "}\n";
        
        return $prompt;
    }
    
    /**
     * Build feedback generation prompt
     */
    private function build_feedback_prompt($student_performance, $course_topic) {
        $prompt = "As an expert educational mentor, provide personalized feedback for a student based on their performance.\n\n";
        $prompt .= "Course Topic: {$course_topic}\n";
        $prompt .= "Student Performance: {$student_performance}\n\n";
        
        $prompt .= "Provide constructive feedback that includes:\n";
        $prompt .= "- Strengths and areas of improvement\n";
        $prompt .= "- Specific suggestions for better performance\n";
        $prompt .= "- Encouragement and motivation\n";
        $prompt .= "- Recommended next steps or resources\n";
        $prompt .= "- Learning strategies for improvement\n\n";
        
        $prompt .= "Make the feedback encouraging, specific, and actionable.";
        
        return $prompt;
    }
    
    /**
     * Build tutoring prompt
     */
    private function build_tutoring_prompt($student_question, $course_context) {
        $prompt = "You are an expert AI tutor helping a student with their question.\n\n";
        
        if ($course_context) {
            $prompt .= "Course Context: {$course_context}\n\n";
        }
        
        $prompt .= "Student Question: {$student_question}\n\n";
        
        $prompt .= "Provide a helpful, educational response that:\n";
        $prompt .= "- Directly addresses the student's question\n";
        $prompt .= "- Explains concepts clearly and step-by-step\n";
        $prompt .= "- Provides relevant examples\n";
        $prompt .= "- Encourages further learning\n";
        $prompt .= "- Uses a supportive and encouraging tone\n\n";
        
        $prompt .= "Keep the response concise but comprehensive.";
        
        return $prompt;
    }
    
    /**
     * Build recommendation prompt
     */
    private function build_recommendation_prompt($user_interests, $completed_courses, $skill_level) {
        $prompt = "As an AI learning advisor, recommend courses based on the following information:\n\n";
        $prompt .= "User Interests: {$user_interests}\n";
        $prompt .= "Completed Courses: {$completed_courses}\n";
        $prompt .= "Skill Level: {$skill_level}\n\n";
        
        $prompt .= "Recommend 5 courses that:\n";
        $prompt .= "- Align with the user's interests\n";
        $prompt .= "- Build upon their completed courses\n";
        $prompt .= "- Match their skill level\n";
        $prompt .= "- Provide clear learning progression\n\n";
        
        $prompt .= "For each recommendation, provide:\n";
        $prompt .= "- Course title and brief description\n";
        $prompt .= "- Why it's recommended\n";
        $prompt .= "- Expected learning outcomes\n";
        $prompt .= "- Difficulty level\n";
        $prompt .= "- Estimated duration\n\n";
        
        $prompt .= "Format as a structured list with clear explanations.";
        
        return $prompt;
    }
    
    /**
     * Build grading prompt
     */
    private function build_grading_prompt($student_answers, $correct_answers, $assessment_type) {
        $prompt = "As an expert educational assessor, grade the following student responses:\n\n";
        $prompt .= "Assessment Type: {$assessment_type}\n";
        $prompt .= "Student Answers: {$student_answers}\n";
        $prompt .= "Correct Answers: {$correct_answers}\n\n";
        
        $prompt .= "Provide:\n";
        $prompt .= "- Overall score (percentage)\n";
        $prompt .= "- Individual question scores\n";
        $prompt .= "- Detailed feedback for each answer\n";
        $prompt .= "- Suggestions for improvement\n";
        $prompt .= "- Constructive comments\n\n";
        
        $prompt .= "Be fair, encouraging, and provide specific feedback.";
        
        return $prompt;
    }
    
    /**
     * Make API request to OpenAI
     */
    private function make_api_request($prompt, $content_type = 'general') {
        $headers = array(
            'Authorization' => 'Bearer ' . $this->api_key,
            'Content-Type' => 'application/json'
        );
        
        $data = array(
            'model' => $this->model,
            'messages' => array(
                array(
                    'role' => 'system',
                    'content' => 'You are an expert educational AI assistant specializing in creating high-quality learning content, assessments, and providing personalized educational guidance.'
                ),
                array(
                    'role' => 'user',
                    'content' => $prompt
                )
            ),
            'max_tokens' => $this->get_max_tokens($content_type),
            'temperature' => 0.7,
            'top_p' => 1,
            'frequency_penalty' => 0,
            'presence_penalty' => 0
        );
        
        $response = wp_remote_post($this->api_url . '/chat/completions', array(
            'headers' => $headers,
            'body' => json_encode($data),
            'timeout' => 60
        ));
        
        if (is_wp_error($response)) {
            error_log('OpenAI API Error: ' . $response->get_error_message());
            return false;
        }
        
        $body = wp_remote_retrieve_body($response);
        $result = json_decode($body, true);
        
        if (isset($result['error'])) {
            error_log('OpenAI API Error: ' . $result['error']['message']);
            return false;
        }
        
        return $result;
    }
    
    /**
     * Get max tokens based on content type
     */
    private function get_max_tokens($content_type) {
        switch ($content_type) {
            case 'lesson':
                return 2000;
            case 'assessment':
                return 1500;
            case 'feedback':
                return 800;
            case 'tutoring':
                return 1000;
            case 'recommendation':
                return 1200;
            case 'grading':
                return 1000;
            default:
                return 1000;
        }
    }
    
    /**
     * Store generated content in database
     */
    private function store_generated_content($content_type, $prompt, $generated_content, $api_response) {
        global $wpdb;
        
        $data = array(
            'content_type' => $content_type,
            'prompt' => $prompt,
            'generated_content' => $generated_content,
            'accuracy_score' => $this->calculate_accuracy_score($api_response),
            'model_used' => $this->model,
            'tokens_used' => $api_response['usage']['total_tokens'] ?? 0,
            'cost' => $this->calculate_cost($api_response),
            'created_by' => get_current_user_id()
        );
        
        $wpdb->insert(
            $wpdb->prefix . 'ai_lms_ai_content',
            $data,
            array('%s', '%s', '%s', '%f', '%s', '%d', '%f', '%d')
        );
    }
    
    /**
     * Calculate accuracy score
     */
    private function calculate_accuracy_score($api_response) {
        // This is a simplified accuracy calculation
        // In a real implementation, you might use more sophisticated methods
        $tokens_used = $api_response['usage']['total_tokens'] ?? 0;
        $max_tokens = $api_response['usage']['max_tokens'] ?? 1000;
        
        // Higher accuracy for responses that use more tokens (more detailed)
        return min(1.0, ($tokens_used / $max_tokens) * 0.85 + 0.15);
    }
    
    /**
     * Calculate API cost
     */
    private function calculate_cost($api_response) {
        $tokens_used = $api_response['usage']['total_tokens'] ?? 0;
        
        // Approximate cost calculation for GPT-3.5-turbo
        // Input tokens: $0.0015 per 1K tokens
        // Output tokens: $0.002 per 1K tokens
        $input_tokens = $api_response['usage']['prompt_tokens'] ?? 0;
        $output_tokens = $api_response['usage']['completion_tokens'] ?? 0;
        
        $input_cost = ($input_tokens / 1000) * 0.0015;
        $output_cost = ($output_tokens / 1000) * 0.002;
        
        return $input_cost + $output_cost;
    }
    
    /**
     * Format generated content
     */
    private function format_content($content, $content_type) {
        switch ($content_type) {
            case 'lesson':
                return $this->format_lesson_content($content);
            case 'quiz':
                return $this->format_quiz_content($content);
            case 'assignment':
                return $this->format_assignment_content($content);
            default:
                return $content;
        }
    }
    
    /**
     * Format lesson content
     */
    private function format_lesson_content($content) {
        // Add HTML formatting for lesson content
        $content = nl2br($content);
        $content = str_replace(['**', '__'], ['<strong>', '</strong>'], $content);
        $content = str_replace(['*', '_'], ['<em>', '</em>'], $content);
        
        return $content;
    }
    
    /**
     * Format quiz content
     */
    private function format_quiz_content($content) {
        // Parse and format quiz questions
        return $this->parse_assessment_content($content);
    }
    
    /**
     * Format assignment content
     */
    private function format_assignment_content($content) {
        // Add HTML formatting for assignment content
        $content = nl2br($content);
        $content = str_replace(['**', '__'], ['<strong>', '</strong>'], $content);
        
        return $content;
    }
    
    /**
     * Parse assessment content
     */
    private function parse_assessment_content($content) {
        // Try to parse as JSON first
        $json_data = json_decode($content, true);
        
        if ($json_data && isset($json_data['questions'])) {
            return $json_data;
        }
        
        // Fallback to manual parsing
        return $this->manual_parse_assessment($content);
    }
    
    /**
     * Manual parsing of assessment content
     */
    private function manual_parse_assessment($content) {
        $questions = array();
        $lines = explode("\n", $content);
        $current_question = null;
        
        foreach ($lines as $line) {
            $line = trim($line);
            
            if (empty($line)) continue;
            
            // Check if this is a question number
            if (preg_match('/^\d+\./', $line)) {
                if ($current_question) {
                    $questions[] = $current_question;
                }
                
                $current_question = array(
                    'type' => 'multiple_choice',
                    'question' => preg_replace('/^\d+\.\s*/', '', $line),
                    'options' => array(),
                    'correct_answer' => '',
                    'explanation' => ''
                );
            } elseif ($current_question && preg_match('/^[A-D]\./', $line)) {
                $current_question['options'][] = preg_replace('/^[A-D]\.\s*/', '', $line);
            }
        }
        
        if ($current_question) {
            $questions[] = $current_question;
        }
        
        return array('questions' => $questions);
    }
    
    /**
     * Parse recommendations
     */
    private function parse_recommendations($content) {
        $recommendations = array();
        $lines = explode("\n", $content);
        
        foreach ($lines as $line) {
            $line = trim($line);
            if (preg_match('/^\d+\./', $line)) {
                $recommendations[] = preg_replace('/^\d+\.\s*/', '', $line);
            }
        }
        
        return $recommendations;
    }
    
    /**
     * Parse grading result
     */
    private function parse_grading_result($content) {
        // Extract score and feedback from grading response
        $result = array(
            'score' => 0,
            'feedback' => $content,
            'detailed_feedback' => array()
        );
        
        // Try to extract score
        if (preg_match('/(\d+)%/', $content, $matches)) {
            $result['score'] = intval($matches[1]);
        }
        
        return $result;
    }
    
    /**
     * Get API usage statistics
     */
    public function get_api_usage_stats() {
        global $wpdb;
        
        $stats = $wpdb->get_row(
            "SELECT 
                COUNT(*) as total_requests,
                SUM(tokens_used) as total_tokens,
                SUM(cost) as total_cost,
                AVG(accuracy_score) as avg_accuracy
             FROM " . $wpdb->prefix . "ai_lms_ai_content"
        );
        
        return $stats;
    }
    
    /**
     * Test API connection
     */
    public function test_api_connection() {
        $response = $this->make_api_request("Hello, this is a test message.", 'test');
        return $response !== false;
    }
} 