import { useState, type FormEvent } from 'react'

interface LoginPageProps {
  onLoginSuccess: (token: string, role: string) => void
}

export function LoginPage({ onLoginSuccess }: LoginPageProps) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setLoading(true)

    try {
      const response = await fetch('http://127.0.0.1:8000/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.detail || 'Login failed')
      }

      const data = await response.json()
      localStorage.setItem('token', data.access_token)
      localStorage.setItem('role', data.role || 'viewer')
      onLoginSuccess(data.access_token, data.role || 'viewer')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="login-container">
      <div className="login-box">
        <div className="brand-mark">NP</div>
        <h1>NetPulse</h1>
        <p>Network Monitoring System</p>
        <form onSubmit={handleSubmit}>
          <label>
            Username
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              autoFocus
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
          {error && <p className="error-message">{error}</p>}
          <button className="primary-button" type="submit" disabled={loading}>
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>
        <div className="demo-credentials">
          <p><strong>Demo Accounts:</strong></p>
          <p>Admin: admin_user / AdminPassword123!</p>
          <p>Viewer: viewer_user / ViewerPassword123!</p>
        </div>
      </div>
      <style>{`
        .login-container {
          display: flex;
          align-items: center;
          justify-content: center;
          min-height: 100vh;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .login-box {
          background: white;
          padding: 40px;
          border-radius: 8px;
          box-shadow: 0 10px 25px rgba(0,0,0,0.2);
          width: 100%;
          max-width: 400px;
          text-align: center;
        }
        .brand-mark {
          font-size: 48px;
          font-weight: bold;
          color: #667eea;
          margin-bottom: 10px;
        }
        .login-box h1 {
          margin: 10px 0 5px;
          color: #333;
        }
        .login-box p {
          color: #666;
          margin-bottom: 30px;
        }
        .login-box form {
          display: flex;
          flex-direction: column;
          gap: 15px;
        }
        .login-box label {
          text-align: left;
          display: flex;
          flex-direction: column;
          gap: 5px;
          font-weight: 500;
          color: #333;
        }
        .login-box input {
          padding: 10px;
          border: 1px solid #ddd;
          border-radius: 4px;
          font-size: 14px;
        }
        .login-box input:focus {
          outline: none;
          border-color: #667eea;
          box-shadow: 0 0 0 2px rgba(102,126,234,0.1);
        }
        .primary-button {
          background: #667eea;
          color: white;
          border: none;
          padding: 10px;
          border-radius: 4px;
          font-size: 16px;
          cursor: pointer;
          margin-top: 10px;
        }
        .primary-button:hover:not(:disabled) {
          background: #5568d3;
        }
        .primary-button:disabled {
          opacity: 0.6;
          cursor: not-allowed;
        }
        .error-message {
          color: #e74c3c;
          font-size: 14px;
          margin: -5px 0 5px 0;
        }
        .demo-credentials {
          margin-top: 30px;
          padding-top: 20px;
          border-top: 1px solid #eee;
          font-size: 12px;
          color: #666;
          text-align: left;
        }
        .demo-credentials p {
          margin: 5px 0;
        }
      `}</style>
    </main>
  )
}
