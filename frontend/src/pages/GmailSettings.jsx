import { useState, useEffect, useRef } from 'react';
import {
    getGmailStatus, initGmailAuth, disconnectGmail,
    uploadCredentials, getSettings, updateSettings,
} from '../api/client';

export default function GmailSettings() {
    const [status, setStatus] = useState({ connected: false, email: null });
    const [settings, setSettings] = useState(null);
    const [loading, setLoading] = useState(true);
    const [toast, setToast] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [connecting, setConnecting] = useState(false);
    const fileRef = useRef();

    const showToast = (type, message) => {
        setToast({ type, message });
        setTimeout(() => setToast(null), 3500);
    };

    const fetchAll = async () => {
        try {
            const [statusRes, settingsRes] = await Promise.all([getGmailStatus(), getSettings()]);
            setStatus(statusRes.data);
            setSettings(settingsRes.data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => { fetchAll(); }, []);

    const handleUploadCredentials = async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        setUploading(true);
        try {
            await uploadCredentials(file);
            showToast('success', 'Credentials uploaded successfully');
        } catch (err) {
            showToast('error', err.response?.data?.detail || 'Upload failed');
        } finally {
            setUploading(false);
        }
    };

    const handleConnect = async () => {
        setConnecting(true);
        try {
            const res = await initGmailAuth();
            // Open OAuth URL in new tab
            window.open(res.data.auth_url, '_blank');
            showToast('info', 'Complete the Google sign-in in the new tab, then refresh this page.');
        } catch (err) {
            showToast('error', err.response?.data?.detail || 'Auth init failed');
        } finally {
            setConnecting(false);
        }
    };

    const handleDisconnect = async () => {
        if (!confirm('Disconnect Gmail account? The scheduler will stop.')) return;
        try {
            await disconnectGmail();
            showToast('success', 'Gmail disconnected');
            fetchAll();
        } catch (err) {
            showToast('error', 'Disconnect failed');
        }
    };

    const handleUpdateSettings = async (field, value) => {
        try {
            await updateSettings({ [field]: value });
            fetchAll();
            showToast('success', 'Settings updated');
        } catch (err) {
            showToast('error', 'Update failed');
        }
    };

    if (loading) {
        return <div className="loading"><div className="spinner" /> Loading settings...</div>;
    }

    return (
        <div>
            <div className="page-header">
                <h2>Gmail Settings</h2>
                <p>Connect your Gmail account and configure scanning</p>
            </div>

            {/* Connection Status */}
            <div className="connection-card">
                <div className="connection-icon">📬</div>
                <div className="connection-info">
                    <h3>{status.connected ? 'Gmail Connected' : 'Gmail Not Connected'}</h3>
                    <p>{status.email || 'Connect your Gmail account to start processing emails'}</p>
                </div>
                <span className={`badge ${status.connected ? 'connected' : 'disconnected'}`}>
                    {status.connected ? '● Connected' : '● Disconnected'}
                </span>
            </div>

            {/* Step 1: Upload Credentials */}
            <div className="card mb-24">
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: 8 }}>
                    Step 1: Upload OAuth Credentials
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: 16 }}>
                    Download <code>credentials.json</code> from Google Cloud Console → APIs & Services → Credentials → OAuth 2.0 Client IDs
                </p>
                <div className="flex gap-12">
                    <button className="btn btn-ghost" onClick={() => fileRef.current?.click()} disabled={uploading}>
                        {uploading ? 'Uploading...' : '📁 Upload credentials.json'}
                    </button>
                    <input ref={fileRef} type="file" accept=".json" style={{ display: 'none' }}
                        onChange={handleUploadCredentials} />
                </div>
            </div>

            {/* Step 2: Connect */}
            <div className="card mb-24">
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: 8 }}>
                    Step 2: Connect Gmail Account
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: 16 }}>
                    This will open a Google sign-in window. After completing it, refresh this page.
                </p>
                <div className="flex gap-12">
                    {status.connected ? (
                        <button className="btn btn-danger" onClick={handleDisconnect}>
                            🔌 Disconnect Gmail
                        </button>
                    ) : (
                        <button className="btn btn-success" onClick={handleConnect} disabled={connecting}>
                            {connecting ? 'Opening...' : '🔗 Connect Gmail'}
                        </button>
                    )}
                    <button className="btn btn-ghost" onClick={fetchAll}>🔄 Refresh Status</button>
                </div>
            </div>

            {/* Step 3: Scanner Settings */}
            <div className="card">
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: 16 }}>
                    Step 3: Auto-Scan Settings
                </h3>

                <div className="form-group">
                    <label>Scan Interval (minutes)</label>
                    <div className="flex gap-12 items-center">
                        <input
                            className="form-input"
                            type="number"
                            min="1"
                            max="60"
                            value={settings?.scan_interval_minutes || 5}
                            onChange={(e) => setSettings({ ...settings, scan_interval_minutes: parseInt(e.target.value) })}
                            style={{ width: '120px' }}
                        />
                        <button className="btn btn-ghost btn-sm"
                            onClick={() => handleUpdateSettings('scan_interval_minutes', settings?.scan_interval_minutes)}>
                            Save
                        </button>
                    </div>
                </div>

                <div className="toggle-wrap">
                    <label className="toggle">
                        <input type="checkbox"
                            checked={settings?.is_active || false}
                            onChange={(e) => handleUpdateSettings('is_active', e.target.checked)} />
                        <span className="toggle-slider"></span>
                    </label>
                    <span className="toggle-label">
                        {settings?.is_active ? 'Auto-scanner is running' : 'Auto-scanner is paused'}
                    </span>
                </div>
            </div>

            {toast && <div className={`toast ${toast.type}`}>{toast.message}</div>}
        </div>
    );
}
