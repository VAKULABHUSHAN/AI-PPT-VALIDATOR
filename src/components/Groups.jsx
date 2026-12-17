import { useState } from 'react';
import {
    Users,
    FileText,
    Presentation,
    Calendar,
    CheckCircle2,
} from 'lucide-react';

function Groups() {
    const [groups] = useState(() => {
        const savedGroups = JSON.parse(
            localStorage.getItem('pptGroups') || '{}'
        );

        return Object.values(savedGroups);
    });

    const [submissions] = useState(() =>
        JSON.parse(localStorage.getItem('pptSubmissions') || '[]')
    );
    const [searchTerm, setSearchTerm] = useState('');

    const filteredGroups = groups.filter((group) =>
        group.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        group.code.toLowerCase().includes(searchTerm.toLowerCase())
    );

    return (
        <div className="groups-page">

            <div className="groups-page-header">
                <div>
                    <h2>Student Groups</h2>
                    <p>View student groups and track their presentation submissions.</p>
                </div>

                <div className="groups-total">
                    <Users size={20} />
                    <span>{groups.length} Groups</span>
                </div>
            </div>
            <div className="groups-search">
                <input
                    type="text"
                    placeholder="Search by group name or group code..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                />
            </div>

            {filteredGroups.length === 0 ? (

                <div className="groups-empty">
                    <Users size={40} />
                    <h3>
                        {searchTerm ? 'No matching groups found' : 'No student groups yet'}
                    </h3>

                    <p>
                        {searchTerm
                            ? 'Try searching with another group name or code.'
                            : 'Groups created by students will appear here.'}
                    </p>
                </div>

            ) : (

                <div className="groups-grid">

                    {filteredGroups.map((group) => {

                        const groupSubmissions = submissions.filter(
                            (submission) => submission.groupCode === group.code
                        );

                        return (
                            <div className="professor-group-card" key={group.code}>

                                <div className="professor-group-heading">
                                    <div className="group-icon">
                                        <Users size={23} />
                                    </div>

                                    <div>
                                        <h3>{group.name}</h3>
                                        <span>Group Code: {group.code}</span>
                                    </div>
                                </div>

                                <div className="professor-group-members">
                                    <h4>
                                        Members ({group.members.length})
                                    </h4>

                                    {group.members.map((member) => (
                                        <div className="professor-group-member" key={member.email}>
                                            <div className="member-avatar">
                                                {member.name.charAt(0).toUpperCase()}
                                            </div>

                                            <div>
                                                <strong>{member.name}</strong>
                                                <p>{member.email}</p>
                                            </div>
                                        </div>
                                    ))}
                                </div>

                                <div className="professor-group-submissions">
                                    <h4>
                                        <Presentation size={17} />
                                        Submissions ({groupSubmissions.length})
                                    </h4>

                                    {groupSubmissions.length === 0 ? (
                                        <p className="no-group-submission">
                                            No presentations submitted yet.
                                        </p>
                                    ) : (
                                        groupSubmissions.map((submission) => (
                                            <div className="group-submission-item" key={submission.id}>
                                                <FileText size={19} />

                                                <div>
                                                    <strong>{submission.assignment}</strong>
                                                    <p>{submission.filename}</p>
                                                    <span>
                                                        <Calendar size={13} />
                                                        {new Date(submission.uploadedAt).toLocaleDateString()}
                                                    </span>
                                                </div>

                                                <CheckCircle2 size={18} className="group-submission-check" />
                                            </div>
                                        ))
                                    )}
                                </div>

                            </div>
                        );
                    })}

                </div>
            )}

        </div>
    );
}

export default Groups;