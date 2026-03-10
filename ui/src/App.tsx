import { useState } from 'react'

interface MessageResponse {
    response: string;
    thought: string;
    action: any;
}

function App() {
    const [prompt, setPrompt] = useState('')
    const [loading, setLoading] = useState(false)
    const [history, setHistory] = useState<MessageResponse[]>([])

    const handleSubmit = async () => {
        if (!prompt.trim()) return
        setLoading(true)
        try {
            const res = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt })
            })
            const data = await res.json()
            setHistory([data, ...history])
            setPrompt('')
        } catch (err) {
            console.error(err)
            alert("Failed to connect to backend")
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="dashboard">
            <h1>Agentic ETL Pipeline</h1>

            <div className="card">
                <div className="input-group">
                    <span className="label">Agent Prompt</span>
                    <textarea
                        placeholder="E.g., Clone repo X, check BigQuery datasets, and create a JIRA bug if MySQL schema is invalid..."
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                    />
                    <button onClick={handleSubmit} disabled={loading}>
                        {loading ? 'Processing...' : 'Send to Agent'}
                    </button>
                </div>
            </div>

            <div className="response-area">
                {history.length === 0 && (
                    <div className="card">
                        <span className="label">History</span>
                        <p style={{ opacity: 0.6 }}>No interactions yet.</p>
                    </div>
                )}

                {history.map((item, i) => (
                    <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                        <div className="card thought-card">
                            <span className="label">Agent Thought</span>
                            <p>{item.thought}</p>
                        </div>
                        {item.action && (
                            <div className="card action-card">
                                <span className="label">Proposed Action</span>
                                <pre>{JSON.stringify(item.action, null, 2)}</pre>
                            </div>
                        )}
                        <div className="card" style={{ opacity: 0.8 }}>
                            <span className="label">Raw Response</span>
                            <p style={{ fontSize: '0.9rem' }}>{item.response}</p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    )
}

export default App
