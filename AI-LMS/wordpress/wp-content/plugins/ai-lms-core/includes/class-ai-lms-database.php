<?php
/**
 * AI LMS Database Class
 * 
 * Handles all database operations for the AI LMS system
 */

if (!defined('ABSPATH')) {
    exit;
}

class AI_LMS_Database {
    
    private $wpdb;
    
    public function __construct() {
        global $wpdb;
        $this->wpdb = $wpdb;
    }
    
    /**
     * Create all AI LMS database tables
     */
    public function create_tables() {
        $this->create_courses_table();
        $this->create_enrollments_table();
        $this->create_progress_table();
        $this->create_assessments_table();
        $this->create_achievements_table();
        $this->create_analytics_table();
        $this->create_ai_content_table();
        $this->create_recommendations_table();
        $this->create_gamification_table();
    }
    
    /**
     * Create courses table
     */
    private function create_courses_table() {
        $table_name = AI_LMS_COURSES_TABLE;
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            title varchar(255) NOT NULL,
            description longtext,
            instructor_id bigint(20) unsigned NOT NULL,
            category varchar(100),
            difficulty_level enum('beginner', 'intermediate', 'advanced') DEFAULT 'beginner',
            duration int(11) DEFAULT 0,
            price decimal(10,2) DEFAULT 0.00,
            status enum('draft', 'published', 'archived') DEFAULT 'draft',
            ai_generated tinyint(1) DEFAULT 0,
            ai_accuracy decimal(5,2) DEFAULT 0.00,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            KEY instructor_id (instructor_id),
            KEY status (status),
            KEY category (category),
            KEY difficulty_level (difficulty_level)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create enrollments table
     */
    private function create_enrollments_table() {
        $table_name = AI_LMS_ENROLLMENTS_TABLE;
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            user_id bigint(20) unsigned NOT NULL,
            course_id bigint(20) unsigned NOT NULL,
            enrollment_date datetime DEFAULT CURRENT_TIMESTAMP,
            completion_date datetime NULL,
            status enum('enrolled', 'in_progress', 'completed', 'dropped') DEFAULT 'enrolled',
            progress_percentage decimal(5,2) DEFAULT 0.00,
            ai_recommendation_score decimal(5,2) DEFAULT 0.00,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            UNIQUE KEY user_course (user_id, course_id),
            KEY user_id (user_id),
            KEY course_id (course_id),
            KEY status (status)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create progress table
     */
    private function create_progress_table() {
        $table_name = AI_LMS_PROGRESS_TABLE;
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            user_id bigint(20) unsigned NOT NULL,
            course_id bigint(20) unsigned NOT NULL,
            lesson_id bigint(20) unsigned NOT NULL,
            progress_percentage decimal(5,2) DEFAULT 0.00,
            time_spent int(11) DEFAULT 0,
            completed_at datetime NULL,
            ai_learning_path_id bigint(20) unsigned NULL,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            UNIQUE KEY user_course_lesson (user_id, course_id, lesson_id),
            KEY user_id (user_id),
            KEY course_id (course_id),
            KEY lesson_id (lesson_id)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create assessments table
     */
    private function create_assessments_table() {
        $table_name = AI_LMS_ASSESSMENTS_TABLE;
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            course_id bigint(20) unsigned NOT NULL,
            title varchar(255) NOT NULL,
            description longtext,
            assessment_type enum('quiz', 'assignment', 'exam', 'project') DEFAULT 'quiz',
            questions longtext,
            answers longtext,
            ai_generated tinyint(1) DEFAULT 0,
            ai_accuracy decimal(5,2) DEFAULT 0.00,
            time_limit int(11) DEFAULT 0,
            passing_score decimal(5,2) DEFAULT 70.00,
            max_attempts int(11) DEFAULT 1,
            status enum('draft', 'published', 'archived') DEFAULT 'draft',
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            KEY course_id (course_id),
            KEY assessment_type (assessment_type),
            KEY status (status)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create achievements table
     */
    private function create_achievements_table() {
        $table_name = AI_LMS_ACHIEVEMENTS_TABLE;
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            user_id bigint(20) unsigned NOT NULL,
            achievement_type enum('badge', 'certificate', 'milestone', 'streak') DEFAULT 'badge',
            title varchar(255) NOT NULL,
            description longtext,
            icon_url varchar(255),
            points int(11) DEFAULT 0,
            ai_recommended tinyint(1) DEFAULT 0,
            earned_at datetime DEFAULT CURRENT_TIMESTAMP,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            KEY user_id (user_id),
            KEY achievement_type (achievement_type),
            KEY earned_at (earned_at)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create analytics table
     */
    private function create_analytics_table() {
        $table_name = AI_LMS_ANALYTICS_TABLE;
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            user_id bigint(20) unsigned NOT NULL,
            metric_name varchar(100) NOT NULL,
            metric_value decimal(10,4) NOT NULL,
            metric_type enum('performance', 'engagement', 'progress', 'prediction') DEFAULT 'performance',
            ai_predicted tinyint(1) DEFAULT 0,
            confidence_score decimal(5,2) DEFAULT 0.00,
            recorded_at datetime DEFAULT CURRENT_TIMESTAMP,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            KEY user_id (user_id),
            KEY metric_name (metric_name),
            KEY metric_type (metric_type),
            KEY recorded_at (recorded_at)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create AI content table
     */
    private function create_ai_content_table() {
        $table_name = $this->wpdb->prefix . 'ai_lms_ai_content';
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            content_type enum('lesson', 'quiz', 'assignment', 'feedback') DEFAULT 'lesson',
            prompt text NOT NULL,
            generated_content longtext NOT NULL,
            accuracy_score decimal(5,2) DEFAULT 0.00,
            model_used varchar(100) DEFAULT 'gpt-3.5-turbo',
            tokens_used int(11) DEFAULT 0,
            cost decimal(10,4) DEFAULT 0.0000,
            created_by bigint(20) unsigned NOT NULL,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            KEY content_type (content_type),
            KEY created_by (created_by),
            KEY created_at (created_at)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create recommendations table
     */
    private function create_recommendations_table() {
        $table_name = $this->wpdb->prefix . 'ai_lms_recommendations';
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            user_id bigint(20) unsigned NOT NULL,
            course_id bigint(20) unsigned NOT NULL,
            recommendation_score decimal(5,2) NOT NULL,
            algorithm_used varchar(100) DEFAULT 'collaborative_filtering',
            reason text,
            is_clicked tinyint(1) DEFAULT 0,
            clicked_at datetime NULL,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            UNIQUE KEY user_course_rec (user_id, course_id),
            KEY user_id (user_id),
            KEY course_id (course_id),
            KEY recommendation_score (recommendation_score)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Create gamification table
     */
    private function create_gamification_table() {
        $table_name = $this->wpdb->prefix . 'ai_lms_gamification';
        
        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
            user_id bigint(20) unsigned NOT NULL,
            total_points int(11) DEFAULT 0,
            level int(11) DEFAULT 1,
            experience_points int(11) DEFAULT 0,
            streak_days int(11) DEFAULT 0,
            badges_earned int(11) DEFAULT 0,
            certificates_earned int(11) DEFAULT 0,
            leaderboard_position int(11) DEFAULT 0,
            ai_learning_path_id bigint(20) unsigned NULL,
            last_activity datetime DEFAULT CURRENT_TIMESTAMP,
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            UNIQUE KEY user_id (user_id),
            KEY total_points (total_points),
            KEY level (level),
            KEY leaderboard_position (leaderboard_position)
        ) " . $this->wpdb->get_charset_collate();
        
        $this->wpdb->query($sql);
    }
    
    /**
     * Insert course data
     */
    public function insert_course($data) {
        $defaults = array(
            'title' => '',
            'description' => '',
            'instructor_id' => 0,
            'category' => '',
            'difficulty_level' => 'beginner',
            'duration' => 0,
            'price' => 0.00,
            'status' => 'draft',
            'ai_generated' => 0,
            'ai_accuracy' => 0.00
        );
        
        $data = wp_parse_args($data, $defaults);
        
        $result = $this->wpdb->insert(
            AI_LMS_COURSES_TABLE,
            $data,
            array('%s', '%s', '%d', '%s', '%s', '%d', '%f', '%s', '%d', '%f')
        );
        
        return $result ? $this->wpdb->insert_id : false;
    }
    
    /**
     * Get course by ID
     */
    public function get_course($course_id) {
        return $this->wpdb->get_row(
            $this->wpdb->prepare(
                "SELECT * FROM " . AI_LMS_COURSES_TABLE . " WHERE id = %d",
                $course_id
            )
        );
    }
    
    /**
     * Get all courses
     */
    public function get_courses($args = array()) {
        $defaults = array(
            'status' => 'published',
            'limit' => 10,
            'offset' => 0,
            'orderby' => 'created_at',
            'order' => 'DESC'
        );
        
        $args = wp_parse_args($args, $defaults);
        
        $sql = "SELECT * FROM " . AI_LMS_COURSES_TABLE . " WHERE status = %s";
        $sql .= " ORDER BY " . esc_sql($args['orderby']) . " " . esc_sql($args['order']);
        $sql .= " LIMIT %d OFFSET %d";
        
        return $this->wpdb->get_results(
            $this->wpdb->prepare($sql, $args['status'], $args['limit'], $args['offset'])
        );
    }
    
    /**
     * Insert enrollment
     */
    public function insert_enrollment($user_id, $course_id, $ai_score = 0.00) {
        $data = array(
            'user_id' => $user_id,
            'course_id' => $course_id,
            'ai_recommendation_score' => $ai_score
        );
        
        $result = $this->wpdb->insert(
            AI_LMS_ENROLLMENTS_TABLE,
            $data,
            array('%d', '%d', '%f')
        );
        
        return $result ? $this->wpdb->insert_id : false;
    }
    
    /**
     * Update enrollment progress
     */
    public function update_enrollment_progress($user_id, $course_id, $progress) {
        return $this->wpdb->update(
            AI_LMS_ENROLLMENTS_TABLE,
            array('progress_percentage' => $progress),
            array('user_id' => $user_id, 'course_id' => $course_id),
            array('%f'),
            array('%d', '%d')
        );
    }
    
    /**
     * Get user enrollments
     */
    public function get_user_enrollments($user_id) {
        return $this->wpdb->get_results(
            $this->wpdb->prepare(
                "SELECT e.*, c.title, c.description, c.difficulty_level 
                 FROM " . AI_LMS_ENROLLMENTS_TABLE . " e
                 JOIN " . AI_LMS_COURSES_TABLE . " c ON e.course_id = c.id
                 WHERE e.user_id = %d
                 ORDER BY e.enrollment_date DESC",
                $user_id
            )
        );
    }
    
    /**
     * Insert progress record
     */
    public function insert_progress($user_id, $course_id, $lesson_id, $progress, $time_spent = 0) {
        $data = array(
            'user_id' => $user_id,
            'course_id' => $course_id,
            'lesson_id' => $lesson_id,
            'progress_percentage' => $progress,
            'time_spent' => $time_spent
        );
        
        $result = $this->wpdb->insert(
            AI_LMS_PROGRESS_TABLE,
            $data,
            array('%d', '%d', '%d', '%f', '%d')
        );
        
        return $result ? $this->wpdb->insert_id : false;
    }
    
    /**
     * Update progress record
     */
    public function update_progress($user_id, $course_id, $lesson_id, $progress, $time_spent = 0) {
        return $this->wpdb->update(
            AI_LMS_PROGRESS_TABLE,
            array(
                'progress_percentage' => $progress,
                'time_spent' => $time_spent,
                'updated_at' => current_time('mysql')
            ),
            array(
                'user_id' => $user_id,
                'course_id' => $course_id,
                'lesson_id' => $lesson_id
            ),
            array('%f', '%d', '%s'),
            array('%d', '%d', '%d')
        );
    }
    
    /**
     * Insert analytics record
     */
    public function insert_analytics($user_id, $metric_name, $metric_value, $metric_type = 'performance', $ai_predicted = 0) {
        $data = array(
            'user_id' => $user_id,
            'metric_name' => $metric_name,
            'metric_value' => $metric_value,
            'metric_type' => $metric_type,
            'ai_predicted' => $ai_predicted
        );
        
        $result = $this->wpdb->insert(
            AI_LMS_ANALYTICS_TABLE,
            $data,
            array('%d', '%s', '%f', '%s', '%d')
        );
        
        return $result ? $this->wpdb->insert_id : false;
    }
    
    /**
     * Get user analytics
     */
    public function get_user_analytics($user_id, $metric_type = null, $limit = 100) {
        $sql = "SELECT * FROM " . AI_LMS_ANALYTICS_TABLE . " WHERE user_id = %d";
        $params = array($user_id);
        
        if ($metric_type) {
            $sql .= " AND metric_type = %s";
            $params[] = $metric_type;
        }
        
        $sql .= " ORDER BY recorded_at DESC LIMIT %d";
        $params[] = $limit;
        
        return $this->wpdb->get_results(
            $this->wpdb->prepare($sql, ...$params)
        );
    }
    
    /**
     * Insert achievement
     */
    public function insert_achievement($user_id, $achievement_type, $title, $description, $points = 0, $ai_recommended = 0) {
        $data = array(
            'user_id' => $user_id,
            'achievement_type' => $achievement_type,
            'title' => $title,
            'description' => $description,
            'points' => $points,
            'ai_recommended' => $ai_recommended
        );
        
        $result = $this->wpdb->insert(
            AI_LMS_ACHIEVEMENTS_TABLE,
            $data,
            array('%d', '%s', '%s', '%s', '%d', '%d')
        );
        
        return $result ? $this->wpdb->insert_id : false;
    }
    
    /**
     * Get user achievements
     */
    public function get_user_achievements($user_id) {
        return $this->wpdb->get_results(
            $this->wpdb->prepare(
                "SELECT * FROM " . AI_LMS_ACHIEVEMENTS_TABLE . " 
                 WHERE user_id = %d 
                 ORDER BY earned_at DESC",
                $user_id
            )
        );
    }
    
    /**
     * Insert recommendation
     */
    public function insert_recommendation($user_id, $course_id, $score, $algorithm = 'collaborative_filtering', $reason = '') {
        $data = array(
            'user_id' => $user_id,
            'course_id' => $course_id,
            'recommendation_score' => $score,
            'algorithm_used' => $algorithm,
            'reason' => $reason
        );
        
        $result = $this->wpdb->insert(
            $this->wpdb->prefix . 'ai_lms_recommendations',
            $data,
            array('%d', '%d', '%f', '%s', '%s')
        );
        
        return $result ? $this->wpdb->insert_id : false;
    }
    
    /**
     * Get user recommendations
     */
    public function get_user_recommendations($user_id, $limit = 10) {
        return $this->wpdb->get_results(
            $this->wpdb->prepare(
                "SELECT r.*, c.title, c.description, c.difficulty_level 
                 FROM " . $this->wpdb->prefix . "ai_lms_recommendations r
                 JOIN " . AI_LMS_COURSES_TABLE . " c ON r.course_id = c.id
                 WHERE r.user_id = %d AND c.status = 'published'
                 ORDER BY r.recommendation_score DESC
                 LIMIT %d",
                $user_id,
                $limit
            )
        );
    }
    
    /**
     * Update gamification data
     */
    public function update_gamification($user_id, $data) {
        $existing = $this->wpdb->get_row(
            $this->wpdb->prepare(
                "SELECT id FROM " . $this->wpdb->prefix . "ai_lms_gamification WHERE user_id = %d",
                $user_id
            )
        );
        
        if ($existing) {
            return $this->wpdb->update(
                $this->wpdb->prefix . 'ai_lms_gamification',
                $data,
                array('user_id' => $user_id),
                array('%d', '%d', '%d', '%d', '%d', '%d', '%d', '%d', '%s'),
                array('%d')
            );
        } else {
            $data['user_id'] = $user_id;
            return $this->wpdb->insert(
                $this->wpdb->prefix . 'ai_lms_gamification',
                $data,
                array('%d', '%d', '%d', '%d', '%d', '%d', '%d', '%d', '%d', '%s')
            );
        }
    }
    
    /**
     * Get leaderboard data
     */
    public function get_leaderboard($limit = 50) {
        return $this->wpdb->get_results(
            $this->wpdb->prepare(
                "SELECT g.*, u.display_name 
                 FROM " . $this->wpdb->prefix . "ai_lms_gamification g
                 JOIN " . $this->wpdb->users . " u ON g.user_id = u.ID
                 ORDER BY g.total_points DESC, g.level DESC
                 LIMIT %d",
                $limit
            )
        );
    }
    
    /**
     * Clean old analytics data
     */
    public function clean_old_analytics($days = 365) {
        return $this->wpdb->query(
            $this->wpdb->prepare(
                "DELETE FROM " . AI_LMS_ANALYTICS_TABLE . " 
                 WHERE recorded_at < DATE_SUB(NOW(), INTERVAL %d DAY)",
                $days
            )
        );
    }
    
    /**
     * Get database statistics
     */
    public function get_stats() {
        $stats = array();
        
        $stats['total_courses'] = $this->wpdb->get_var("SELECT COUNT(*) FROM " . AI_LMS_COURSES_TABLE);
        $stats['total_enrollments'] = $this->wpdb->get_var("SELECT COUNT(*) FROM " . AI_LMS_ENROLLMENTS_TABLE);
        $stats['total_users'] = $this->wpdb->get_var("SELECT COUNT(DISTINCT user_id) FROM " . AI_LMS_ENROLLMENTS_TABLE);
        $stats['total_achievements'] = $this->wpdb->get_var("SELECT COUNT(*) FROM " . AI_LMS_ACHIEVEMENTS_TABLE);
        $stats['ai_generated_content'] = $this->wpdb->get_var("SELECT COUNT(*) FROM " . AI_LMS_COURSES_TABLE . " WHERE ai_generated = 1");
        
        return $stats;
    }
} 