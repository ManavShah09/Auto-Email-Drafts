import { useState, useEffect } from 'react';
import { getDashboardStats, scanInbox } from '../api/client';

export default function Dashboard() {
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [scanning, setScanning] = useState(false);
    const [toast, setToast] = useState(null);

    const fetchStats = async () => {
        try {
            const res = await getDashboardStats();
            setStats(res.data);
        } catch (err) {
            console.error('Failed to load stats', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => { fetchStats(); }, []);

    const handleScan = async () => {
        setScanning(true);
        try {
            const res = await scanInbox();
            setToast({ type: 'success', message: res.data.message });
            fetchStats();
        } catch (err) {
            setToast({ type: 'error', message: err.response?.data?.detail || 'Scan failed' });
        } finally {
            setScanning(false);
            setTimeout(() => setToast(null), 4000);
        }
    };

    if (loading) {
        return <div className="loading"><div className="spinner" /> Loading dashboard...</div>;
    }

    return (
        <div>
            <div className="page-header flex justify-between items-center">
                <div>
                    <h2>Dashboard</h2>
                    <p>Overview of your email automation system</p>
                </div>
                <button className="btn btn-primary" onClick={handleScan} disabled={scanning}>
                    {scanning ? '⏳ Scanning...' : '🔄 Scan Inbox Now'}
                </button>
            </div>

            {/* Gmail Connection */}
            <div className="connection-card">
                <div className="connection-icon">📬</div>
                <div className="connection-info">
                    <h3>Gmail Connection</h3>
                    <p>{stats?.gmail_email || 'Not connected'}</p>
                </div>
                <span className={`badge ${stats?.gmail_connected ? 'connected' : 'disconnected'}`}>
                    {stats?.gmail_connected ? '● Connected' : '● Disconnected'}
                </span>
            </div>

            {/* Stats Grid */}
            <div className="stats-grid">
                <div className="stat-card blue">
                    <div className="stat-icon">📧</div>
                    <div className="stat-value">{stats?.total_emails || 0}</div>
                    <div className="stat-label">Emails Processed</div>
                </div>
                <div className="stat-card green">
                    <div className="stat-icon">✍️</div>
                    <div className="stat-value">{stats?.drafts_generated || 0}</div>
                    <div className="stat-label">Drafts Generated</div>
                </div>
                <div className="stat-card purple">
                    <div className="stat-icon">📄</div>
                    <div className="stat-value">{stats?.total_documents || 0}</div>
                    <div className="stat-label">RAG Documents</div>
                </div>
                <div className="stat-card cyan">
                    <div className="stat-icon">🎯</div>
                    <div className="stat-value">{stats?.active_intents || 0}</div>
                    <div className="stat-label">Active Intents</div>
                </div>
            </div>

            {toast && <div className={`toast ${toast.type}`}>{toast.message}</div>}
        </div>
    );
}
