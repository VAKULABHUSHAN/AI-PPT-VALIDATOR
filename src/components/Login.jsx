import { useState } from 'react';
import {
    Presentation,
    Mail,
    Lock,
    GraduationCap,
    UserRound,
    Eye,
    EyeOff,
    ShieldCheck,
    FileCheck,
    ChartNoAxesCombined,
} from 'lucide-react';

import '../App.css';

function Login({ onLogin }) {
    const [role, setRole] = useState('Student');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [error, setError] = useState('');

    const handleLogin = (e) => {
        e.preventDefault();

        if (!email.trim() || !password.trim()) {
            setError('Please enter your email and password.');
            return;
        }

        setError('');

        onLogin({
            email,
            role,
        });
    };

    return (
        <div className="login-page">

            {/* LEFT: BRANDING */}

            <section className="login-left">

                <div className="login-brand">
                    <div className="login-brand-icon">
                        <Presentation size={25} />
                    </div>

                    <span>PPT Validator</span>
                </div>

                <div className="login-left-content">

                    <span className="login-eyebrow">
                        SMARTER ACADEMIC EVALUATION
                    </span>

                    <h1>
                        Better presentations.
                        <br />
                        <span>Better outcomes.</span>
                    </h1>

                    <p className="login-description">
                        A unified academic workspace for managing,
                        submitting and evaluating presentations.
                    </p>

                    <div className="login-illustration">
                        <div className="illustration-card">
                            <div className="illustration-top">
                                <div className="illustration-icon">
                                    <Presentation size={27} />
                                </div>

                                <span>Presentation Review</span>

                                <ShieldCheck size={21} className="illustration-check" />
                            </div>

                            <div className="illustration-lines">
                                <div className="illustration-line long"></div>
                                <div className="illustration-line medium"></div>
                                <div className="illustration-line short"></div>
                            </div>

                            <div className="illustration-bottom">
                                <div>
                                    <FileCheck size={17} />
                                    <span>Submission Ready</span>
                                </div>

                                <ChartNoAxesCombined size={22} />
                            </div>
                        </div>
                    </div>

                    <div className="login-features">

                        <div>
                            <ShieldCheck size={18} />
                            <span>Structured Evaluation</span>
                        </div>

                        <div>
                            <UsersIcon />
                            <span>Collaborative Submissions</span>
                        </div>

                    </div>

                </div>

                <div className="login-left-footer">
                    Academic Workspace · PPT Validator
                </div>

            </section>


            {/* RIGHT: LOGIN FORM */}

            <section className="login-right">

                <div className="login-form-container">

                    <div className="login-heading">
                        <span className="login-form-eyebrow">
                            YOUR WORKSPACE AWAITS
                        </span>

                        <h2>Welcome back</h2>

                        <p>
                            {role === 'Student'
                                ? 'Access your groups, assignments and presentation submissions.'
                                : 'Manage assignments, review submissions and evaluate presentations.'}
                        </p>
                    </div>


                    {/* ROLE SELECTION */}

                    <div className="role-selector">

                        <button
                            type="button"
                            className={
                                role === 'Student'
                                    ? 'role-option active'
                                    : 'role-option'
                            }
                            onClick={() => setRole('Student')}
                        >
                            <GraduationCap size={19} />
                            <span>Student</span>
                        </button>

                        <button
                            type="button"
                            className={
                                role === 'Professor'
                                    ? 'role-option active'
                                    : 'role-option'
                            }
                            onClick={() => setRole('Professor')}
                        >
                            <UserRound size={19} />
                            <span>Professor</span>
                        </button>

                    </div>


                    {/* LOGIN FORM */}

                    <form onSubmit={handleLogin}>

                        <label>Email Address</label>

                        <div className="login-input">
                            <Mail size={18} />

                            <input
                                type="email"
                                placeholder="Enter your email address"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                required
                            />
                        </div>


                        <label>Password</label>

                        <div className="login-input">
                            <Lock size={18} />

                            <input
                                type={showPassword ? 'text' : 'password'}
                                placeholder="Enter your password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                            />

                            <button
                                type="button"
                                className="password-toggle"
                                onClick={() => setShowPassword(!showPassword)}
                                aria-label={showPassword ? 'Hide password' : 'Show password'}
                            >
                                {showPassword ? (
                                    <EyeOff size={18} />
                                ) : (
                                    <Eye size={18} />
                                )}
                            </button>

                        </div>


                        <button type="submit" className="login-submit">
                            Sign In
                        </button>
                        {error && (
                            <p className="login-error">
                                {error}
                            </p>
                        )}

                    </form>


                    <div className="login-security">
                        <ShieldCheck size={16} />
                        <span>Secure Academic Workspace</span>
                    </div>

                </div>

                <div className="login-right-footer">
                    © 2026 PPT Validator. All rights reserved.
                </div>

            </section>

        </div>
    );
}

function UsersIcon() {
    return <GraduationCap size={18} />;
}

export default Login;