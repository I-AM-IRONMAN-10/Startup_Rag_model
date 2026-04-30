"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";

export default function AdminDashboard() {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [reindexing, setReindexing] = useState(false);
  
  // CEO Config State
  const [groqKey, setGroqKey] = useState("");
  const [groqModel, setGroqModel] = useState("llama3-70b-8192");
  const [savingConfig, setSavingConfig] = useState(false);

  const router = useRouter();

  useEffect(() => {
    const role = localStorage.getItem("role");
    if (role !== "CEO/Admin") {
      router.push("/dashboard");
      return;
    }
    fetchLogs();
    fetchConfig();
  }, [router]);

  const fetchConfig = async () => {
    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/api/v1/admin/config", {
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setGroqKey(data.groq_api_key || "");
        setGroqModel(data.groq_model || "llama3-70b-8192");
      }
    } catch (err) {
      console.error("Error fetching config", err);
    }
  };

  const saveConfig = async () => {
    setSavingConfig(true);
    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/api/v1/admin/config", {
        method: "POST",
        headers: { 
          "Authorization": `Bearer ${token}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          groq_api_key: groqKey,
          groq_model: groqModel
        })
      });
      if (res.ok) {
        alert("Configuration saved successfully.");
        fetchConfig();
      } else {
        alert("Failed to save configuration.");
      }
    } catch (err) {
      console.error(err);
      alert("Error saving config.");
    } finally {
      setSavingConfig(false);
    }
  };

  const fetchLogs = async () => {
    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/api/v1/admin/audit-logs", {
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setLogs(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleReindex = async () => {
    setReindexing(true);
    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/api/v1/admin/reindex", {
        method: "POST",
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        alert("Re-indexing started in background. Policies will be updated shortly.");
      } else {
        alert("Failed to start re-indexing.");
      }
    } catch (err) {
      console.error(err);
      alert("Error starting re-indexing.");
    } finally {
      setReindexing(false);
    }
  };

  const handleLogout = () => {
    localStorage.clear();
    router.push("/");
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <div className="max-w-7xl mx-auto space-y-8">
        <div className="flex justify-between items-center pb-6 border-b border-gray-700">
          <div>
            <h1 className="text-3xl font-bold">CEO / Admin Dashboard</h1>
            <p className="text-gray-400 mt-1">Manage AI Configuration, Policy Ingestion, and Audit Logs.</p>
          </div>
          <div className="flex gap-4">
            <button onClick={() => router.push("/dashboard")} className="px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg text-sm transition">
              Go to Chat
            </button>
            <button onClick={handleLogout} className="px-4 py-2 bg-red-600 hover:bg-red-700 rounded-lg text-sm transition">
              Logout
            </button>
          </div>
        </div>

        {/* CEO Configuration Panel */}
        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
          <h2 className="text-xl font-semibold mb-4 text-blue-400">AI Configuration Panel (Groq)</h2>
          <p className="text-sm text-gray-400 mb-6">
            Configure the LLM provider for the internal policy RAG system. Changes apply instantly.
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Groq API Key</label>
              <input
                type="text"
                className="w-full px-4 py-2 bg-gray-900 border border-gray-600 rounded-lg text-white focus:ring-2 focus:ring-blue-500 focus:outline-none"
                placeholder="gsk_..."
                value={groqKey}
                onChange={(e) => setGroqKey(e.target.value)}
              />
              <p className="text-xs text-gray-500 mt-2">Key is masked upon reload for security.</p>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Primary Model</label>
              <select
                className="w-full px-4 py-2 bg-gray-900 border border-gray-600 rounded-lg text-white focus:ring-2 focus:ring-blue-500 focus:outline-none"
                value={groqModel}
                onChange={(e) => setGroqModel(e.target.value)}
              >
                <option value="llama3-70b-8192">Llama 3 70B (Recommended)</option>
                <option value="llama3-8b-8192">Llama 3 8B (Fast)</option>
                <option value="mixtral-8x7b-32768">Mixtral 8x7B (Long Context)</option>
                <option value="gemma-7b-it">Gemma 7B</option>
              </select>
            </div>
          </div>
          
          <div className="mt-6 flex justify-end">
            <button 
              onClick={saveConfig}
              disabled={savingConfig}
              className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 rounded-lg font-medium transition"
            >
              {savingConfig ? "Saving..." : "Save Configuration"}
            </button>
          </div>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
          <h2 className="text-xl font-semibold mb-4">Knowledge Base Management</h2>
          <p className="text-sm text-gray-400 mb-6">
            Trigger a manual re-index of the `SAN_ACI_Rules_and_Regulations.txt` documentation into the local ChromaDB vector store.
          </p>
          <button 
            onClick={handleReindex}
            disabled={reindexing}
            className="px-6 py-3 bg-gray-700 hover:bg-gray-600 disabled:opacity-50 rounded-lg font-medium transition"
          >
            {reindexing ? "Re-indexing..." : "Re-index Knowledge Base"}
          </button>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-semibold">Security Audit Logs</h2>
            <button onClick={fetchLogs} className="text-sm text-blue-400 hover:text-blue-300">Refresh</button>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left text-gray-400">
              <thead className="text-xs text-gray-500 uppercase bg-gray-900 border-b border-gray-700">
                <tr>
                  <th className="px-4 py-3">ID</th>
                  <th className="px-4 py-3">User ID</th>
                  <th className="px-4 py-3">Query</th>
                  <th className="px-4 py-3">Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {logs.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-gray-500">No logs found.</td>
                  </tr>
                ) : (
                  logs.map((log) => (
                    <tr key={log.id} className="border-b border-gray-700 hover:bg-gray-700/50">
                      <td className="px-4 py-3">{log.id}</td>
                      <td className="px-4 py-3">{log.user_id}</td>
                      <td className="px-4 py-3 truncate max-w-xs">{log.query}</td>
                      <td className="px-4 py-3">{new Date(log.timestamp).toLocaleString()}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

      </div>
    </div>
  );
}
