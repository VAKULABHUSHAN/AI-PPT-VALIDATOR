import {
  LayoutDashboard,
  FileText,
  Upload,
  ChartNoAxesCombined,
  Settings,
  Bell,
  Search,
  Plus,
  ArrowUpRight,
  Clock,
  CheckCircle2,
  Presentation,
  MoreHorizontal,
} from 'lucide-react';

import './App.css';

function App() {
  const assignments = [
    {
      name: 'Machine Learning Fundamentals',
      subject: 'Computer Science',
      submissions: 24,
      evaluated: 18,
      status: 'In Progress',
    },
    {
      name: 'Computer Networks',
      subject: 'Networking',
      submissions: 18,
      evaluated: 10,
      status: 'In Progress',
    },
  ];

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
            <a className="nav-item active">
              <LayoutDashboard size={19} />
              Dashboard
            </a>

            <a className="nav-item">
              <FileText size={19} />
              Assignments
            </a>

            <a className="nav-item">
              <Upload size={19} />
              Submissions
            </a>

            <a className="nav-item">
              <ChartNoAxesCombined size={19} />
              Reports
            </a>
          </nav>
        </div>

        <div className="sidebar-bottom">
          <a className="nav-item">
            <Settings size={19} />
            Settings
          </a>

          <div className="profile">
            <div className="avatar">P</div>

            <div>
              <h4>Professor</h4>
              <p>Administrator</p>
            </div>
          </div>
        </div>

      </aside>


      {/* Main Content */}

      <main className="main-content">

        {/* Topbar */}

        <header className="topbar">

          <div className="breadcrumb">
            Workspace <span>/</span> Dashboard
          </div>

          <div className="topbar-actions">

            <div className="search-box">
              <Search size={17} />
              <input placeholder="Search anything..." />
            </div>

            <button className="icon-button">
              <Bell size={19} />
              <span className="notification-dot"></span>
            </button>

            <div className="top-avatar">P</div>

          </div>

        </header>


        {/* Dashboard */}

        <section className="dashboard">

          <div className="welcome-section">

            <div>
              <p className="eyebrow">OVERVIEW</p>

              <h1>Welcome back, Professor!</h1>

              <p className="welcome-description">
                Here's what's happening with your presentations today.
              </p>
            </div>

            <button className="primary-button">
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

              <h2>248</h2>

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

              <h2>36</h2>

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

              <h2>212</h2>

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

              <h2>78.5<span className="score-unit">/100</span></h2>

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

            <button className="secondary-button">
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

                {assignments.map((assignment, index) => (

                  <tr key={index}>

                    <td>
                      <div className="assignment-name">
                        <div className="assignment-icon">
                          <FileText size={19} />
                        </div>

                        <div>
                          <h4>{assignment.name}</h4>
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

            <button className="primary-button">
              <Upload size={17} />
              Upload PPT
            </button>

          </div>

        </section>

      </main>

    </div>
  );
}

export default App;