import { useState, useEffect } from 'react';
import { getIntents, createIntent, updateIntent, deleteIntent } from '../api/client';

export default function IntentConfig() {
    const [intents, setIntents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [editIntent, setEditIntent] = useState(null);
    const [toast, setToast] = useState(null);

    // Form
    const [name, setName] = useState('');
    const [description, setDescription] = useState('');
    const [template, setTemplate] = useState('');
    const [isActive, setIsActive] = useState(true);
    const [saving, setSaving] = useState(false);

    const fetchIntents = async () => {
        try {
            const res = await getIntents();
            setIntents(res.data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => { fetchIntents(); }, []);

    const showToast = (type, message) => {
        setToast({ type, message });
        setTimeout(() => setToast(null), 3500);
    };

    const resetForm = () => {
        setName('');
        setDescription('');
        setTemplate('');
        setIsActive(true);
        setEditIntent(null);
        setShowModal(false);
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        try {
            const data = { name, description, response_template: template, is_active: isActive };
            if (editIntent) {
                await updateIntent(editIntent.id, data);
                showToast('success', 'Intent updated');
            } else {
                await createIntent(data);
                showToast('success', 'Intent created');
            }
            resetForm();
            fetchIntents();
        } catch (err) {
            showToast('error', err.response?.data?.detail || 'Operation failed');
        } finally {
            setSaving(false);
        }
    };

    const handleEdit = (intent) => {
        setEditIntent(intent);
        setName(intent.name);
        setDescription(intent.description || '');
        setTemplate(intent.response_template || '');
        setIsActive(intent.is_active);
        setShowModal(true);
    };

    const handleDelete = async (id) => {
        if (!confirm('Delete this intent?')) return;
        try {
            await deleteIntent(id);
            showToast('success', 'Intent deleted');
            fetchIntents();
        } catch (err) {
            showToast('error', 'Delete failed');
        }
    };

    const toggleActive = async (intent) => {
        try {
            await updateIntent(intent.id, { is_active: !intent.is_active });
            fetchIntents();
        } catch (err) {
            showToast('error', 'Toggle failed');
        }
    };

    if (loading) {
        return <div className="loading"><div className="spinner" /> Loading intents...</div>;
    }

    return (
        <div>
            <div className="page-header flex justify-between items-center">
                <div>
                    <h2>Intent Configuration</h2>
                    <p>Define email categories and response templates</p>
                </div>
                <button className="btn btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
                    ➕ Add Intent
                </button>
            </div>

            {intents.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">🎯</div>
                    <h3>No intents configured</h3>
                    <p>Default intents are created on first backend startup.</p>
                </div>
            ) : (
                <div style={{ display: 'grid', gap: '16px' }}>
                    {intents.map((intent) => (
                        <div key={intent.id} className="card">
                            <div className="flex justify-between items-center">
                                <div className="flex items-center gap-16">
                                    <h3 style={{ fontSize: '1rem', fontWeight: 600 }}>{intent.name}</h3>
                                    <span className={`badge ${intent.is_active ? 'active' : 'inactive'}`}>
                                        {intent.is_active ? 'Active' : 'Inactive'}
                                    </span>
                                </div>
                                <div className="flex gap-8">
                                    <label className="toggle" title="Toggle active">
                                        <input type="checkbox" checked={intent.is_active} onChange={() => toggleActive(intent)} />
                                        <span className="toggle-slider"></span>
                                    </label>
                                    <button className="btn btn-ghost btn-sm" onClick={() => handleEdit(intent)}>Edit</button>
                                    <button className="btn btn-danger btn-sm" onClick={() => handleDelete(intent.id)}>Delete</button>
                                </div>
                            </div>
                            {intent.description && (
                                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: 8 }}>
                                    {intent.description}
                                </p>
                            )}
                            {intent.response_template && (
                                <div style={{
                                    marginTop: '12px', padding: '10px 14px', background: 'var(--bg-glass)',
                                    borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)',
                                    fontSize: '0.8rem', color: 'var(--text-muted)', fontStyle: 'italic',
                                }}>
                                    📝 {intent.response_template}
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}

            {/* Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={(e) => e.target === e.currentTarget && resetForm()}>
                    <div className="modal">
                        <div className="modal-header">
                            <h3>{editIntent ? 'Edit Intent' : 'Add Intent'}</h3>
                            <button className="modal-close" onClick={resetForm}>&times;</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            <div className="form-group">
                                <label>Intent Name</label>
                                <input className="form-input" value={name} onChange={(e) => setName(e.target.value)}
                                    placeholder="e.g. Job Recruitment" required />
                            </div>
                            <div className="form-group">
                                <label>Description</label>
                                <textarea className="form-textarea" value={description} onChange={(e) => setDescription(e.target.value)}
                                    placeholder="Describe what kind of emails belong to this intent..."
                                    style={{ minHeight: '80px' }} />
                            </div>
                            <div className="form-group">
                                <label>Response Template / Guidelines</label>
                                <textarea className="form-textarea" value={template} onChange={(e) => setTemplate(e.target.value)}
                                    placeholder="Instructions for drafting replies for this intent..."
                                    style={{ minHeight: '100px' }} />
                            </div>
                            <div className="toggle-wrap mb-16">
                                <label className="toggle">
                                    <input type="checkbox" checked={isActive} onChange={(e) => setIsActive(e.target.checked)} />
                                    <span className="toggle-slider"></span>
                                </label>
                                <span className="toggle-label">Active</span>
                            </div>
                            <div className="modal-actions">
                                <button type="button" className="btn btn-ghost" onClick={resetForm}>Cancel</button>
                                <button type="submit" className="btn btn-primary" disabled={saving}>
                                    {saving ? 'Saving...' : editIntent ? 'Update Intent' : 'Create Intent'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {toast && <div className={`toast ${toast.type}`}>{toast.message}</div>}
        </div>
    );
}
