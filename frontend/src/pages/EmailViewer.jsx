import { useState, useEffect } from 'react';
import { getEmails } from '../api/client';

export default function EmailViewer() {
    const [emails, setEmails] = useState([]);
    const [loading, setLoading] = useState(true);
    const [expandedId, setExpandedId] = useState(null);

    useEffect(() => {
        (async () => {
            try {
                const res = await getEmails();
                setEmails(res.data);
            } catch (err) {
                console.error('Failed to load emails', err);
            } finally {
                setLoading(false);
            }
        })();
    }, []);

    const formatDate = (d) => {
        if (!d) return '';
        return new Date(d).toLocaleDateString('en-US', {
            month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit',
        });
    };

    if (loading) {
        return <div className="loading"><div className="spinner" /> Loading emails...</div>;
    }

    return (
        <div>
            <div className="page-header">
                <h2>Processed Emails</h2>
                <p>Emails that have been classified and draft replies generated</p>
            </div>

            {emails.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">📭</div>
                    <h3>No emails processed yet</h3>
                    <p>Connect Gmail and scan your inbox to start processing emails.</p>
                </div>
            ) : (
                <div className="email-list">
                    {emails.map((email) => (
                        <div
                            key={email.id}
                            className={`email-item ${expandedId === email.id ? 'expanded' : ''}`}
                            onClick={() => setExpandedId(expandedId === email.id ? null : email.id)}
                        >
                            <div className="email-item-header">
                                <div style={{ flex: 1 }}>
                                    <div className="flex items-center gap-12">
                                        <span className="email-sender">{email.sender_name || email.sender}</span>
                                        {email.intent_name && (
                                            <span className="badge intent">{email.intent_name}</span>
                                        )}
                                        {email.draft_generated && (
                                            <span className="badge active">Draft ✓</span>
                                        )}
                                    </div>
                                    <div className="email-subject">{email.subject}</div>
                                </div>
                                <div style={{ textAlign: 'right' }}>
                                    <div className="email-date">{formatDate(email.received_at)}</div>
                                    {email.confidence_score != null && (
                                        <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 4 }}>
                                            {(email.confidence_score * 100).toFixed(0)}% confidence
                                        </div>
                                    )}
                                </div>
                            </div>

                            {expandedId === email.id && (
                                <div className="email-body-preview">
                                    <div className="email-section">
                                        <div className="email-section-title">Original Email</div>
                                        <div className="email-section-content">{email.body_text}</div>
                                    </div>
                                    {email.draft_body && (
                                        <div className="email-section">
                                            <div className="email-section-title">Generated Draft Reply</div>
                                            <div className="email-section-content" style={{
                                                borderColor: 'rgba(59, 130, 246, 0.2)',
                                                background: 'rgba(59, 130, 246, 0.03)',
                                            }}>
                                                {email.draft_body}
                                            </div>
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
