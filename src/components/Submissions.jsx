import {
    FileText,
    Trash2,
    Eye,
    Presentation,
    CalendarDays,
    HardDrive,
    Inbox,
} from 'lucide-react';
import { useState } from 'react';
import '../App.css';
import EvaluationResults from './EvaluationResults';

function Submissions({ submissions = [], onRemove }) {
    const [statusFilter, setStatusFilter] = useState('All');
    const [assignmentFilter, setAssignmentFilter] = useState('All');
    const [selectedSubmission, setSelectedSubmission] = useState(null);
    if (selectedSubmission) {
        return (
            <EvaluationResults
                submission={selectedSubmission}
                onBack={() => setSelectedSubmission(null)}
            />
        );
    }

    const filteredSubmissions = submissions.filter((submission) => {
        const matchesStatus =
            statusFilter === 'All' || submission.status === statusFilter;

        const matchesAssignment =
            assignmentFilter === 'All' ||
            submission.assignment === assignmentFilter;

        return matchesStatus && matchesAssignment;
    });
    const formatFileSize = (bytes) => {
        if (!bytes) return '—';

        return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
    };

    const formatDate = (date) => {
        return new Date(date).toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'short',
            year: 'numeric',
        });
    };

    return (
        <section className="submissions-page">

            <div className="submissions-header">
                <div>
                    <p className="eyebrow">WORKSPACE</p>
                    <h1>Submissions</h1>
                    <p className="welcome-description">
                        Manage and track uploaded student presentations.
                    </p>
                </div>

                <div className="submission-count">
                    <Presentation size={19} />
                    <span>{submissions.length} Presentations</span>
                </div>
            </div>

            <div className="submissions-summary">
                <div className="submission-summary-card">
                    <div className="submission-summary-icon">
                        <FileText size={21} />
                    </div>

                    <div>
                        <p>Total Submissions</p>
                        <h2>
                            {submissions.filter((submission) => submission.status === 'Pending').length}
                        </h2>
                    </div>
                </div>

                <div className="submission-summary-card">
                    <div className="submission-summary-icon pending-icon">
                        <CalendarDays size={21} />
                    </div>

                    <div>
                        <p>Awaiting Evaluation</p>
                        <h2>{submissions.length}</h2>
                    </div>
                </div>
            </div>

            <div className="submissions-table-section">

                <div className="submissions-table-header">
                    <div>
                        <h2>All Presentations</h2>
                        <p>View and manage your uploaded PowerPoint files.</p>
                    </div>

                    <div className="submission-filters">
                        <select
                            value={statusFilter}
                            onChange={(e) => setStatusFilter(e.target.value)}
                        >
                            <option value="All">All Statuses</option>
                            <option value="Pending">Pending</option>
                            <option value="Completed">Completed</option>
                        </select>

                        <select
                            value={assignmentFilter}
                            onChange={(e) => setAssignmentFilter(e.target.value)}
                        >
                            <option value="All">All Assignments</option>

                            {[...new Set(
                                submissions.map((submission) => submission.assignment || 'Unassigned')
                            )].map((assignment) => (
                                <option key={assignment} value={assignment}>
                                    {assignment}
                                </option>
                            ))}
                        </select>
                    </div>
                </div>

                {submissions.length === 0 ? (

                    <div className="submissions-empty">
                        <div className="empty-icon">
                            <Inbox size={30} />
                        </div>

                        <h3>No presentations yet</h3>

                        <p>
                            Uploaded PowerPoint presentations will appear here.
                            Start by uploading a PPT from your dashboard.
                        </p>
                    </div>

                ) : (

                    <div className="table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>PRESENTATION</th>
                                    <th>ASSIGNMENT</th>
                                    <th>FILE SIZE</th>
                                    <th>UPLOAD DATE</th>
                                    <th>SLIDES</th>
                                    <th>STATUS</th>
                                    <th>ACTION</th>
                                </tr>
                            </thead>

                            <tbody>
                                {filteredSubmissions.map((submission) => (

                                    <tr key={submission.id}>

                                        <td>
                                            <div className="assignment-name">
                                                <div className="assignment-icon">
                                                    <FileText size={19} />
                                                </div>

                                                <div>
                                                    <h4>{submission.filename}</h4>
                                                    <p>PowerPoint Presentation</p>

                                                    {submission.groupName && (
                                                        <div className="submission-group-info">
                                                            <strong>Group: {submission.groupName}</strong>

                                                            <span>Code: {submission.groupCode}</span>

                                                            <span>
                                                                Members: {submission.members?.map((member) => member.name).join(', ')}
                                                            </span>

                                                            <span>
                                                                Uploaded by: {submission.uploadedBy}
                                                            </span>
                                                        </div>
                                                    )}
                                                </div>
                                            </div>
                                        </td>
                                        <td>
                                            {submission.assignment || 'Unassigned'}
                                        </td>
                                        <td>
                                            <span className="submission-file-size">
                                                <HardDrive size={14} />
                                                {formatFileSize(submission.size)}
                                            </span>
                                        </td>

                                        <td>
                                            {formatDate(submission.uploadedAt)}
                                        </td>

                                        <td>
                                            {submission.totalSlides ?? '—'}
                                        </td>

                                        <td>
                                            <span className="status progress">
                                                <span className="status-dot"></span>
                                                Pending
                                            </span>
                                        </td>

                                        <td>
                                            <div className="submission-actions">

                                                <button
                                                    className="view-evaluation-button"
                                                    onClick={() => setSelectedSubmission(submission)}
                                                    title="View Evaluation"
                                                >
                                                    <Eye size={17} />
                                                </button>

                                                <button
                                                    className="submission-delete-button"
                                                    onClick={() => onRemove?.(submission.id)}
                                                    title="Remove submission"
                                                    aria-label={`Remove ${submission.filename}`}
                                                >
                                                    <Trash2 size={17} />
                                                </button>

                                            </div>
                                        </td>

                                    </tr>

                                ))}
                            </tbody>
                        </table>
                    </div>

                )}

            </div>

        </section>
    );
}

export default Submissions;
