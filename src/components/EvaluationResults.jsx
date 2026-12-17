import { useEffect, useState } from 'react';

import {
    ArrowLeft,
    Presentation,
    FileText,
    CalendarDays,
    Users,
    Clock,
    Sparkles,
    CircleHelp,
} from 'lucide-react';

import { evaluatePresentation } from '../api';

function EvaluationResults({ submission, onBack }) {
    const [evaluation, setEvaluation] = useState(null);
    const [isEvaluating, setIsEvaluating] = useState(false);
    const [evaluationError, setEvaluationError] = useState('');
    const [retryCount, setRetryCount] = useState(0);

    useEffect(() => {
        if (!submission?.presentationId) {
            setEvaluationError(
                'No backend presentation ID found for this submission.'
            );
            return;
        }

        let cancelled = false;

        const runEvaluation = async () => {
            try {
                setIsEvaluating(true);
                setEvaluationError('');

                const response = await evaluatePresentation(
                    submission.presentationId
                );

                if (!cancelled) {
                    setEvaluation(response.results);
                }
            } catch (error) {
                if (!cancelled) {
                    setEvaluationError(
                        error.message || 'Evaluation failed.'
                    );
                }
            } finally {
                if (!cancelled) {
                    setIsEvaluating(false);
                }
            }
        };

        runEvaluation();

        return () => {
            cancelled = true;
        };
    }, [submission?.presentationId, retryCount]);
    const overallScore = evaluation?.overall_score;

    const evaluationStatus = isEvaluating
        ? 'Evaluating'
        : evaluation
            ? 'Completed'
            : evaluationError
                ? 'Failed'
                : 'Pending';
    const slidesReviewed = evaluation?.slide_feedback?.length || 0;

    const totalIssues = evaluation?.slide_feedback?.reduce(
        (total, slide) => total + (slide.issues?.length || 0),
        0
    ) || 0;

    const totalSuggestions = evaluation?.slide_feedback?.reduce(
        (total, slide) => total + (slide.suggestions?.length || 0),
        0
    ) || 0;

    const totalImprovements = evaluation?.improvements?.length || 0;
    return (
        <section className="evaluation-page">

            <button
                className="evaluation-back-button"
                onClick={onBack}
            >
                <ArrowLeft size={18} />
                Back to Submissions
            </button>

            <div className="evaluation-header">
                <div>
                    <p className="eyebrow">AUTOMATED ANALYSIS</p>
                    <h1>Evaluation Results</h1>
                    <p className="welcome-description">
                        Review the presentation evaluation and feedback.
                    </p>
                </div>

                <div className="evaluation-status">
                    {isEvaluating ? <Clock size={16} /> : <Sparkles size={16} />}
                    {evaluationStatus}
                </div>
            </div>

            <div className="evaluation-submission-card">

                <div className="evaluation-file-icon">
                    <Presentation size={28} />
                </div>

                <div className="evaluation-file-details">
                    <h2>{submission.filename}</h2>
                    <p>{submission.assignment || 'Unassigned'}</p>
                </div>

            </div>

            <div className="evaluation-details-grid">

                <div className="evaluation-detail-card">
                    <FileText size={20} />
                    <div>
                        <span>File Name</span>
                        <strong>{submission.filename}</strong>
                    </div>
                </div>
                <div className="overall-performance-section">

                    <div className="performance-section-heading">
                        <div>
                            <p className="eyebrow">PERFORMANCE OVERVIEW</p>
                            <h2>Overall Performance</h2>
                        </div>

                        <span className="performance-pending-badge">
                            Awaiting Evaluation
                        </span>
                    </div>

                    <div className="performance-score-card">

                        <div className="overall-score">
                            <span className="score-label">Overall Score</span>

                            <div className="score-value">
                                {overallScore ?? '—'} <span>/ 100</span>
                            </div>

                            <p>
                                {isEvaluating
                                    ? 'Evaluating your presentation...'
                                    : evaluation
                                        ? 'Based on automated presentation analysis'
                                        : evaluationError
                                            ? evaluationError
                                            : 'Waiting for evaluation'}
                            </p>

                            <p>Score will appear after AI analysis</p>
                        </div>

                        <div className="performance-divider"></div>

                        <div className="performance-grade">
                            <span className="score-label">Grade</span>
                            <h2>—</h2>
                            <p>Awaiting evaluation</p>
                        </div>

                        <div className="performance-divider"></div>

                        <div className="performance-status">
                            <span className="score-label">Evaluation Status</span>
                            <h3>{evaluationStatus}</h3>
                            <p>
                                {evaluation
                                    ? 'Presentation evaluation completed'
                                    : evaluationError
                                        ? 'Evaluation could not be completed'
                                        : 'Waiting for backend evaluation'}
                            </p>
                        </div>

                    </div>

                </div>
                <div className="evaluation-detail-card">
                    <CalendarDays size={20} />
                    <div>
                        <span>Uploaded On</span>
                        <strong>
                            {new Date(submission.uploadedAt).toLocaleDateString(
                                'en-IN',
                                {
                                    day: 'numeric',
                                    month: 'short',
                                    year: 'numeric',
                                }
                            )}
                        </strong>
                    </div>
                </div>

                <div className="evaluation-detail-card">
                    <Users size={20} />
                    <div>
                        <span>Submitted By</span>
                        <strong>{submission.groupName || submission.uploadedBy || 'Individual'}</strong>
                    </div>
                </div>

                <div className="evaluation-detail-card">
                    <Presentation size={20} />
                    <div>
                        <span>Total Slides</span>
                        <strong>{submission.totalSlides ?? 'Awaiting analysis'}</strong>
                    </div>
                </div>
                {submission.members?.length > 0 && (
                    <div className="evaluation-detail-card">
                        <Users size={20} />
                        <div>
                            <span>Group Members</span>
                            <strong>
                                {submission.members.map((member) => member.name).join(', ')}
                            </strong>
                        </div>
                    </div>
                )}
                <div className="evaluation-detail-card">
                    <FileText size={20} />
                    <div>
                        <span>File Size</span>
                        <strong>
                            {submission.size
                                ? `${(submission.size / (1024 * 1024)).toFixed(2)} MB`
                                : 'Unavailable'}
                        </strong>
                    </div>
                </div>

                <div className="evaluation-detail-card">
                    <Users size={20} />
                    <div>
                        <span>Uploaded By</span>
                        <strong>{submission.uploadedBy || 'Individual submission'}</strong>
                    </div>
                </div>

            </div>
            <div className="evaluation-breakdown-section">

                <div className="performance-section-heading">
                    <div>
                        <p className="eyebrow">DETAILED ANALYSIS</p>
                        <h2>Evaluation Breakdown</h2>
                    </div>
                </div>

                <div className="evaluation-category-grid">

                    <div className="evaluation-category-card">
                        <div className="evaluation-category-top">
                            <span className="evaluation-category-icon">📊</span>
                            <span className="category-pending">
                                {evaluation ? 'Completed' : 'Pending'}
                            </span>
                        </div>

                        <h3>Slides Reviewed</h3>
                        <p>Number of slides evaluated</p>

                        <div className="category-score">
                            <span>{evaluation ? slidesReviewed : '—'}</span>
                        </div>

                        <span className="category-feedback">
                            {evaluation
                                ? `Out of ${submission.totalSlides} uploaded slides`
                                : 'Awaiting evaluation'}
                        </span>
                    </div>

                    <div className="evaluation-category-card">
                        <div className="evaluation-category-top">
                            <span className="evaluation-category-icon">⚠️</span>
                            <span className="category-pending">
                                {evaluation ? 'Completed' : 'Pending'}
                            </span>
                        </div>

                        <h3>Issues Identified</h3>
                        <p>Total issues across all slides</p>

                        <div className="category-score">
                            <span>{evaluation ? totalIssues : '—'}</span>
                        </div>

                        <span className="category-feedback">
                            Issues detected during evaluation
                        </span>
                    </div>

                    <div className="evaluation-category-card">
                        <div className="evaluation-category-top">
                            <span className="evaluation-category-icon">💡</span>
                            <span className="category-pending">
                                {evaluation ? 'Completed' : 'Pending'}
                            </span>
                        </div>

                        <h3>Slide Suggestions</h3>
                        <p>Suggestions across all slides</p>

                        <div className="category-score">
                            <span>{evaluation ? totalSuggestions : '—'}</span>
                        </div>

                        <span className="category-feedback">
                            Recommended slide-level changes
                        </span>
                    </div>

                    <div className="evaluation-category-card">
                        <div className="evaluation-category-top">
                            <span className="evaluation-category-icon">🚀</span>
                            <span className="category-pending">
                                {evaluation ? 'Completed' : 'Pending'}
                            </span>
                        </div>

                        <h3>Overall Improvements</h3>
                        <p>General recommendations</p>

                        <div className="category-score">
                            <span>{evaluation ? totalImprovements : '—'}</span>
                        </div>

                        <span className="category-feedback">
                            Areas to improve your presentation
                        </span>
                    </div>

                </div>

            </div>
            {evaluationError && (
                <div className="evaluation-pending-card">
                    <div className="evaluation-pending-icon">
                        <CircleHelp size={30} />
                    </div>

                    <h2>Evaluation Could Not Be Completed</h2>

                    <p>{evaluationError}</p>

                    <div className="evaluation-pending-note">
                        <CircleHelp size={17} />
                        <span>
                            Check that the backend server is running and try opening
                            this submission again.
                        </span>
                        <button
                            type="button"
                            className="evaluation-back-button"
                            onClick={() => {
                                setEvaluation(null);
                                setRetryCount((count) => count + 1);
                            }}
                            disabled={isEvaluating}
                        >
                            Retry Evaluation
                        </button>
                    </div>
                </div>
            )}
            <div className="slide-analysis-section">

                <div className="performance-section-heading">
                    <div>
                        <p className="eyebrow">PRESENTATION REVIEW</p>
                        <h2>Slide-by-Slide Analysis</h2>
                        <p className="welcome-description">
                            Detailed feedback for individual presentation slides.
                        </p>
                    </div>

                    <span className="performance-pending-badge">
                        {evaluationStatus}
                    </span>
                </div>

                {evaluation?.slide_feedback?.length > 0 ? (

                    <div className="slide-analysis-list">

                        {evaluation.slide_feedback.map((slide) => (

                            <div
                                className="slide-analysis-card"
                                key={slide.slide_number}
                            >

                                <div className="slide-number">
                                    {String(slide.slide_number).padStart(2, '0')}
                                </div>

                                <div className="slide-analysis-content">

                                    <div className="slide-analysis-heading">
                                        <h3>Slide {slide.slide_number}</h3>

                                        <span className="category-pending">
                                            Score: {slide.score}/100
                                        </span>
                                    </div>

                                    <div>
                                        <strong>Issues identified:</strong>

                                        {slide.issues?.length > 0 ? (
                                            <ul>
                                                {slide.issues.map((issue, index) => (
                                                    <li key={index}>{issue}</li>
                                                ))}
                                            </ul>
                                        ) : (
                                            <p>No issues identified.</p>
                                        )}
                                    </div>

                                    <div>
                                        <strong>Suggestions:</strong>

                                        {slide.suggestions?.length > 0 ? (
                                            <ul>
                                                {slide.suggestions.map((suggestion, index) => (
                                                    <li key={index}>{suggestion}</li>
                                                ))}
                                            </ul>
                                        ) : (
                                            <p>No additional suggestions.</p>
                                        )}
                                    </div>

                                </div>

                            </div>

                        ))}

                    </div>

                ) : (

                    <div className="slide-analysis-empty">
                        <Presentation size={30} />

                        <h3>
                            {isEvaluating
                                ? 'Evaluating Presentation'
                                : 'Slide Analysis Unavailable'}
                        </h3>

                        <p>
                            {evaluationError ||
                                'Slide-by-slide feedback will appear here once evaluation is complete.'}
                        </p>
                    </div>

                )}

            </div>
            <div className="ai-recommendations-section">

                <div className="performance-section-heading">
                    <div>
                        <p className="eyebrow">EVALUATION INSIGHTS</p>
                        <h2>Recommendations & Feedback</h2>
                        <p className="welcome-description">
                            Insights to help improve the overall presentation.
                        </p>
                    </div>

                    <span className="performance-pending-badge">
                        {evaluationStatus}
                    </span>
                </div>

                <div className="recommendations-grid">

                    <div className="recommendation-card strengths-card">

                        <div className="recommendation-heading">
                            <div className="recommendation-icon strength-icon">
                                ✓
                            </div>

                            <div>
                                <h3>Evaluation Summary</h3>
                                <p>Overall presentation assessment</p>
                            </div>
                        </div>

                        <div className="recommendation-empty">
                            {evaluation?.summary ||
                                (isEvaluating
                                    ? 'Generating evaluation summary...'
                                    : 'Evaluation summary will appear here.')}
                        </div>

                    </div>

                    <div className="recommendation-card improvements-card">

                        <div className="recommendation-heading">
                            <div className="recommendation-icon improvement-icon">
                                !
                            </div>

                            <div>
                                <h3>Areas for Improvement</h3>
                                <p>Issues identified during evaluation</p>
                            </div>
                        </div>

                        <div className="recommendation-empty">

                            {evaluation?.improvements?.length > 0 ? (
                                <ul>
                                    {evaluation.improvements.map((item, index) => (
                                        <li key={index}>{item}</li>
                                    ))}
                                </ul>
                            ) : (
                                evaluation
                                    ? 'No additional improvements suggested.'
                                    : 'Improvement suggestions will appear here.'
                            )}

                        </div>

                    </div>

                </div>

                <div className="actionable-recommendations-card">

                    <div className="recommendation-heading">
                        <div className="recommendation-icon action-icon">
                            ✦
                        </div>

                        <div>
                            <h3>Actionable Recommendations</h3>
                            <p>Suggestions to make your presentation better</p>
                        </div>
                    </div>

                    <div className="recommendation-empty">

                        {evaluation?.improvements?.length > 0 ? (
                            <ol>
                                {evaluation.improvements.map((item, index) => (
                                    <li key={index}>{item}</li>
                                ))}
                            </ol>
                        ) : (
                            evaluation
                                ? 'No additional recommendations available.'
                                : 'Recommendations will appear after evaluation.'
                        )}

                    </div>

                </div>

            </div>
        </section>
    );
}

export default EvaluationResults;