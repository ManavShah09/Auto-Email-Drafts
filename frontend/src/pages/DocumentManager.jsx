import { useState, useEffect, useRef } from 'react';
import { getDocuments, uploadDocument, createDocument, updateDocument, deleteDocument } from '../api/client';

export default function DocumentManager() {
    const [docs, setDocs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [editDoc, setEditDoc] = useState(null);
    const [toast, setToast] = useState(null);

    // Form state
    const [title, setTitle] = useState('');
    const [content, setContent] = useState('');
    const [file, setFile] = useState(null);
    const [mode, setMode] = useState('text'); // 'text' or 'file'
    const [saving, setSaving] = useState(false);
    const fileRef = useRef();

    const fetchDocs = async () => {
        try {
            const res = await getDocuments();
            setDocs(res.data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => { fetchDocs(); }, []);

    const showToast = (type, message) => {
        setToast({ type, message });
        setTimeout(() => setToast(null), 3500);
    };

    const resetForm = () => {
        setTitle('');
        setContent('');
        setFile(null);
        setMode('text');
        setEditDoc(null);
        setShowModal(false);
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        try {
            if (editDoc) {
                await updateDocument(editDoc.id, { title, content });
                showToast('success', 'Document updated & re-embedded');
            } else if (mode === 'file' && file) {
                await uploadDocument(file, title);
                showToast('success', 'Document uploaded & embedded');
            } else {
                await createDocument({ title, content, file_type: 'text' });
                showToast('success', 'Document created & embedded');
            }
            resetForm();
            fetchDocs();
        } catch (err) {
            showToast('error', err.response?.data?.detail || 'Operation failed');
        } finally {
            setSaving(false);
        }
    };

    const handleEdit = (doc) => {
        setEditDoc(doc);
        setTitle(doc.title);
        setContent(doc.content);
        setMode('text');
        setShowModal(true);
    };

    const handleDelete = async (id) => {
        if (!confirm('Delete this document? This cannot be undone.')) return;
        try {
            await deleteDocument(id);
            showToast('success', 'Document deleted');
            fetchDocs();
        } catch (err) {
            showToast('error', 'Delete failed');
        }
    };

    if (loading) {
        return <div className="loading"><div className="spinner" /> Loading documents...</div>;
    }

    return (
        <div>
            <div className="page-header flex justify-between items-center">
                <div>
                    <h2>RAG Documents</h2>
                    <p>Manage documents used for context-aware draft generation</p>
                </div>
                <button className="btn btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
                    ➕ Add Document
                </button>
            </div>

            {docs.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">📄</div>
                    <h3>No documents yet</h3>
                    <p>Upload your resume, skills document, or any reference material.</p>
                </div>
            ) : (
                <div className="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Title</th>
                                <th>File</th>
                                <th>Type</th>
                                <th>Date</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {docs.map((doc) => (
                                <tr key={doc.id}>
                                    <td style={{ fontWeight: 500, color: 'var(--text-primary)' }}>{doc.title}</td>
                                    <td>{doc.file_name || '—'}</td>
                                    <td><span className="badge intent">{doc.file_type || 'text'}</span></td>
                                    <td>{new Date(doc.created_at).toLocaleDateString()}</td>
                                    <td>
                                        <div className="flex gap-8">
                                            <button className="btn btn-ghost btn-sm" onClick={() => handleEdit(doc)}>Edit</button>
                                            <button className="btn btn-danger btn-sm" onClick={() => handleDelete(doc.id)}>Delete</button>
                                        </div>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {/* Add/Edit Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={(e) => e.target === e.currentTarget && resetForm()}>
                    <div className="modal">
                        <div className="modal-header">
                            <h3>{editDoc ? 'Edit Document' : 'Add Document'}</h3>
                            <button className="modal-close" onClick={resetForm}>&times;</button>
                        </div>

                        <form onSubmit={handleSubmit}>
                            {!editDoc && (
                                <div className="flex gap-12 mb-16">
                                    <button type="button" className={`btn ${mode === 'text' ? 'btn-primary' : 'btn-ghost'} btn-sm`}
                                        onClick={() => setMode('text')}>✏️ Text Input</button>
                                    <button type="button" className={`btn ${mode === 'file' ? 'btn-primary' : 'btn-ghost'} btn-sm`}
                                        onClick={() => setMode('file')}>📁 Upload File</button>
                                </div>
                            )}

                            <div className="form-group">
                                <label>Title</label>
                                <input className="form-input" value={title} onChange={(e) => setTitle(e.target.value)}
                                    placeholder="e.g. My Resume, Skills Summary" required />
                            </div>

                            {(mode === 'text' || editDoc) ? (
                                <div className="form-group">
                                    <label>Content</label>
                                    <textarea className="form-textarea" value={content} onChange={(e) => setContent(e.target.value)}
                                        placeholder="Paste your document content here..." required
                                        style={{ minHeight: '200px' }} />
                                </div>
                            ) : (
                                <div className="form-group">
                                    <label>Upload File (TXT, PDF, DOCX)</label>
                                    <div className="file-upload-area" onClick={() => fileRef.current?.click()}>
                                        <div className="upload-icon">📂</div>
                                        <p>Click to select a file</p>
                                        {file && <div className="file-name">{file.name}</div>}
                                        <input ref={fileRef} type="file" accept=".txt,.pdf,.docx,.doc,.md,.csv,.json"
                                            style={{ display: 'none' }} onChange={(e) => setFile(e.target.files[0])} />
                                    </div>
                                </div>
                            )}

                            <div className="modal-actions">
                                <button type="button" className="btn btn-ghost" onClick={resetForm}>Cancel</button>
                                <button type="submit" className="btn btn-primary" disabled={saving}>
                                    {saving ? 'Saving...' : editDoc ? 'Update & Re-embed' : 'Save & Embed'}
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
