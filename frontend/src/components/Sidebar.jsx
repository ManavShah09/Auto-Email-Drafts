import { NavLink } from 'react-router-dom';

export default function Sidebar() {
    const links = [
        { to: '/', icon: '📊', label: 'Dashboard' },
        { to: '/emails', icon: '📧', label: 'Emails' },
        { to: '/documents', icon: '📄', label: 'Documents' },
        { to: '/intents', icon: '🎯', label: 'Intents' },
        { to: '/gmail-settings', icon: '⚙️', label: 'Gmail Settings' },
        { to: '/test', icon: '🧪', label: 'Test Lab' },
    ];

    return (
        <aside className="sidebar">
            <div className="sidebar-logo">
                <h1>AutoDraft AI</h1>
                <div className="subtitle">Email Intelligence</div>
            </div>
            <nav className="sidebar-nav">
                {links.map((link) => (
                    <NavLink
                        key={link.to}
                        to={link.to}
                        className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                        end={link.to === '/'}
                    >
                        <span className="icon">{link.icon}</span>
                        {link.label}
                    </NavLink>
                ))}
            </nav>
        </aside>
    );
}
