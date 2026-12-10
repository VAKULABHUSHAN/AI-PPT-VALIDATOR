import {
    ChartNoAxesCombined,
    FileText,
    CheckCircle2,
    Clock,
    TrendingUp,
    Download,
    Users,
} from 'lucide-react';

function Reports() {
    const reportStats = [
        {
            title: 'Total Submissions',
            value: '248',
            change: 'Across all assignments',
            icon: <FileText size={22} />,
        },
        {
            title: 'Evaluated',
            value: '212',
            change: '85.5% completed',
            icon: <CheckCircle2 size={22} />,
        },
        {
            title: 'Pending Reviews',
            value: '36',
            change: 'Awaiting evaluation',
            icon: <Clock size={22} />,
        },
        {
            title: 'Average Score',
            value: '78.5%',
            change: 'Across evaluated work',
            icon: <TrendingUp size={22} />,
        },
    ];

    const gradeDistribution = [
        { grade: 'A (90–100)', percentage: 25 },
        { grade: 'B (80–89)', percentage: 35 },
        { grade: 'C (70–79)', percentage: 25 },
        { grade: 'D (60–69)', percentage: 10 },
        { grade: 'Below 60', percentage: 5 },
    ];

    const assignmentPerformance = [
        { name: 'Machine Learning Fundamentals', submissions: 24, average: '82%' },
        { name: 'Computer Networks', submissions: 18, average: '76%' },
        { name: 'Data Structures', submissions: 32, average: '85%' },
    ];

    return (
        <div className="reports-page">

            <div className="page-header">
                <div>
                    <h1>Reports & Analytics</h1>
                    <p>Track assignment performance and student evaluation progress.</p>
                </div>

                <button
                    className="report-export-btn"
                    onClick={() => window.print()}
                >
                    <Download size={17} />
                    Export Report
                </button>
            </div>

            {/* Statistics */}

            <div className="report-stats-grid">
                {reportStats.map((stat, index) => (
                    <div className="report-stat-card" key={index}>
                        <div className="report-stat-icon">
                            {stat.icon}
                        </div>

                        <div>
                            <p>{stat.title}</p>
                            <h2>{stat.value}</h2>
                            <span>{stat.change}</span>
                        </div>
                    </div>
                ))}
            </div>

            {/* Grade Distribution */}

            <div className="report-section">
                <div className="report-section-header">
                    <div>
                        <h2>Grade Distribution</h2>
                        <p>Overview of student performance.</p>
                    </div>
                </div>

                <div className="grade-distribution">
                    {gradeDistribution.map((item, index) => (
                        <div className="grade-row" key={index}>
                            <div className="grade-label">
                                <span>{item.grade}</span>
                                <strong>{item.percentage}%</strong>
                            </div>

                            <div className="grade-bar">
                                <div
                                    className="grade-bar-fill"
                                    style={{ width: `${item.percentage}%` }}
                                />
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Assignment Performance */}

            <div className="report-section">
                <div className="report-section-header">
                    <div>
                        <h2>Assignment Performance</h2>
                        <p>Performance summary by assignment.</p>
                    </div>
                </div>

                <div className="report-table-wrapper">
                    <table className="report-table">
                        <thead>
                            <tr>
                                <th>Assignment</th>
                                <th>Submissions</th>
                                <th>Average Score</th>
                                <th>Performance</th>
                            </tr>
                        </thead>

                        <tbody>
                            {assignmentPerformance.map((item, index) => (
                                <tr key={index}>
                                    <td>{item.name}</td>
                                    <td>{item.submissions}</td>
                                    <td>{item.average}</td>
                                    <td>
                                        <span className="performance-badge">
                                            {Number(item.average.replace('%', '')) >= 80
                                                ? 'Good'
                                                : 'Average'}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Information Notice */}

            <div className="report-notice">
                <Users size={20} />
                <div>
                    <h3>Analytics Preview</h3>
                    <p>
                        These figures are sample data for the frontend preview.
                        Actual submission statistics, grades and evaluation reports
                        will be populated from the backend once integration is complete.
                    </p>
                </div>
            </div>

        </div>
    );
}

export default Reports;