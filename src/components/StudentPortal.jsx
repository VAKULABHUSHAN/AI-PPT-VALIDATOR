import { useState } from 'react';
import {
    Users,
    Plus,
    UserPlus,
    Copy,
    LogOut,
    Presentation,
    GraduationCap,
    Upload,
    FileText,
    CheckCircle2,
} from 'lucide-react';
import '../App.css';

function StudentPortal({ user, onLogout }) {
    const [group, setGroup] = useState(() => {
        const savedGroups = JSON.parse(
            localStorage.getItem('pptGroups') || '{}'
        );

        return Object.values(savedGroups).find((g) =>
            g.members.some((member) => member.email === user.email)
        ) || null;
    });

    const [groupName, setGroupName] = useState('');
    const [groupCode, setGroupCode] = useState('');
    const [error, setError] = useState('');
    const [assignments] = useState(() =>
        JSON.parse(localStorage.getItem('pptAssignments') || '[]')
    );

    const [selectedAssignment, setSelectedAssignment] = useState('');

    const [selectedFile, setSelectedFile] = useState(null);

    const [uploadMessage, setUploadMessage] = useState('');

    const student = {
        email: user.email,
        name: user.email.split('@')[0],
    };

    const createGroup = (e) => {
        e.preventDefault();

        if (!groupName.trim()) {
            setError('Please enter a group name.');
            return;
        }

        const groups = JSON.parse(
            localStorage.getItem('pptGroups') || '{}'
        );

        const code = Math.random().toString(36).substring(2, 8).toUpperCase();

        const newGroup = {
            name: groupName,
            code,
            members: [student],
        };

        groups[code] = newGroup;

        localStorage.setItem('pptGroups', JSON.stringify(groups));

        setGroup(newGroup);
        setGroupName('');
        setError('');
    };

    const joinGroup = (e) => {
        e.preventDefault();

        const groups = JSON.parse(
            localStorage.getItem('pptGroups') || '{}'
        );

        const code = groupCode.trim().toUpperCase();
        const existingGroup = groups[code];

        if (!existingGroup) {
            setError('Invalid group code. Please check and try again.');
            return;
        }

        const alreadyMember = existingGroup.members.some(
            (member) => member.email === user.email
        );

        if (alreadyMember) {
            setGroup(existingGroup);
            setError('');
            return;
        }

        existingGroup.members.push(student);

        groups[code] = existingGroup;

        localStorage.setItem('pptGroups', JSON.stringify(groups));

        setGroup(existingGroup);
        setGroupCode('');
        setError('');
    };

    const copyGroupCode = () => {
        navigator.clipboard.writeText(group.code);
        alert('Group code copied!');
    };
    const handleUpload = (e) => {
        e.preventDefault();

        if (!selectedAssignment) {
            setUploadMessage('Please select an assignment.');
            return;
        }

        if (!selectedFile) {
            setUploadMessage('Please select a PowerPoint file.');
            return;
        }

        if (!selectedFile.name.toLowerCase().endsWith('.pptx')) {
            setUploadMessage('Only .pptx files are allowed.');
            return;
        }

        if (selectedFile.size > 20 * 1024 * 1024) {
            setUploadMessage('File size must not exceed 20 MB.');
            return;
        }

        const submissions = JSON.parse(
            localStorage.getItem('pptSubmissions') || '[]'
        );
        const duplicateSubmission = submissions.some(
            (submission) =>
                submission.groupCode === group.code &&
                submission.assignment === selectedAssignment
        );

        if (duplicateSubmission) {
            setUploadMessage(
                'Your group has already submitted this assignment.'
            );
            return;
        }

        const newSubmission = {
            id: Date.now(),
            filename: selectedFile.name,
            size: selectedFile.size,
            uploadedAt: new Date().toISOString(),
            totalSlides: null,
            status: 'Pending',
            assignment: selectedAssignment,
            groupName: group.name,
            groupCode: group.code,
            members: group.members,
            uploadedBy: user.email,
        };

        submissions.push(newSubmission);

        localStorage.setItem(
            'pptSubmissions',
            JSON.stringify(submissions)
        );

        setSelectedFile(null);
        setSelectedAssignment('');
        setUploadMessage('Your group presentation has been submitted successfully!');
    };
    return (
        <div className="student-portal">

            <header className="student-topbar">
                <div className="student-brand">
                    <div className="student-brand-icon">
                        <Presentation size={23} />
                    </div>
                    <div>
                        <h2>PPT Validator</h2>
                        <span>Student Workspace</span>
                    </div>
                </div>

                <div className="student-user">
                    <GraduationCap size={20} />
                    <span>{user.email}</span>

                    <button onClick={onLogout} className="student-logout">
                        <LogOut size={17} />
                        Logout
                    </button>
                </div>
            </header>

            <main className="student-main">

                <section className="student-welcome">
                    <div>
                        <span className="student-label">STUDENT PORTAL</span>
                        <h1>Welcome, {student.name}!</h1>
                        <p>Manage your project group and presentation submissions.</p>
                    </div>
                </section>

                {group ? (

                    <section className="student-group-card">

                        <div className="group-card-heading">
                            <div>
                                <span className="student-label">YOUR GROUP</span>
                                <h2>{group.name}</h2>
                            </div>

                            <div className="group-icon">
                                <Users size={25} />
                            </div>
                        </div>

                        <div className="group-code-box">
                            <div>
                                <span>GROUP CODE</span>
                                <h3>{group.code}</h3>
                            </div>

                            <button onClick={copyGroupCode}>
                                <Copy size={16} />
                                Copy Code
                            </button>
                        </div>

                        <div className="group-members">
                            <h3>
                                Group Members ({group.members.length})
                            </h3>

                            {group.members.map((member, index) => (
                                <div className="group-member" key={member.email}>
                                    <div className="member-avatar">
                                        {member.name.charAt(0).toUpperCase()}
                                    </div>

                                    <div>
                                        <strong>
                                            {member.name}
                                            {member.email === user.email ? ' (You)' : ''}
                                        </strong>
                                        <p>{member.email}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                        <div className="student-upload-section">

                            <div className="upload-heading">
                                <div>
                                    <span className="student-label">SUBMIT YOUR WORK</span>
                                    <h2>Upload Presentation</h2>
                                    <p>Submit one presentation on behalf of your entire group.</p>
                                </div>

                                <div className="group-icon">
                                    <Upload size={24} />
                                </div>
                            </div>

                            <form onSubmit={handleUpload} className="student-upload-form">

                                <label>Select Assignment</label>

                                <select
                                    value={selectedAssignment}
                                    onChange={(e) => setSelectedAssignment(e.target.value)}
                                >
                                    <option value="">Choose an assignment</option>

                                    {assignments.map((assignment) => (
                                        <option key={assignment.id} value={assignment.title}>
                                            {assignment.title}
                                        </option>
                                    ))}
                                </select>

                                <label>Select PowerPoint File</label>

                                <div className="student-file-input">
                                    <FileText size={22} />

                                    <input
                                        type="file"
                                        accept=".pptx"
                                        onChange={(e) => {
                                            setSelectedFile(e.target.files[0] || null);
                                            setUploadMessage('');
                                        }}
                                    />
                                </div>

                                {selectedFile && (
                                    <p className="selected-file">
                                        Selected: {selectedFile.name}
                                    </p>
                                )}

                                <div className="upload-group-info">
                                    <Users size={18} />
                                    <span>
                                        This submission will include all {group.members.length} group members.
                                    </span>
                                </div>

                                <button type="submit" className="student-submit-button">
                                    <Upload size={17} />
                                    Submit Presentation
                                </button>

                                {uploadMessage && (
                                    <p className="upload-message">
                                        {uploadMessage}
                                    </p>
                                )}

                            </form>

                        </div>
                    </section>

                ) : (

                    <section className="group-setup">

                        <div className="group-setup-heading">
                            <Users size={27} />
                            <h2>Get started with your group</h2>
                            <p>
                                Create a new group or join one using a group code
                                shared by your teammate.
                            </p>
                        </div>

                        <div className="group-options">

                            <form className="group-option-card" onSubmit={createGroup}>
                                <div className="group-option-icon">
                                    <Plus size={23} />
                                </div>

                                <h3>Create a Group</h3>
                                <p>Start a new project group and invite your teammates.</p>

                                <label>Group Name</label>

                                <input
                                    type="text"
                                    placeholder="Enter group name"
                                    value={groupName}
                                    onChange={(e) => setGroupName(e.target.value)}
                                />

                                <button type="submit">
                                    Create Group
                                </button>
                            </form>

                            <form className="group-option-card" onSubmit={joinGroup}>
                                <div className="group-option-icon">
                                    <UserPlus size={23} />
                                </div>

                                <h3>Join a Group</h3>
                                <p>Already have a group code? Enter it below.</p>

                                <label>Group Code</label>

                                <input
                                    type="text"
                                    placeholder="Enter group code"
                                    value={groupCode}
                                    onChange={(e) => setGroupCode(e.target.value)}
                                />

                                <button type="submit">
                                    Join Group
                                </button>
                            </form>

                        </div>

                        {error && (
                            <p className="group-error">{error}</p>
                        )}

                    </section>

                )}

            </main>

        </div>
    );
}

export default StudentPortal;