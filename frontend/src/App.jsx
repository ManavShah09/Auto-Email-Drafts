import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import EmailViewer from './pages/EmailViewer';
import DocumentManager from './pages/DocumentManager';
import IntentConfig from './pages/IntentConfig';
import GmailSettings from './pages/GmailSettings';
import TestPage from './pages/TestPage';

function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/emails" element={<EmailViewer />} />
            <Route path="/documents" element={<DocumentManager />} />
            <Route path="/intents" element={<IntentConfig />} />
            <Route path="/gmail-settings" element={<GmailSettings />} />
            <Route path="/test" element={<TestPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
