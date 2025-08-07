<?php
/**
 * Plugin Name: AI-Powered Learning Management System Core
 * Plugin URI: https://github.com/your-username/ai-lms
 * Description: Core functionality for AI-Powered Learning Management System with course management, AI integration, and analytics.
 * Version: 1.0.0
 * Author: Your Name
 * License: MIT
 * Text Domain: ai-lms-core
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

// Define plugin constants
define('AI_LMS_CORE_VERSION', '1.0.0');
define('AI_LMS_CORE_PLUGIN_URL', plugin_dir_url(__FILE__));
define('AI_LMS_CORE_PLUGIN_DIR', plugin_dir_path(__FILE__));
define('AI_LMS_CORE_PLUGIN_BASENAME', plugin_basename(__FILE__));

/**
 * Main AI LMS Core Plugin Class
 */
class AI_LMS_Core {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        $this->init_hooks();
        $this->load_dependencies();
    }
    
    /**
     * Initialize WordPress hooks
     */
    private function init_hooks() {
        add_action('init', array($this, 'init'));
        add_action('wp_enqueue_scripts', array($this, 'enqueue_scripts'));
        add_action('admin_enqueue_scripts', array($this, 'admin_enqueue_scripts'));
        add_action('wp_ajax_ai_lms_ajax', array($this, 'handle_ajax_requests'));
        add_action('wp_ajax_nopriv_ai_lms_ajax', array($this, 'handle_ajax_requests'));
        
        // Activation and deactivation hooks
        register_activation_hook(__FILE__, array($this, 'activate'));
        register_deactivation_hook(__FILE__, array($this, 'deactivate'));
    }
    
    /**
     * Load plugin dependencies
     */
    private function load_dependencies() {
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-database.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-courses.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-users.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-enrollments.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-progress.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-assessments.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-analytics.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-openai.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-ml-service.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'includes/class-ai-lms-rest-api.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'admin/class-ai-lms-admin.php';
        require_once AI_LMS_CORE_PLUGIN_DIR . 'public/class-ai-lms-public.php';
    }
    
    /**
     * Initialize the plugin
     */
    public function init() {
        // Initialize components
        $this->database = new AI_LMS_Database();
        $this->courses = new AI_LMS_Courses();
        $this->users = new AI_LMS_Users();
        $this->enrollments = new AI_LMS_Enrollments();
        $this->progress = new AI_LMS_Progress();
        $this->assessments = new AI_LMS_Assessments();
        $this->analytics = new AI_LMS_Analytics();
        $this->openai = new AI_LMS_OpenAI();
        $this->ml_service = new AI_LMS_ML_Service();
        $this->rest_api = new AI_LMS_REST_API();
        
        // Initialize admin and public
        if (is_admin()) {
            $this->admin = new AI_LMS_Admin();
        } else {
            $this->public = new AI_LMS_Public();
        }
        
        // Load text domain
        load_plugin_textdomain('ai-lms-core', false, dirname(plugin_basename(__FILE__)) . '/languages');
    }
    
    /**
     * Enqueue frontend scripts and styles
     */
    public function enqueue_scripts() {
        wp_enqueue_style('ai-lms-core-style', AI_LMS_CORE_PLUGIN_URL . 'assets/css/ai-lms-core.css', array(), AI_LMS_CORE_VERSION);
        wp_enqueue_script('ai-lms-core-script', AI_LMS_CORE_PLUGIN_URL . 'assets/js/ai-lms-core.js', array('jquery'), AI_LMS_CORE_VERSION, true);
        
        // Localize script for AJAX
        wp_localize_script('ai-lms-core-script', 'ai_lms_ajax', array(
            'ajax_url' => admin_url('admin-ajax.php'),
            'nonce' => wp_create_nonce('ai_lms_nonce'),
            'user_id' => get_current_user_id(),
            'is_logged_in' => is_user_logged_in()
        ));
    }
    
    /**
     * Enqueue admin scripts and styles
     */
    public function admin_enqueue_scripts($hook) {
        if (strpos($hook, 'ai-lms') !== false) {
            wp_enqueue_style('ai-lms-admin-style', AI_LMS_CORE_PLUGIN_URL . 'assets/css/ai-lms-admin.css', array(), AI_LMS_CORE_VERSION);
            wp_enqueue_script('ai-lms-admin-script', AI_LMS_CORE_PLUGIN_URL . 'assets/js/ai-lms-admin.js', array('jquery'), AI_LMS_CORE_VERSION, true);
            
            // Chart.js for analytics
            wp_enqueue_script('chart-js', 'https://cdn.jsdelivr.net/npm/chart.js', array(), '3.7.0', true);
        }
    }
    
    /**
     * Handle AJAX requests
     */
    public function handle_ajax_requests() {
        check_ajax_referer('ai_lms_nonce', 'nonce');
        
        $action = sanitize_text_field($_POST['action_type']);
        
        switch ($action) {
            case 'enroll_course':
                $this->handle_enroll_course();
                break;
            case 'update_progress':
                $this->handle_update_progress();
                break;
            case 'submit_assessment':
                $this->handle_submit_assessment();
                break;
            case 'get_recommendations':
                $this->handle_get_recommendations();
                break;
            case 'generate_content':
                $this->handle_generate_content();
                break;
            case 'get_analytics':
                $this->handle_get_analytics();
                break;
            default:
                wp_die('Invalid action');
        }
    }
    
    /**
     * Handle course enrollment
     */
    private function handle_enroll_course() {
        $course_id = intval($_POST['course_id']);
        $user_id = get_current_user_id();
        
        if (!$user_id) {
            wp_send_json_error('User not logged in');
        }
        
        $result = $this->enrollments->enroll_user($user_id, $course_id);
        
        if ($result) {
            wp_send_json_success('Successfully enrolled in course');
        } else {
            wp_send_json_error('Failed to enroll in course');
        }
    }
    
    /**
     * Handle progress update
     */
    private function handle_update_progress() {
        $course_id = intval($_POST['course_id']);
        $lesson_id = intval($_POST['lesson_id']);
        $progress = floatval($_POST['progress']);
        $user_id = get_current_user_id();
        
        $result = $this->progress->update_progress($user_id, $course_id, $lesson_id, $progress);
        
        if ($result) {
            wp_send_json_success('Progress updated');
        } else {
            wp_send_json_error('Failed to update progress');
        }
    }
    
    /**
     * Handle assessment submission
     */
    private function handle_submit_assessment() {
        $assessment_id = intval($_POST['assessment_id']);
        $answers = $_POST['answers'];
        $user_id = get_current_user_id();
        
        $result = $this->assessments->submit_assessment($user_id, $assessment_id, $answers);
        
        if ($result) {
            wp_send_json_success('Assessment submitted successfully');
        } else {
            wp_send_json_error('Failed to submit assessment');
        }
    }
    
    /**
     * Handle AI recommendations
     */
    private function handle_get_recommendations() {
        $user_id = get_current_user_id();
        
        $recommendations = $this->ml_service->get_course_recommendations($user_id);
        
        if ($recommendations) {
            wp_send_json_success($recommendations);
        } else {
            wp_send_json_error('Failed to get recommendations');
        }
    }
    
    /**
     * Handle AI content generation
     */
    private function handle_generate_content() {
        $prompt = sanitize_textarea_field($_POST['prompt']);
        $content_type = sanitize_text_field($_POST['content_type']);
        
        $generated_content = $this->openai->generate_content($prompt, $content_type);
        
        if ($generated_content) {
            wp_send_json_success($generated_content);
        } else {
            wp_send_json_error('Failed to generate content');
        }
    }
    
    /**
     * Handle analytics data
     */
    private function handle_get_analytics() {
        $user_id = get_current_user_id();
        $analytics_type = sanitize_text_field($_POST['analytics_type']);
        
        $analytics_data = $this->analytics->get_user_analytics($user_id, $analytics_type);
        
        if ($analytics_data) {
            wp_send_json_success($analytics_data);
        } else {
            wp_send_json_error('Failed to get analytics');
        }
    }
    
    /**
     * Plugin activation
     */
    public function activate() {
        // Create database tables
        $this->database->create_tables();
        
        // Create custom user roles
        $this->users->create_user_roles();
        
        // Set default options
        $this->set_default_options();
        
        // Flush rewrite rules
        flush_rewrite_rules();
    }
    
    /**
     * Plugin deactivation
     */
    public function deactivate() {
        // Remove custom user roles
        $this->users->remove_user_roles();
        
        // Flush rewrite rules
        flush_rewrite_rules();
    }
    
    /**
     * Set default plugin options
     */
    private function set_default_options() {
        $default_options = array(
            'ai_lms_version' => AI_LMS_CORE_VERSION,
            'openai_api_key' => '',
            'ml_service_url' => 'http://localhost:5000',
            'analytics_enabled' => true,
            'gamification_enabled' => true,
            'auto_grading_enabled' => true,
            'ai_content_generation_enabled' => true,
            'recommendation_algorithm' => 'collaborative_filtering',
            'assessment_accuracy_threshold' => 0.85,
            'max_courses_per_user' => 10,
            'progress_tracking_interval' => 300, // 5 minutes
            'analytics_retention_days' => 365,
            'achievement_badges_enabled' => true,
            'leaderboard_enabled' => true,
            'ai_tutoring_enabled' => true
        );
        
        foreach ($default_options as $key => $value) {
            if (get_option($key) === false) {
                update_option($key, $value);
            }
        }
    }
    
    /**
     * Get plugin instance
     */
    public static function get_plugin_instance() {
        return self::get_instance();
    }
}

// Initialize the plugin
function ai_lms_core_init() {
    return AI_LMS_Core::get_instance();
}

// Start the plugin
add_action('plugins_loaded', 'ai_lms_core_init');

// Global function to access plugin instance
function ai_lms_core() {
    return AI_LMS_Core::get_plugin_instance();
} 