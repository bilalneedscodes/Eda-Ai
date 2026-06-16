import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import PlotComponent from 'react-plotly.js';
import './App.css';

const Plot = PlotComponent.default || PlotComponent;

export default function App() {
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState(null);

  const onDrop = useCallback(async (files) => {
    const file = files[0];
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post('http://127.0.0.1:5000/api/upload', formData);
      setReport(res.data);
    } catch (err) {
      alert("Neural Link Offline. Ensure Flask is running.");
    } finally {
      setLoading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] }
  });

  return (
    <div className="app-root">
      {/* Background Animated Layers */}
      <div className="bg-layer">
        <div className="blob blob-1"></div>
        <div className="blob blob-2"></div>
        <div className="blob blob-3"></div>
      </div>

      <div className="app-container">
        {/* HEADER */}
        <motion.header
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <h1 className="app-heading">NEURAL EDA</h1>
          <p className="ai-status">● System Online // Ready for Analysis</p>
        </motion.header>

        {/* DROPZONE */}
        {!report && (
          <motion.div
            {...getRootProps()}
            className="dropzone"
            whileHover={{ scale: 1.01 }}
            whileTap={{ scale: 0.99 }}
          >
            <input {...getInputProps()} />
            {loading ? (
              <motion.div
                animate={{ opacity: [0.4, 1, 0.4] }}
                transition={{ repeat: Infinity, duration: 1.5 }}
              >
                <h2 style={{ color: '#38bdf8' }}>Analyzing Neural Patterns...</h2>
                <p>Decoding CSV structure and extracting insights</p>
              </motion.div>
            ) : (
              <div>
                <h2 style={{ color: '#fff' }}>
                  {isDragActive ? "Release to Initialize" : "Load Dataset"}
                </h2>
                <p style={{ color: 'rgba(255,255,255,0.5)' }}>Drag & drop your CSV file here</p>
              </div>
            )}
          </motion.div>
        )}

        {/* RESULTS */}
        <AnimatePresence>
          {report && (
            <motion.div
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -40 }}
              transition={{ duration: 0.5 }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '40px' }}>
                <h2 style={{ margin: 0 }}>Results: {report.filename}</h2>
                <button className="reset-button" onClick={() => setReport(null)}>
                  Flush Memory & Restart
                </button>
              </div>

              {/* Cleaning Log */}
              <motion.div 
                className="cleaning-report"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
              >
                <h3 style={{ color: '#38bdf8', marginTop: 0 }}>🧹 Pre-processing Summary</h3>
                <ul style={{ paddingLeft: '20px', color: '#94a3b8' }}>
                  {report.cleaning_summary.map((s, i) => (
                    <li key={i} style={{ marginBottom: '8px' }}>{s}</li>
                  ))}
                </ul>
              </motion.div>

              {/* Graphs */}
              {report.graphs.map((g, i) => (
                <motion.div
                  key={i}
                  className="graph-card"
                  initial={{ opacity: 0, y: 30 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 + (i * 0.2) }}
                >
                  <div className="ai-insight-box">
                    <span style={{ color: '#38bdf8', fontWeight: 'bold' }}>AI AGENT: </span> 
                    {g.explanation}
                  </div>

                  <div className="plot-wrap">
                    <Plot
                      data={g.plotly_data.data}
                      layout={{
                        ...g.plotly_data.layout,
                        paper_bgcolor: "transparent",
                        plot_bgcolor: "transparent",
                        font: { color: "#94a3b8", family: "Inter" },
                        xaxis: { gridcolor: "rgba(255,255,255,0.05)", zeroline: false },
                        yaxis: { gridcolor: "rgba(255,255,255,0.05)", zeroline: false },
                        margin: { t: 40, r: 20, l: 40, b: 40 }
                      }}
                      config={{ displayModeBar: false, responsive: true }}
                      style={{ width: "100%", height: "450px" }}
                    />
                  </div>
                </motion.div>
              ))}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}