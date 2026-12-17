import { useState } from 'react';
import {
    Plus,
    FileText,
    Calendar,
    Trash2,
    Pencil,
    X,
    BookOpen,
} from 'lucide-react';

function Assignments() {
    const [assignments, setAssignments] = useState(() => {
        try {
            return JSON.parse(localStorage.getItem('pptAssignments')) || [];
        } catch {
            return [];
        }
    });

    const [showForm, setShowForm] = useState(false);
    const [editingId, setEditingId] = useState(null);

    const [formData, setFormData] = useState({
        title: '',
        subject: '',
        description: '',
        deadline: '',
        maxMarks: 100,
    });

    const saveAssignments = (updatedAssignments) => {
        setAssignments(updatedAssignments);
        localStorage.setItem('pptAssignments', JSON.stringify(updatedAssignments));
    };

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value,
        });
    };

    const handleSubmit = (e) => {
        e.preventDefault();

        if (!formData.title.trim() || !formData.subject.trim()) {
            alert('Please enter an assignment title and subject.');
            return;
        }

        if (editingId) {
            const updated = assignments.map((assignment) =>
                assignment.id === editingId
                    ? { ...assignment, ...formData }
                    : assignment
            );

            saveAssignments(updated);
        } else {
            const newAssignment = {
                id: crypto.randomUUID(),
                ...formData,
                createdAt: new Date().toISOString(),
            };

            saveAssignments([newAssignment, ...assignments]);
        }

        closeForm();
    };

    const closeForm = () => {
        setShowForm(false);
        setEditingId(null);
        setFormData({
            title: '',
            subject: '',
            description: '',
            deadline: '',
            maxMarks: 100,
        });
    };

    const handleEdit = (assignment) => {
        setFormData({
            title: assignment.title,
            subject: assignment.subject,
            description: assignment.description,
            deadline: assignment.deadline,
            maxMarks: assignment.maxMarks,
        });

        setEditingId(assignment.id);
        setShowForm(true);
    };

    const handleDelete = (id) => {
        if (window.confirm('Are you sure you want to delete this assignment?')) {
            saveAssignments(
                assignments.filter((assignment) => assignment.id !== id)
            );
        }
    };
    const getAssignmentStatus = (deadline) => {
        if (!deadline) return 'No Deadline';

        const today = new Date();
        today.setHours(0, 0, 0, 0);

        const dueDate = new Date(`${deadline}T00:00:00`);

        return dueDate < today ? 'Overdue' : 'Active';
    };
    return (
        <div className="assignments-page">
            <div className="page-header">
                <div>
                    <h1>Assignments</h1>
                    <p>Create and manage your course assignments.</p>
                </div>

                <button
                    className="create-assignment-btn"
                    onClick={() => setShowForm(true)}
                >
                    <Plus size={18} />
                    Create Assignment
                </button>
            </div>

            <div className="assignment-summary">
                <div className="assignment-summary-card">
                    <FileText size={22} />
                    <div>
                        <h2>{assignments.length}</h2>
                        <p>Total Assignments</p>
                    </div>
                </div>
            </div>

            {assignments.length === 0 ? (
                <div className="assignments-empty">
                    <BookOpen size={42} />
                    <h3>No assignments created yet</h3>
                    <p>Create your first assignment to get started.</p>
                    <button onClick={() => setShowForm(true)}>
                        <Plus size={17} /> Create Assignment
                    </button>
                </div>
            ) : (
                <div className="assignments-grid">
                    {assignments.map((assignment) => (
                        <div className="assignment-card" key={assignment.id}>
                            <div className="assignment-card-top">
                                <div className="assignment-icon">
                                    <FileText size={22} />
                                </div>

                                <div className="assignment-actions">
                                    <button onClick={() => handleEdit(assignment)} title="Edit">
                                        <Pencil size={17} />
                                    </button>
                                    <button
                                        onClick={() => handleDelete(assignment.id)}
                                        title="Delete"
                                    >
                                        <Trash2 size={17} />
                                    </button>
                                </div>
                            </div>

                            <h3>{assignment.title}</h3>

                            <span className="assignment-subject">{assignment.subject}</span>

                            <div className={`assignment-status ${getAssignmentStatus(assignment.deadline).toLowerCase().replace(' ', '-')}`}>
                                {getAssignmentStatus(assignment.deadline)}
                            </div>

                            <p className="assignment-description">
                                {assignment.description || 'No description provided.'}
                            </p>

                            <div className="assignment-card-footer">
                                <span>
                                    <Calendar size={15} />
                                    {assignment.deadline || 'No deadline'}
                                </span>
                                <span>{assignment.maxMarks} marks</span>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {showForm && (
                <div className="assignment-modal-overlay">
                    <div className="assignment-modal">
                        <div className="assignment-modal-header">
                            <div>
                                <h2>{editingId ? 'Edit Assignment' : 'Create Assignment'}</h2>
                                <p>Enter the assignment details below.</p>
                            </div>

                            <button onClick={closeForm}>
                                <X size={21} />
                            </button>
                        </div>

                        <form onSubmit={handleSubmit}>
                            <label>Assignment Title *</label>
                            <input
                                name="title"
                                value={formData.title}
                                onChange={handleChange}
                                placeholder="e.g. Machine Learning Project"
                                required
                            />

                            <label>Subject / Course *</label>
                            <input
                                name="subject"
                                value={formData.subject}
                                onChange={handleChange}
                                placeholder="e.g. Computer Science"
                                required
                            />

                            <label>Description</label>
                            <textarea
                                name="description"
                                value={formData.description}
                                onChange={handleChange}
                                placeholder="Describe the assignment..."
                                rows="3"
                            />

                            <div className="assignment-form-row">
                                <div>
                                    <label>Deadline</label>
                                    <input
                                        type="date"
                                        name="deadline"
                                        value={formData.deadline}
                                        onChange={handleChange}
                                    />
                                </div>

                                <div>
                                    <label>Maximum Marks</label>
                                    <input
                                        type="number"
                                        name="maxMarks"
                                        min="1"
                                        value={formData.maxMarks}
                                        onChange={handleChange}
                                    />
                                </div>
                            </div>

                            <div className="assignment-form-actions">
                                <button type="button" onClick={closeForm}>
                                    Cancel
                                </button>
                                <button type="submit">
                                    {editingId ? 'Save Changes' : 'Create Assignment'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}

export default Assignments;