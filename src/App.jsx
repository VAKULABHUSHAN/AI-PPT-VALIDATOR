import { useEffect, useRef, useState } from 'react';
import Assignments from './components/Assignments';
import Reports from './components/Reports';
import Settings from './components/Settings';
import Groups from './components/Groups';
import Login from './components/Login';
import StudentPortal from './components/StudentPortal';
import {
  LayoutDashboard,
  FileText,
  Upload,
  ChartNoAxesCombined,
  Settings as SettingsIcon,
  Bell,
  Search,
  Plus,
  ArrowUpRight,
  Clock,
  CheckCircle2,
  Presentation,
  MoreHorizontal,
  LogOut,
  Users,
} from 'lucide-react';

import Submissions from './components/Submissions';
import './App.css';

function App() {
  const fileInputRef = useRef(null);

  const [activePage, setActivePage] = useState('Dashboard');
  const [searchQuery, setSearchQuery] = useState('');
  const [showNotifications, setShowNotifications] = useState(false);
  const [submissions, setSubmissions] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('pptSubmissions')) || [];
    } catch {
      return [];
    }
  });

  const [selectedFile, setSelectedFile] = useState(null);
  const [selectedAssignment, setSelectedAssignment] = useState('');
  const [uploadMessage, setUploadMessage] = useState('');
  const [uploadError, setUploadError] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);

  const handleLogin = (user) => {
    setCurrentUser(user);
  };
  const MAX_FILE_SIZE = 20 * 1024 * 1024;
  // Dynamic dashboard statistics
  const totalPresentations = submissions.length;

  const completedEvaluations = submissions.filter(
    (submission) => submission.status === 'Completed'
  ).length;

  const pendingEvaluations = submissions.filter(
    (submission) => submission.status === 'Pending'
  ).length;

  const averageScore = submissions.filter(
    (submission) => typeof submission.score === 'number'
  );

  const calculatedAverage = averageScore.length > 0
    ? (
      averageScore.reduce((total, submission) => total + submission.score, 0) /
      averageScore.length
    ).toFixed(1)
    : '—';
  // Save submissions whenever the list changes
  useEffect(() => {
    localStorage.setItem('pptSubmissions', JSON.stringify(submissions));
  }, [submissions]);

  const assignments = JSON.parse(
    localStorage.getItem('pptAssignments') || '[]'
  );

  // Open file picker
  const handleUploadClick = () => {
    fileInputRef.current.click();
  };

  // Handle selected PPT
  const handleFileChange = (event) => {
    const file = event.target.files[0];

    if (!file) return;

    setUploadError(false);
    setUploadMessage('');
    setSelectedFile(null);

    if (!file.name.toLowerCase().endsWith('.pptx')) {
      setUploadError(true);
      setUploadMessage('Invalid file format. Please select a .pptx file.');
      event.target.value = '';
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setUploadError(true);
      setUploadMessage('File exceeds the 20 MB limit.');
      event.target.value = '';
      return;
    }

    const newSubmission = {
      id: crypto.randomUUID(),
      filename: file.name,
      size: file.size,
      uploadedAt: new Date().toISOString(),
      totalSlides: null,
      status: 'Pending',
      assignment: selectedAssignment || 'Unassigned',
    };

    setSelectedFile(file);
    setSubmissions((previous) => [newSubmission, ...previous]);

    setUploadMessage('Presentation added to your submissions!');
    event.target.value = '';
  };

  // Remove a submission
  const handleRemoveSubmission = (id) => {
    setSubmissions((previous) =>
      previous.filter((submission) => submission.id !== id)
    );
  };

  const formatFileSize = (bytes) => {
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  };
  if (!currentUser) {
    return <Login onLogin={handleLogin} />;
  }
  if (currentUser.role === 'Student') {
    return (
      <StudentPortal
        user={currentUser}
        onLogout={() => setCurrentUser(null)}
      />
    );
  }
  return (
    <div className="app-container">

      {/* Sidebar */}

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">
            <Presentation size={23} />
          </div>

          <span>PPT Validator</span>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">WORKSPACE</p>

          <nav>
            <button
              className={`nav-item ${activePage === 'Dashboard' ? 'active' : ''}`}
              onClick={() => setActivePage('Dashboard')}
            >
              <LayoutDashboard size={19} />
              Dashboard
            </button>

            <button
              className={`nav-item ${activePage === 'Assignments' ? 'active' : ''}`}
              onClick={() => setActivePage('Assignments')}
            >
              <FileText size={19} />
              Assignments
            </button>

            <button
              className={`nav-item ${activePage === 'Submissions' ? 'active' : ''}`}
              onClick={() => setActivePage('Submissions')}
            >
              <Upload size={19} />
              Submissions
            </button>

            <button
              className={`nav-item ${activePage === 'Reports' ? 'active' : ''}`}
              onClick={() => setActivePage('Reports')}
            >
              <ChartNoAxesCombined size={19} />
              Reports
            </button>
            <button
              className={`nav-item ${activePage === 'Groups' ? 'active' : ''}`}
              onClick={() => setActivePage('Groups')}
            >
              <Users size={19} />
              Groups
            </button>
          </nav>
        </div>

        <div className="sidebar-bottom">
          <button
            className={`nav-item ${activePage === 'Settings' ? 'active' : ''}`}
            onClick={() => setActivePage('Settings')}
          >
            <SettingsIcon size={19} />
            Settings
          </button>

          <div className="profile">
            <div className="avatar">P</div>

            <div>
              <h4>Professor</h4>
              <p>Administrator</p>
            </div>
          </div>
          <button
            className="professor-logout"
            onClick={() => setCurrentUser(null)}
          >
            <LogOut size={18} />
            <span>Logout</span>
          </button>
        </div>

      </aside>

      {/* Main Content */}

      <main className="main-content">

        {/* Topbar */}

        <header className="topbar">

          <div className="breadcrumb">
            Workspace <span>/</span> {activePage}
          </div>

          <div className="topbar-actions">

            <div className="search-box">
              <Search size={17} />
              <input
                type="text"
                placeholder="Search assignments..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>

            <button
              className="icon-button"
              onClick={() => setShowNotifications(!showNotifications)}
            >
              <Bell size={19} />
              {pendingEvaluations > 0 && (
                <span className="notification-dot"></span>
              )}
            </button>
            {showNotifications && (
              <div className="notification-panel">
                <div className="notification-header">
                  <h3>Notifications</h3>
                  <span>{pendingEvaluations} Pending</span>
                </div>

                {submissions.filter(
                  (submission) => submission.status === 'Pending'
                ).length > 0 ? (
                  submissions
                    .filter((submission) => submission.status === 'Pending')
                    .map((submission) => (
                      <div className="notification-item" key={submission.id}>
                        <div>
                          <strong>{submission.filename}</strong>
                          <p>Awaiting evaluation</p>
                        </div>
                        <Clock size={17} />
                      </div>
                    ))
                ) : (
                  <div className="notification-empty">
                    <CheckCircle2 size={22} />
                    <p>No pending evaluations!</p>
                  </div>
                )}
              </div>
            )}
            <div className="top-avatar">P</div>

          </div>

        </header>

        {/* Dashboard Page */}

        {activePage === 'Dashboard' && (

          <section className="dashboard">

            <div className="welcome-section">

              <div>
                <p className="eyebrow">OVERVIEW</p>

                <h1>Welcome back, Professor!</h1>

                <p className="welcome-description">
                  Here's what's happening with your presentations today.
                </p>
              </div>

              <button
                className="primary-button"
                onClick={() => setActivePage('Assignments')}
              >
                <Plus size={18} />
                Create Assignment
              </button>

            </div>

            {/* Statistics */}

            <div className="stats-grid">

              <div className="stat-card">

                <div className="stat-top">
                  <span>Total Presentations</span>

                  <div className="stat-icon blue">
                    <Presentation size={20} />
                  </div>
                </div>

                <h2>{totalPresentations}</h2>

                <p className="stat-caption">
                  <span className="positive">
                    <ArrowUpRight size={15} /> 12%
                  </span>
                  {' '}from last month
                </p>

              </div>

              <div className="stat-card">

                <div className="stat-top">
                  <span>Pending Evaluations</span>

                  <div className="stat-icon orange">
                    <Clock size={20} />
                  </div>
                </div>

                <h2>{pendingEvaluations}</h2>

                <p className="stat-caption">
                  Awaiting AI evaluation
                </p>

              </div>

              <div className="stat-card">

                <div className="stat-top">
                  <span>Completed Evaluations</span>

                  <div className="stat-icon green">
                    <CheckCircle2 size={20} />
                  </div>
                </div>

                <h2>{completedEvaluations}</h2>

                <p className="stat-caption">
                  Successfully evaluated
                </p>

              </div>

              <div className="stat-card">

                <div className="stat-top">
                  <span>Average Score</span>

                  <div className="stat-icon purple">
                    <ChartNoAxesCombined size={20} />
                  </div>
                </div>

                <h2>
                  {calculatedAverage}
                  <span className="score-unit">/100</span>
                </h2>

                <p className="stat-caption">
                  Across all evaluations
                </p>

              </div>

            </div>

            {/* Recent Assignments */}

            <div className="section-header">

              <div>
                <h2>Recent Assignments</h2>
                <p>Track your assignment evaluations.</p>
              </div>

              <button
                className="secondary-button"
                onClick={() => setActivePage('Assignments')}
              >
                View all
                <ArrowUpRight size={16} />
              </button>

            </div>

            <div className="table-container">

              <table>

                <thead>
                  <tr>
                    <th>ASSIGNMENT</th>
                    <th>SUBMISSIONS</th>
                    <th>EVALUATED</th>
                    <th>STATUS</th>
                    <th></th>
                  </tr>
                </thead>

                <tbody>

                  {assignments
                    .filter((assignment) =>
                      (assignment.title || '').toLowerCase().includes(searchQuery.toLowerCase())
                    )
                    .map((assignment, index) => (

                      <tr key={index}>

                        <td>
                          <div className="assignment-name">
                            <div className="assignment-icon">
                              <FileText size={19} />
                            </div>

                            <div>
                              <h4>{assignment.title}</h4>
                              <p>{assignment.subject}</p>
                            </div>
                          </div>
                        </td>

                        <td>{assignment.submissions}</td>

                        <td>
                          {assignment.evaluated}/{assignment.submissions}
                        </td>

                        <td>
                          <span
                            className={
                              assignment.status === 'Completed'
                                ? 'status completed'
                                : 'status progress'
                            }
                          >
                            {assignment.status}
                          </span>
                        </td>

                        <td>
                          <button className="more-button">
                            <MoreHorizontal size={20} />
                          </button>
                        </td>

                      </tr>

                    ))}

                </tbody>

              </table>

            </div>

            {/* Upload Section */}

            <div className="upload-banner">

              <div className="upload-content">

                <div className="upload-icon">
                  <Upload size={23} />
                </div>

                <div>
                  <h3>Ready to evaluate presentations?</h3>

                  <p>
                    Upload student PowerPoint presentations
                    to begin the AI evaluation process.
                  </p>
                </div>

              </div>

              <input
                type="file"
                ref={fileInputRef}
                accept=".pptx"
                style={{ display: 'none' }}
                onChange={handleFileChange}
              />
              <select
                value={selectedAssignment}
                onChange={(e) => setSelectedAssignment(e.target.value)}
                className="assignment-select"
              >
                <option value="">Select an assignment</option>

                {JSON.parse(localStorage.getItem('pptAssignments') || '[]').map((assignment) => (
                  <option key={assignment.id} value={assignment.title}>
                    {assignment.title}
                  </option>
                ))}
              </select>
              <button
                className="primary-button"
                onClick={handleUploadClick}
              >
                <Upload size={18} />
                Upload PPT
              </button>

            </div>

            {/* Upload Feedback */}

            {uploadMessage && (

              <div
                className={`upload-feedback ${uploadError ? 'upload-error' : 'upload-success'
                  }`}
                role="status"
              >
                {uploadMessage}

                {selectedFile && (
                  <div className="selected-file">
                    <FileText size={18} />

                    <div>
                      <strong>{selectedFile.name}</strong>
                      <p>{formatFileSize(selectedFile.size)}</p>
                    </div>
                  </div>
                )}

              </div>

            )}

          </section>

        )}

        {/* Submissions Page */}

        {activePage === 'Submissions' && (

          <Submissions
            submissions={submissions}
            onRemove={handleRemoveSubmission}
          />

        )}
        {/* Assignments Page */}

        {activePage === 'Assignments' && <Assignments />}
        {activePage === 'Groups' && <Groups />}
        {/* Placeholder Pages */}
        {/* Reports Page */}

        {activePage === 'Reports' && <Reports />}
        {/* Settings Page */}

        {activePage === 'Settings' && <Settings />}

        {false && (

          <section className="dashboard">
            <div className="submissions-empty">
              <div className="empty-icon">
                <Presentation size={30} />
              </div>

              <h3>{activePage} page coming soon</h3>

              <p>
                We're currently building this section.
                Check back soon!
              </p>
            </div>
          </section>

        )}

      </main>

    </div>
  );
}

export default App;