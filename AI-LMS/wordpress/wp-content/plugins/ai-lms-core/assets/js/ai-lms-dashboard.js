/**
 * AI LMS Dashboard - Main JavaScript File
 * React-based dashboard with analytics, recommendations, and gamification
 */

// Dashboard React Component
class AILMSDashboard extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            userData: null,
            analytics: {},
            recommendations: [],
            achievements: [],
            leaderboard: [],
            loading: true,
            activeTab: 'overview'
        };
    }

    componentDidMount() {
        this.loadDashboardData();
    }

    async loadDashboardData() {
        try {
            // Load user data
            const userData = await this.getUserData();
            
            // Load analytics
            const analytics = await this.getAnalytics();
            
            // Load recommendations
            const recommendations = await this.getRecommendations();
            
            // Load achievements
            const achievements = await this.getAchievements();
            
            // Load leaderboard
            const leaderboard = await this.getLeaderboard();

            this.setState({
                userData,
                analytics,
                recommendations,
                achievements,
                leaderboard,
                loading: false
            });
        } catch (error) {
            console.error('Error loading dashboard data:', error);
            this.setState({ loading: false });
        }
    }

    async getUserData() {
        const response = await fetch('/wp-admin/admin-ajax.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                action: 'ai_lms_ajax',
                action_type: 'get_user_data',
                nonce: ai_lms_ajax.nonce
            })
        });
        return await response.json();
    }

    async getAnalytics() {
        const response = await fetch('/wp-admin/admin-ajax.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                action: 'ai_lms_ajax',
                action_type: 'get_analytics',
                analytics_type: 'all',
                nonce: ai_lms_ajax.nonce
            })
        });
        return await response.json();
    }

    async getRecommendations() {
        const response = await fetch('/wp-admin/admin-ajax.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                action: 'ai_lms_ajax',
                action_type: 'get_recommendations',
                nonce: ai_lms_ajax.nonce
            })
        });
        return await response.json();
    }

    async getAchievements() {
        const response = await fetch('/wp-admin/admin-ajax.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                action: 'ai_lms_ajax',
                action_type: 'get_achievements',
                nonce: ai_lms_ajax.nonce
            })
        });
        return await response.json();
    }

    async getLeaderboard() {
        const response = await fetch('/wp-admin/admin-ajax.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                action: 'ai_lms_ajax',
                action_type: 'get_leaderboard',
                nonce: ai_lms_ajax.nonce
            })
        });
        return await response.json();
    }

    render() {
        const { loading, activeTab, userData, analytics, recommendations, achievements, leaderboard } = this.state;

        if (loading) {
            return <div className="ai-lms-loading">Loading AI LMS Dashboard...</div>;
        }

        return (
            <div className="ai-lms-dashboard">
                <header className="ai-lms-header">
                    <h1>AI-Powered Learning Dashboard</h1>
                    <div className="ai-lms-user-info">
                        <span>Welcome, {userData?.display_name || 'Student'}!</span>
                        <div className="ai-lms-level">
                            Level {userData?.level || 1}
                        </div>
                    </div>
                </header>

                <nav className="ai-lms-nav">
                    <button 
                        className={activeTab === 'overview' ? 'active' : ''}
                        onClick={() => this.setState({ activeTab: 'overview' })}
                    >
                        Overview
                    </button>
                    <button 
                        className={activeTab === 'analytics' ? 'active' : ''}
                        onClick={() => this.setState({ activeTab: 'analytics' })}
                    >
                        Analytics
                    </button>
                    <button 
                        className={activeTab === 'recommendations' ? 'active' : ''}
                        onClick={() => this.setState({ activeTab: 'recommendations' })}
                    >
                        AI Recommendations
                    </button>
                    <button 
                        className={activeTab === 'achievements' ? 'active' : ''}
                        onClick={() => this.setState({ activeTab: 'achievements' })}
                    >
                        Achievements
                    </button>
                    <button 
                        className={activeTab === 'leaderboard' ? 'active' : ''}
                        onClick={() => this.setState({ activeTab: 'leaderboard' })}
                    >
                        Leaderboard
                    </button>
                </nav>

                <main className="ai-lms-content">
                    {activeTab === 'overview' && (
                        <DashboardOverview 
                            userData={userData}
                            analytics={analytics}
                            recommendations={recommendations}
                            achievements={achievements}
                        />
                    )}
                    {activeTab === 'analytics' && (
                        <AnalyticsDashboard analytics={analytics} />
                    )}
                    {activeTab === 'recommendations' && (
                        <RecommendationsPanel recommendations={recommendations} />
                    )}
                    {activeTab === 'achievements' && (
                        <AchievementsPanel achievements={achievements} />
                    )}
                    {activeTab === 'leaderboard' && (
                        <LeaderboardPanel leaderboard={leaderboard} />
                    )}
                </main>
            </div>
        );
    }
}

// Dashboard Overview Component
class DashboardOverview extends React.Component {
    componentDidMount() {
        this.renderCharts();
    }

    componentDidUpdate() {
        this.renderCharts();
    }

    renderCharts() {
        this.renderProgressChart();
        this.renderEngagementChart();
        this.renderPerformanceChart();
    }

    renderProgressChart() {
        const ctx = document.getElementById('progressChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Completed', 'In Progress', 'Not Started'],
                datasets: [{
                    data: [65, 25, 10],
                    backgroundColor: ['#4CAF50', '#FF9800', '#F44336']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    },
                    title: {
                        display: true,
                        text: 'Course Progress'
                    }
                }
            }
        });
    }

    renderEngagementChart() {
        const ctx = document.getElementById('engagementChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [{
                    label: 'Study Time (hours)',
                    data: [2, 3, 1.5, 4, 2.5, 3.5, 2],
                    borderColor: '#2196F3',
                    backgroundColor: 'rgba(33, 150, 243, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Weekly Engagement'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    renderPerformanceChart() {
        const ctx = document.getElementById('performanceChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Course 1', 'Course 2', 'Course 3', 'Course 4', 'Course 5'],
                datasets: [{
                    label: 'Performance Score',
                    data: [85, 92, 78, 88, 95],
                    backgroundColor: '#9C27B0'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Course Performance'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }

    render() {
        const { userData, analytics, recommendations, achievements } = this.props;

        return (
            <div className="dashboard-overview">
                <div className="overview-stats">
                    <div className="stat-card">
                        <h3>Overall Progress</h3>
                        <div className="stat-value">75%</div>
                        <div className="stat-label">Courses Completed</div>
                    </div>
                    <div className="stat-card">
                        <h3>Engagement Score</h3>
                        <div className="stat-value">8.5/10</div>
                        <div className="stat-label">Weekly Average</div>
                    </div>
                    <div className="stat-card">
                        <h3>Performance</h3>
                        <div className="stat-value">87%</div>
                        <div className="stat-label">Average Score</div>
                    </div>
                    <div className="stat-card">
                        <h3>Achievements</h3>
                        <div className="stat-value">{achievements.length}</div>
                        <div className="stat-label">Badges Earned</div>
                    </div>
                </div>

                <div className="overview-charts">
                    <div className="chart-container">
                        <canvas id="progressChart"></canvas>
                    </div>
                    <div className="chart-container">
                        <canvas id="engagementChart"></canvas>
                    </div>
                    <div className="chart-container">
                        <canvas id="performanceChart"></canvas>
                    </div>
                </div>

                <div className="overview-recommendations">
                    <h3>AI Recommendations</h3>
                    <div className="recommendations-grid">
                        {recommendations.slice(0, 3).map((rec, index) => (
                            <div key={index} className="recommendation-card">
                                <h4>{rec.title}</h4>
                                <p>{rec.description}</p>
                                <div className="recommendation-meta">
                                    <span className="difficulty">{rec.difficulty_level}</span>
                                    <span className="duration">{rec.duration} hours</span>
                                </div>
                                <button className="enroll-btn">Enroll Now</button>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        );
    }
}

// Analytics Dashboard Component
class AnalyticsDashboard extends React.Component {
    componentDidMount() {
        this.renderAnalyticsCharts();
    }

    componentDidUpdate() {
        this.renderAnalyticsCharts();
    }

    renderAnalyticsCharts() {
        this.renderLearningPathChart();
        this.renderEngagementHeatmap();
        this.renderPerformanceTrend();
    }

    renderLearningPathChart() {
        const ctx = document.getElementById('learningPathChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'radar',
            data: {
                labels: ['Technical Skills', 'Problem Solving', 'Communication', 'Creativity', 'Leadership', 'Adaptability'],
                datasets: [{
                    label: 'Current Skills',
                    data: [85, 70, 60, 75, 50, 80],
                    borderColor: '#FF5722',
                    backgroundColor: 'rgba(255, 87, 34, 0.2)'
                }, {
                    label: 'Target Skills',
                    data: [90, 85, 80, 85, 70, 85],
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.2)'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Skills Assessment'
                    }
                },
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }

    renderEngagementHeatmap() {
        const ctx = document.getElementById('engagementHeatmap');
        if (!ctx) return;

        // Create heatmap data
        const data = [];
        const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
        const hours = Array.from({length: 24}, (_, i) => i);

        for (let hour = 0; hour < 24; hour++) {
            for (let day = 0; day < 7; day++) {
                data.push({
                    x: days[day],
                    y: hour,
                    v: Math.random() * 100
                });
            }
        }

        // This would require a heatmap library like Chart.js heatmap plugin
        // For now, we'll create a simple visualization
        const heatmapContainer = document.getElementById('engagementHeatmap');
        if (heatmapContainer) {
            heatmapContainer.innerHTML = '<div class="heatmap-placeholder">Engagement Heatmap Visualization</div>';
        }
    }

    renderPerformanceTrend() {
        const ctx = document.getElementById('performanceTrend');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6'],
                datasets: [{
                    label: 'Performance Score',
                    data: [75, 78, 82, 85, 87, 89],
                    borderColor: '#2196F3',
                    backgroundColor: 'rgba(33, 150, 243, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Performance Trend'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }

    render() {
        const { analytics } = this.props;

        return (
            <div className="analytics-dashboard">
                <div className="analytics-header">
                    <h2>Learning Analytics</h2>
                    <p>AI-powered insights into your learning journey</p>
                </div>

                <div className="analytics-grid">
                    <div className="analytics-card">
                        <h3>Skills Assessment</h3>
                        <canvas id="learningPathChart"></canvas>
                    </div>
                    <div className="analytics-card">
                        <h3>Engagement Heatmap</h3>
                        <div id="engagementHeatmap"></div>
                    </div>
                    <div className="analytics-card">
                        <h3>Performance Trend</h3>
                        <canvas id="performanceTrend"></canvas>
                    </div>
                </div>

                <div className="analytics-insights">
                    <h3>AI Insights</h3>
                    <div className="insights-grid">
                        <div className="insight-card">
                            <h4>Learning Pattern</h4>
                            <p>You perform best during evening study sessions (7-9 PM)</p>
                        </div>
                        <div className="insight-card">
                            <h4>Strength Area</h4>
                            <p>Excellent problem-solving skills in technical courses</p>
                        </div>
                        <div className="insight-card">
                            <h4>Improvement Area</h4>
                            <p>Consider more practice in theoretical concepts</p>
                        </div>
                    </div>
                </div>
            </div>
        );
    }
}

// Recommendations Panel Component
class RecommendationsPanel extends React.Component {
    render() {
        const { recommendations } = this.props;

        return (
            <div className="recommendations-panel">
                <div className="panel-header">
                    <h2>AI-Powered Recommendations</h2>
                    <p>Personalized course suggestions based on your learning patterns</p>
                </div>

                <div className="recommendations-grid">
                    {recommendations.map((rec, index) => (
                        <div key={index} className="recommendation-card">
                            <div className="card-header">
                                <h3>{rec.title}</h3>
                                <div className="ai-badge">AI Recommended</div>
                            </div>
                            <p className="description">{rec.description}</p>
                            <div className="card-meta">
                                <span className="category">{rec.category}</span>
                                <span className="difficulty">{rec.difficulty_level}</span>
                                <span className="duration">{rec.duration} hours</span>
                            </div>
                            <div className="recommendation-reason">
                                <strong>Why recommended:</strong> {rec.reason}
                            </div>
                            <div className="card-actions">
                                <button className="btn-primary">Enroll Now</button>
                                <button className="btn-secondary">Learn More</button>
                            </div>
                        </div>
                    ))}
                </div>

                <div className="learning-path">
                    <h3>Your Learning Path</h3>
                    <div className="path-timeline">
                        <div className="path-step completed">
                            <div className="step-icon">✓</div>
                            <div className="step-content">
                                <h4>Python Basics</h4>
                                <p>Completed with 92% score</p>
                            </div>
                        </div>
                        <div className="path-step current">
                            <div className="step-icon">●</div>
                            <div className="step-content">
                                <h4>Data Structures</h4>
                                <p>In progress - 65% complete</p>
                            </div>
                        </div>
                        <div className="path-step upcoming">
                            <div className="step-icon">○</div>
                            <div className="step-content">
                                <h4>Machine Learning</h4>
                                <p>Recommended next course</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        );
    }
}

// Achievements Panel Component
class AchievementsPanel extends React.Component {
    render() {
        const { achievements } = this.props;

        return (
            <div className="achievements-panel">
                <div className="panel-header">
                    <h2>Your Achievements</h2>
                    <p>Track your progress and earn badges</p>
                </div>

                <div className="achievements-stats">
                    <div className="stat-item">
                        <div className="stat-number">{achievements.length}</div>
                        <div className="stat-label">Badges Earned</div>
                    </div>
                    <div className="stat-item">
                        <div className="stat-number">5</div>
                        <div className="stat-label">Certificates</div>
                    </div>
                    <div className="stat-item">
                        <div className="stat-number">12</div>
                        <div className="stat-label">Milestones</div>
                    </div>
                </div>

                <div className="achievements-grid">
                    {achievements.map((achievement, index) => (
                        <div key={index} className="achievement-card">
                            <div className="achievement-icon">
                                <i className="fas fa-trophy"></i>
                            </div>
                            <div className="achievement-content">
                                <h4>{achievement.title}</h4>
                                <p>{achievement.description}</p>
                                <div className="achievement-meta">
                                    <span className="type">{achievement.achievement_type}</span>
                                    <span className="points">+{achievement.points} points</span>
                                </div>
                                <div className="earned-date">
                                    Earned on {achievement.earned_at}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>

                <div className="upcoming-achievements">
                    <h3>Upcoming Achievements</h3>
                    <div className="upcoming-grid">
                        <div className="upcoming-card">
                            <div className="upcoming-icon">
                                <i className="fas fa-star"></i>
                            </div>
                            <div className="upcoming-content">
                                <h4>Course Master</h4>
                                <p>Complete 10 courses</p>
                                <div className="progress-bar">
                                    <div className="progress" style={{width: '70%'}}></div>
                                </div>
                                <span className="progress-text">7/10 completed</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        );
    }
}

// Leaderboard Panel Component
class LeaderboardPanel extends React.Component {
    render() {
        const { leaderboard } = this.props;

        return (
            <div className="leaderboard-panel">
                <div className="panel-header">
                    <h2>Leaderboard</h2>
                    <p>Compete with other learners</p>
                </div>

                <div className="leaderboard-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Rank</th>
                                <th>Student</th>
                                <th>Points</th>
                                <th>Level</th>
                                <th>Courses</th>
                            </tr>
                        </thead>
                        <tbody>
                            {leaderboard.map((entry, index) => (
                                <tr key={index} className={index < 3 ? 'top-three' : ''}>
                                    <td className="rank">
                                        {index === 0 && '🥇'}
                                        {index === 1 && '🥈'}
                                        {index === 2 && '🥉'}
                                        {index > 2 && `#${index + 1}`}
                                    </td>
                                    <td className="student">
                                        <div className="student-info">
                                            <div className="student-name">{entry.display_name}</div>
                                            <div className="student-level">Level {entry.level}</div>
                                        </div>
                                    </td>
                                    <td className="points">{entry.total_points}</td>
                                    <td className="level">{entry.level}</td>
                                    <td className="courses">{entry.courses_completed || 0}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>

                <div className="leaderboard-stats">
                    <div className="stat-card">
                        <h3>Your Position</h3>
                        <div className="stat-value">#15</div>
                        <div className="stat-label">out of 150 students</div>
                    </div>
                    <div className="stat-card">
                        <h3>Points to Next Rank</h3>
                        <div className="stat-value">250</div>
                        <div className="stat-label">points needed</div>
                    </div>
                </div>
            </div>
        );
    }
}

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    const dashboardContainer = document.getElementById('ai-lms-dashboard');
    if (dashboardContainer) {
        ReactDOM.render(<AILMSDashboard />, dashboardContainer);
    }
}); 