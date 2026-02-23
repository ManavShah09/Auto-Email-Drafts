import { useState } from 'react';
import { testClassify } from '../api/client';

export default function TestPage() {
    const [subject, setSubject] = useState('');
    const [sender, setSender] = useState('');
    const [body, setBody] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleTest = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        setResult(null);
        try {
            const res = await testClassify({ email_body: body, subject, sender });
            setResult(res.data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Classification failed. Make sure intents are configured.');
        } finally {
            setLoading(false);
        }
    };

    const exampleEmails = [
        {
            label: '💼 Job Recruitment',
            subject: 'Exciting AI Developer opportunity at TechCorp',
            sender: 'jane.recruiter@techcorp.com',
            body: `Hi,\n\nI came across your profile and was impressed by your experience in AI/ML. We have an exciting opportunity for a Senior AI Developer at TechCorp.\n\nThe role involves working on cutting-edge NLP projects with a talented team. We offer competitive compensation and great benefits.\n\nWould you be interested in discussing this further?\n\nBest regards,\nJane Smith\nTalent Acquisition, TechCorp`,
        },
        {
            label: '📄 Document Request',
            subject: 'Documents you requested',
            sender: 'colleague@company.com',
            body: `Hi,\n\nPlease find attached the project documentation and API specifications you asked for yesterday during our meeting.\n\nLet me know if you need anything else.\n\nThanks,\nMike`,
        },
        {
            label: '📅 Meeting Request',
            subject: 'Can we schedule a call this week?',
            sender: 'partner@startup.io',
            body: `Hello,\n\nI'd like to schedule a meeting to discuss our potential collaboration on the data pipeline project.\n\nAre you available this Thursday or Friday afternoon? We can do a 30-minute call.\n\nLooking forward to hearing from you.\n\nBest,\nAlex`,
        },
    ];

    const loadExample = (example) => {
        setSubject(example.subject);
        setSender(example.sender);
        setBody(example.body);
        setResult(null);
        setError(null);
    };

    return (
        <div>
            <div className="page-header">
                <h2>Test Lab</h2>
                <p>Test intent classification and draft generation without Gmail</p>
            </div>

            {/* Example Emails */}
            <div className="flex gap-12 mb-24" style={{ flexWrap: 'wrap' }}>
                {exampleEmails.map((ex, i) => (
                    <button key={i} className="btn btn-ghost btn-sm" onClick={() => loadExample(ex)}>
                        {ex.label}
                    </button>
                ))}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', alignItems: 'start' }}>
                {/* Input */}
                <div className="card">
                    <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: 16 }}>📩 Email Input</h3>
                    <form onSubmit={handleTest}>
                        <div className="form-group">
                            <label>Subject</label>
                            <input className="form-input" value={subject} onChange={(e) => setSubject(e.target.value)}
                                placeholder="Email subject line" />
                        </div>
                        <div className="form-group">
                            <label>Sender</label>
                            <input className="form-input" value={sender} onChange={(e) => setSender(e.target.value)}
                                placeholder="sender@example.com" />
                        </div>
                        <div className="form-group">
                            <label>Email Body</label>
                            <textarea className="form-textarea" value={body} onChange={(e) => setBody(e.target.value)}
                                placeholder="Paste the email body content here..."
                                required style={{ minHeight: '200px' }} />
                        </div>
                        <button type="submit" className="btn btn-primary" disabled={loading} style={{ width: '100%' }}>
                            {loading ? '⏳ Classifying & Generating...' : '🚀 Classify & Generate Draft'}
                        </button>
                    </form>
                </div>

                {/* Output */}
                <div className="card">
                    <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: 16 }}>📤 Result</h3>

                    {loading && (
                        <div className="loading"><div className="spinner" /> Processing...</div>
                    )}

                    {error && (
                        <div style={{
                            padding: '14px 18px', background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)',
                            borderRadius: 'var(--radius-sm)', color: 'var(--accent-red)', fontSize: '0.85rem',
                        }}>
                            ⚠️ {error}
                        </div>
                    )}

                    {result && (
                        <div>
                            <div className="flex items-center gap-12 mb-16">
                                <span className="badge intent" style={{ fontSize: '0.85rem', padding: '6px 16px' }}>
                                    🎯 {result.intent_name}
                                </span>
                                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                                    {(result.confidence * 100).toFixed(0)}% confidence
                                </span>
                            </div>

                            <div className="email-section">
                                <div className="email-section-title">Generated Draft Reply</div>
                                <div className="email-section-content" style={{
                                    borderColor: 'rgba(59, 130, 246, 0.2)',
                                    background: 'rgba(59, 130, 246, 0.03)',
                                    minHeight: '200px',
                                }}>
                                    {result.generated_draft}
                                </div>
                            </div>
                        </div>
                    )}

                    {!loading && !error && !result && (
                        <div className="empty-state" style={{ padding: '40px 20px' }}>
                            <div className="empty-icon">🧪</div>
                            <h3>Ready to test</h3>
                            <p>Enter an email or load an example, then click classify.</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
