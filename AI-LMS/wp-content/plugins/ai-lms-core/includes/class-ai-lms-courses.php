<?php
/**
 * AI LMS Courses Class
 * Handles course management functionality
 */

class AI_LMS_Courses {
    
    private $db;
    private $table_name;
    
    public function __construct() {
        global $wpdb;
        $this->db = $wpdb;
        $this->table_name = AI_LMS_COURSES_TABLE;
    }
    
    /**
     * Create a new course
     */
    public function create_course($data) {
        $defaults = array(
            'title' => '',
            'description' => '',
            'instructor_id' => get_current_user_id(),
            'category' => 'general',
            'difficulty_level' => 'beginner',
            'duration_hours' => 0,
            'price' => 0.00,
            'status' => 'draft',
            'ai_generated' => false,
            'ai_accuracy' => 0.0,
            'created_at' => current_time('mysql'),
            'updated_at' => current_time('mysql')
        );
        
        $data = wp_parse_args($data, $defaults);
        
        $result = $this->db->insert(
            $this->table_name,
            $data,
            array('%s', '%s', '%d', '%s', '%s', '%f', '%f', '%s', '%d', '%f', '%s', '%s')
        );
        
        if ($result) {
            return $this->db->insert_id;
        }
        
        return false;
    }
    
    /**
     * Get course by ID
     */
    public function get_course($course_id) {
        return $this->db->get_row(
            $this->db->prepare(
                "SELECT * FROM {$this->table_name} WHERE id = %d",
                $course_id
            ),
            ARRAY_A
        );
    }
    
    /**
     * Get all courses
     */
    public function get_courses($args = array()) {
        $defaults = array(
            'status' => 'published',
            'category' => '',
            'difficulty_level' => '',
            'instructor_id' => '',
            'limit' => 10,
            'offset' => 0,
            'orderby' => 'created_at',
            'order' => 'DESC'
        );
        
        $args = wp_parse_args($args, $defaults);
        
        $where = array('1=1');
        $values = array();
        
        if (!empty($args['status'])) {
            $where[] = 'status = %s';
            $values[] = $args['status'];
        }
        
        if (!empty($args['category'])) {
            $where[] = 'category = %s';
            $values[] = $args['category'];
        }
        
        if (!empty($args['difficulty_level'])) {
            $where[] = 'difficulty_level = %s';
            $values[] = $args['difficulty_level'];
        }
        
        if (!empty($args['instructor_id'])) {
            $where[] = 'instructor_id = %d';
            $values[] = $args['instructor_id'];
        }
        
        $where_clause = implode(' AND ', $where);
        
        $query = $this->db->prepare(
            "SELECT * FROM {$this->table_name} 
             WHERE {$where_clause} 
             ORDER BY {$args['orderby']} {$args['order']} 
             LIMIT %d OFFSET %d",
            array_merge($values, array($args['limit'], $args['offset']))
        );
        
        return $this->db->get_results($query, ARRAY_A);
    }
    
    /**
     * Update course
     */
    public function update_course($course_id, $data) {
        $data['updated_at'] = current_time('mysql');
        
        $result = $this->db->update(
            $this->table_name,
            $data,
            array('id' => $course_id),
            null,
            array('%d')
        );
        
        return $result !== false;
    }
    
    /**
     * Delete course
     */
    public function delete_course($course_id) {
        return $this->db->delete(
            $this->table_name,
            array('id' => $course_id),
            array('%d')
        );
    }
    
    /**
     * Get course statistics
     */
    public function get_course_stats($course_id) {
        $stats = array();
        
        // Get enrollment count
        $enrollment_count = $this->db->get_var($this->db->prepare(
            "SELECT COUNT(*) FROM " . AI_LMS_ENROLLMENTS_TABLE . " WHERE course_id = %d",
            $course_id
        ));
        
        // Get average progress
        $avg_progress = $this->db->get_var($this->db->prepare(
            "SELECT AVG(progress_percentage) FROM " . AI_LMS_PROGRESS_TABLE . " WHERE course_id = %d",
            $course_id
        ));
        
        // Get average assessment score
        $avg_score = $this->db->get_var($this->db->prepare(
            "SELECT AVG(score_percentage) FROM " . AI_LMS_ASSESSMENTS_TABLE . " WHERE course_id = %d",
            $course_id
        ));
        
        $stats['enrollment_count'] = intval($enrollment_count);
        $stats['avg_progress'] = round(floatval($avg_progress), 2);
        $stats['avg_score'] = round(floatval($avg_score), 2);
        
        return $stats;
    }
    
    /**
     * Get popular courses
     */
    public function get_popular_courses($limit = 5) {
        return $this->db->get_results($this->db->prepare(
            "SELECT c.*, COUNT(e.user_id) as enrollment_count 
             FROM {$this->table_name} c 
             LEFT JOIN " . AI_LMS_ENROLLMENTS_TABLE . " e ON c.id = e.course_id 
             WHERE c.status = 'published' 
             GROUP BY c.id 
             ORDER BY enrollment_count DESC 
             LIMIT %d",
            $limit
        ), ARRAY_A);
    }
    
    /**
     * Get courses by category
     */
    public function get_courses_by_category($category, $limit = 10) {
        return $this->get_courses(array(
            'category' => $category,
            'limit' => $limit
        ));
    }
    
    /**
     * Get courses by difficulty level
     */
    public function get_courses_by_difficulty($difficulty_level, $limit = 10) {
        return $this->get_courses(array(
            'difficulty_level' => $difficulty_level,
            'limit' => $limit
        ));
    }
    
    /**
     * Search courses
     */
    public function search_courses($search_term, $args = array()) {
        $defaults = array(
            'limit' => 10,
            'offset' => 0
        );
        
        $args = wp_parse_args($args, $defaults);
        
        $search_term = '%' . $this->db->esc_like($search_term) . '%';
        
        return $this->db->get_results($this->db->prepare(
            "SELECT * FROM {$this->table_name} 
             WHERE (title LIKE %s OR description LIKE %s) 
             AND status = 'published' 
             ORDER BY created_at DESC 
             LIMIT %d OFFSET %d",
            $search_term, $search_term, $args['limit'], $args['offset']
        ), ARRAY_A);
    }
    
    /**
     * Get course categories
     */
    public function get_categories() {
        return $this->db->get_col(
            "SELECT DISTINCT category FROM {$this->table_name} WHERE status = 'published' ORDER BY category"
        );
    }
    
    /**
     * Get difficulty levels
     */
    public function get_difficulty_levels() {
        return array('beginner', 'intermediate', 'advanced');
    }
    
    /**
     * Generate AI course content
     */
    public function generate_ai_content($course_id, $content_type, $prompt = '') {
        // Get course data
        $course = $this->get_course($course_id);
        if (!$course) {
            return false;
        }
        
        // Initialize OpenAI service
        $openai_service = new AI_LMS_OpenAI();
        
        // Generate content based on type
        switch ($content_type) {
            case 'lesson':
                $generated_content = $openai_service->generate_course_content(
                    $course['title'],
                    'lesson',
                    $course['difficulty_level'],
                    $prompt
                );
                break;
                
            case 'quiz':
                $generated_content = $openai_service->generate_assessment_questions(
                    $course['title'],
                    'multiple_choice',
                    $course['difficulty_level'],
                    5
                );
                break;
                
            case 'assessment':
                $generated_content = $openai_service->generate_assessment_questions(
                    $course['title'],
                    'essay',
                    $course['difficulty_level'],
                    3
                );
                break;
                
            default:
                return false;
        }
        
        if ($generated_content) {
            // Update course with AI generation info
            $this->update_course($course_id, array(
                'ai_generated' => true,
                'ai_accuracy' => $generated_content['cost_estimate'] ?? 0.0
            ));
            
            return $generated_content;
        }
        
        return false;
    }
    
    /**
     * Get course recommendations for user
     */
    public function get_recommendations_for_user($user_id, $limit = 5) {
        // Get user preferences
        $user_data = $this->db->get_row($this->db->prepare(
            "SELECT * FROM " . AI_LMS_USERS_TABLE . " WHERE user_id = %d",
            $user_id
        ), ARRAY_A);
        
        if (!$user_data) {
            // Return popular courses for new users
            return $this->get_popular_courses($limit);
        }
        
        // Get user's learning history
        $user_enrollments = $this->db->get_results($this->db->prepare(
            "SELECT c.category, c.difficulty_level 
             FROM " . AI_LMS_ENROLLMENTS_TABLE . " e 
             JOIN {$this->table_name} c ON e.course_id = c.id 
             WHERE e.user_id = %d",
            $user_id
        ), ARRAY_A);
        
        if (empty($user_enrollments)) {
            return $this->get_popular_courses($limit);
        }
        
        // Analyze user preferences
        $categories = array_count_values(array_column($user_enrollments, 'category'));
        $difficulty_levels = array_count_values(array_column($user_enrollments, 'difficulty_level'));
        
        $preferred_category = array_keys($categories, max($categories))[0];
        $preferred_difficulty = array_keys($difficulty_levels, max($difficulty_levels))[0];
        
        // Get recommended courses
        $recommendations = $this->db->get_results($this->db->prepare(
            "SELECT c.*, COUNT(e.user_id) as enrollment_count 
             FROM {$this->table_name} c 
             LEFT JOIN " . AI_LMS_ENROLLMENTS_TABLE . " e ON c.id = e.course_id 
             WHERE c.status = 'published' 
             AND c.category = %s 
             AND c.difficulty_level = %s 
             AND c.id NOT IN (
                 SELECT course_id FROM " . AI_LMS_ENROLLMENTS_TABLE . " WHERE user_id = %d
             ) 
             GROUP BY c.id 
             ORDER BY enrollment_count DESC, c.created_at DESC 
             LIMIT %d",
            $preferred_category, $preferred_difficulty, $user_id, $limit
        ), ARRAY_A);
        
        // If not enough recommendations, add popular courses
        if (count($recommendations) < $limit) {
            $additional_courses = $this->get_popular_courses($limit - count($recommendations));
            $recommendations = array_merge($recommendations, $additional_courses);
        }
        
        return array_slice($recommendations, 0, $limit);
    }
    
    /**
     * Get course analytics
     */
    public function get_course_analytics($course_id) {
        $analytics = array();
        
        // Enrollment trends
        $enrollment_trends = $this->db->get_results($this->db->prepare(
            "SELECT DATE(enrolled_at) as date, COUNT(*) as enrollments 
             FROM " . AI_LMS_ENROLLMENTS_TABLE . " 
             WHERE course_id = %d 
             GROUP BY DATE(enrolled_at) 
             ORDER BY date DESC 
             LIMIT 30",
            $course_id
        ), ARRAY_A);
        
        // Progress distribution
        $progress_distribution = $this->db->get_results($this->db->prepare(
            "SELECT 
                CASE 
                    WHEN progress_percentage < 25 THEN '0-25%'
                    WHEN progress_percentage < 50 THEN '25-50%'
                    WHEN progress_percentage < 75 THEN '50-75%'
                    WHEN progress_percentage < 100 THEN '75-99%'
                    ELSE '100%'
                END as progress_range,
                COUNT(*) as student_count
             FROM " . AI_LMS_PROGRESS_TABLE . " 
             WHERE course_id = %d 
             GROUP BY progress_range",
            $course_id
        ), ARRAY_A);
        
        // Assessment performance
        $assessment_performance = $this->db->get_results($this->db->prepare(
            "SELECT 
                AVG(score_percentage) as avg_score,
                MIN(score_percentage) as min_score,
                MAX(score_percentage) as max_score,
                COUNT(*) as total_assessments
             FROM " . AI_LMS_ASSESSMENTS_TABLE . " 
             WHERE course_id = %d",
            $course_id
        ), ARRAY_A);
        
        $analytics['enrollment_trends'] = $enrollment_trends;
        $analytics['progress_distribution'] = $progress_distribution;
        $analytics['assessment_performance'] = $assessment_performance[0] ?? array();
        
        return $analytics;
    }
    
    /**
     * Validate course data
     */
    public function validate_course_data($data) {
        $errors = array();
        
        if (empty($data['title'])) {
            $errors[] = 'Course title is required';
        }
        
        if (empty($data['description'])) {
            $errors[] = 'Course description is required';
        }
        
        if (!in_array($data['difficulty_level'], $this->get_difficulty_levels())) {
            $errors[] = 'Invalid difficulty level';
        }
        
        if (!is_numeric($data['duration_hours']) || $data['duration_hours'] < 0) {
            $errors[] = 'Duration must be a positive number';
        }
        
        if (!is_numeric($data['price']) || $data['price'] < 0) {
            $errors[] = 'Price must be a positive number';
        }
        
        return $errors;
    }
    
    /**
     * Get course completion rate
     */
    public function get_completion_rate($course_id) {
        $total_enrollments = $this->db->get_var($this->db->prepare(
            "SELECT COUNT(*) FROM " . AI_LMS_ENROLLMENTS_TABLE . " WHERE course_id = %d",
            $course_id
        ));
        
        $completed_enrollments = $this->db->get_var($this->db->prepare(
            "SELECT COUNT(DISTINCT user_id) 
             FROM " . AI_LMS_PROGRESS_TABLE . " 
             WHERE course_id = %d AND progress_percentage >= 100",
            $course_id
        ));
        
        if ($total_enrollments > 0) {
            return round(($completed_enrollments / $total_enrollments) * 100, 2);
        }
        
        return 0;
    }
    
    /**
     * Get instructor courses
     */
    public function get_instructor_courses($instructor_id, $args = array()) {
        $args['instructor_id'] = $instructor_id;
        return $this->get_courses($args);
    }
    
    /**
     * Get course count by status
     */
    public function get_course_count_by_status() {
        return $this->db->get_results(
            "SELECT status, COUNT(*) as count 
             FROM {$this->table_name} 
             GROUP BY status",
            ARRAY_A
        );
    }
    
    /**
     * Get course count by category
     */
    public function get_course_count_by_category() {
        return $this->db->get_results(
            "SELECT category, COUNT(*) as count 
             FROM {$this->table_name} 
             WHERE status = 'published' 
             GROUP BY category 
             ORDER BY count DESC",
            ARRAY_A
        );
    }
    
    /**
     * Get course count by difficulty
     */
    public function get_course_count_by_difficulty() {
        return $this->db->get_results(
            "SELECT difficulty_level, COUNT(*) as count 
             FROM {$this->table_name} 
             WHERE status = 'published' 
             GROUP BY difficulty_level 
             ORDER BY difficulty_level",
            ARRAY_A
        );
    }
} 