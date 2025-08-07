<?php
/**
 * AI-Powered Learning Management System - WordPress Configuration
 * 
 * This file contains the core WordPress configuration for the AI LMS system.
 */

// ** MySQL settings - You can get this info from your web host ** //
/** The name of the database for WordPress */
define( 'DB_NAME', 'ai_lms_db' );

/** MySQL database username */
define( 'DB_USER', 'root' );

/** MySQL database password */
define( 'DB_PASSWORD', '' );

/** MySQL hostname */
define( 'DB_HOST', 'localhost' );

/** Database Charset to use in creating database tables. */
define( 'DB_CHARSET', 'utf8mb4' );

/** The Database Collate type. Don't change this if in doubt. */
define( 'DB_COLLATE', '' );

// ** AI LMS Specific Settings ** //
define( 'AI_LMS_VERSION', '1.0.0' );
define( 'AI_LMS_PLUGIN_DIR', __DIR__ . '/wp-content/plugins/' );
define( 'AI_LMS_THEME_DIR', __DIR__ . '/wp-content/themes/' );

// OpenAI API Configuration
define( 'OPENAI_API_KEY', 'your_openai_api_key_here' );
define( 'OPENAI_API_URL', 'https://api.openai.com/v1' );

// ML Service Configuration
define( 'ML_SERVICE_URL', 'http://localhost:5000' );
define( 'ML_SERVICE_API_KEY', 'your_ml_service_key' );

// Analytics Configuration
define( 'ANALYTICS_ENABLED', true );
define( 'GAMIFICATION_ENABLED', true );

// Security Keys
define( 'AUTH_KEY',         'put your unique phrase here' );
define( 'SECURE_AUTH_KEY',  'put your unique phrase here' );
define( 'LOGGED_IN_KEY',    'put your unique phrase here' );
define( 'NONCE_KEY',        'put your unique phrase here' );
define( 'AUTH_SALT',        'put your unique phrase here' );
define( 'SECURE_AUTH_SALT', 'put your unique phrase here' );
define( 'LOGGED_IN_SALT',   'put your unique phrase here' );
define( 'NONCE_SALT',       'put your unique phrase here' );

// WordPress Table Prefix
$table_prefix = 'wp_';

// WordPress Debug Mode
define( 'WP_DEBUG', true );
define( 'WP_DEBUG_LOG', true );
define( 'WP_DEBUG_DISPLAY', false );

// Memory Limit for AI Operations
define( 'WP_MEMORY_LIMIT', '256M' );

// Custom Upload Directory
define( 'UPLOAD_PATH', '/wp-content/uploads/ai-lms/' );

// REST API Settings
define( 'REST_API_ENABLED', true );

// Multisite Configuration (if needed)
// define( 'WP_ALLOW_MULTISITE', true );

// SSL Configuration
define( 'FORCE_SSL_ADMIN', false );

// Auto-save and Revisions
define( 'AUTOSAVE_INTERVAL', 300 );
define( 'WP_POST_REVISIONS', 5 );

// Custom Content Directory
define( 'WP_CONTENT_DIR', __DIR__ . '/wp-content' );
define( 'WP_CONTENT_URL', 'http://localhost:8000/wp-content' );

// Plugin Directory
define( 'WP_PLUGIN_DIR', __DIR__ . '/wp-content/plugins' );
define( 'WP_PLUGIN_URL', 'http://localhost:8000/wp-content/plugins' );

// Theme Directory
define( 'WP_THEME_DIR', __DIR__ . '/wp-content/themes' );
define( 'WP_THEME_URL', 'http://localhost:8000/wp-content/themes' );

// Custom User Roles for AI LMS
define( 'AI_LMS_STUDENT_ROLE', 'ai_lms_student' );
define( 'AI_LMS_INSTRUCTOR_ROLE', 'ai_lms_instructor' );
define( 'AI_LMS_ADMIN_ROLE', 'ai_lms_administrator' );

// AI LMS Database Tables
define( 'AI_LMS_COURSES_TABLE', $table_prefix . 'ai_lms_courses' );
define( 'AI_LMS_ENROLLMENTS_TABLE', $table_prefix . 'ai_lms_enrollments' );
define( 'AI_LMS_PROGRESS_TABLE', $table_prefix . 'ai_lms_progress' );
define( 'AI_LMS_ASSESSMENTS_TABLE', $table_prefix . 'ai_lms_assessments' );
define( 'AI_LMS_ACHIEVEMENTS_TABLE', $table_prefix . 'ai_lms_achievements' );
define( 'AI_LMS_ANALYTICS_TABLE', $table_prefix . 'ai_lms_analytics' );

// Absolute path to the WordPress directory
if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

// Sets up WordPress vars and included files
require_once ABSPATH . 'wp-settings.php'; 