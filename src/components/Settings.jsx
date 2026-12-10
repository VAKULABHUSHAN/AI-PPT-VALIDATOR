import { useState } from 'react';
import {
    User,
    Bell,
    Building2,
    Save,
    Settings as SettingsIcon,
} from 'lucide-react';

function Settings() {
    const [profile, setProfile] = useState(() => {
        try {
            return JSON.parse(localStorage.getItem('professorProfile')) || {
                name: 'Dr. Professor',
                email: 'professor@example.com',
                department: 'Computer Science',
                institution: 'SRM Institute of Science and Technology',
            };
        } catch {
            return {
                name: 'Dr. Professor',
                email: 'professor@example.com',
                department: 'Computer Science',
                institution: 'SRM Institute of Science and Technology',
            };
        }
    });

    const [notifications, setNotifications] = useState(() => {
        try {
            return JSON.parse(localStorage.getItem('professorNotifications')) || {
                newSubmissions: true,
                evaluationComplete: true,
                deadlineReminders: false,
            };
        } catch {
            return {
                newSubmissions: true,
                evaluationComplete: true,
                deadlineReminders: false,
            };
        }
    });

    const [saved, setSaved] = useState(false);

    const handleProfileChange = (e) => {
        setProfile({
            ...profile,
            [e.target.name]: e.target.value,
        });
        setSaved(false);
    };

    const handleNotificationChange = (e) => {
        setNotifications({
            ...notifications,
            [e.target.name]: e.target.checked,
        });
        setSaved(false);
    };

    const handleSave = (e) => {
        e.preventDefault();

        localStorage.setItem('professorProfile', JSON.stringify(profile));
        localStorage.setItem(
            'professorNotifications',
            JSON.stringify(notifications)
        );

        setSaved(true);
    };

    return (
        <div className="settings-page">

            <div className="page-header">
                <div>
                    <h1>Settings</h1>
                    <p>Manage your profile and application preferences.</p>
                </div>
            </div>

            <form onSubmit={handleSave}>

                {/* Profile Settings */}

                <section className="settings-section">
                    <div className="settings-section-heading">
                        <div className="settings-icon">
                            <User size={21} />
                        </div>

                        <div>
                            <h2>Profile Information</h2>
                            <p>Update your personal and professional details.</p>
                        </div>
                    </div>

                    <div className="settings-form-grid">

                        <div className="settings-field">
                            <label>Full Name</label>
                            <input
                                name="name"
                                value={profile.name}
                                onChange={handleProfileChange}
                                placeholder="Enter your name"
                            />
                        </div>

                        <div className="settings-field">
                            <label>Email Address</label>
                            <input
                                type="email"
                                name="email"
                                value={profile.email}
                                onChange={handleProfileChange}
                                placeholder="Enter your email"
                            />
                        </div>

                        <div className="settings-field">
                            <label>Department</label>
                            <input
                                name="department"
                                value={profile.department}
                                onChange={handleProfileChange}
                                placeholder="Enter your department"
                            />
                        </div>

                        <div className="settings-field">
                            <label>Institution</label>
                            <input
                                name="institution"
                                value={profile.institution}
                                onChange={handleProfileChange}
                                placeholder="Enter your institution"
                            />
                        </div>

                    </div>
                </section>

                {/* Notification Settings */}

                <section className="settings-section">

                    <div className="settings-section-heading">
                        <div className="settings-icon">
                            <Bell size={21} />
                        </div>

                        <div>
                            <h2>Notifications</h2>
                            <p>Choose which notifications you want to receive.</p>
                        </div>
                    </div>

                    <div className="notification-options">

                        <label className="notification-option">
                            <div>
                                <strong>New Submissions</strong>
                                <p>Get notified when students upload presentations.</p>
                            </div>

                            <input
                                type="checkbox"
                                name="newSubmissions"
                                checked={notifications.newSubmissions}
                                onChange={handleNotificationChange}
                            />
                        </label>

                        <label className="notification-option">
                            <div>
                                <strong>Evaluation Completed</strong>
                                <p>Get notified when a presentation evaluation is complete.</p>
                            </div>

                            <input
                                type="checkbox"
                                name="evaluationComplete"
                                checked={notifications.evaluationComplete}
                                onChange={handleNotificationChange}
                            />
                        </label>

                        <label className="notification-option">
                            <div>
                                <strong>Deadline Reminders</strong>
                                <p>Receive reminders about upcoming assignment deadlines.</p>
                            </div>

                            <input
                                type="checkbox"
                                name="deadlineReminders"
                                checked={notifications.deadlineReminders}
                                onChange={handleNotificationChange}
                            />
                        </label>

                    </div>
                </section>

                {/* Institution Information */}

                <section className="settings-section">
                    <div className="settings-section-heading">
                        <div className="settings-icon">
                            <Building2 size={21} />
                        </div>

                        <div>
                            <h2>Application Information</h2>
                            <p>About your presentation evaluation workspace.</p>
                        </div>
                    </div>

                    <div className="application-info">
                        <div>
                            <span>Application</span>
                            <strong>AI PPT Validator</strong>
                        </div>

                        <div>
                            <span>Platform</span>
                            <strong>Professor Dashboard</strong>
                        </div>

                        <div>
                            <span>Version</span>
                            <strong>1.0.0</strong>
                        </div>
                    </div>
                </section>

                {/* Save Button */}

                <div className="settings-save-area">
                    {saved && (
                        <span className="settings-saved-message">
                            Changes saved successfully!
                        </span>
                    )}

                    <button type="submit" className="settings-save-btn">
                        <Save size={17} />
                        Save Changes
                    </button>
                </div>

            </form>
        </div>
    );
}

export default Settings;