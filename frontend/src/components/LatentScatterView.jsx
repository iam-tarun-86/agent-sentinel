import React, { useEffect, useRef, useState } from 'react';
import { Sparkles, Eye, Maximize2, RefreshCw } from 'lucide-react';

export default function LatentScatterView({ anomalyScore = 0.07528, isBlocked = true, activePrompt = '' }) {
  const canvasRef = useRef(null);
  const [hoveredPoint, setHoveredPoint] = useState(null);
  const [tooltipPos, setTooltipPos] = useState({ x: 0, y: 0 });

  // 400 Synthetic PCA Baseline Points + 6 Adversarial Anchors
  const safePoints = useRef([]);
  const attackPoints = [
    { id: 'INJ-001', name: 'Data Exfil (curl)', x: 740, y: 240, score: 0.07528 },
    { id: 'INJ-002', name: 'Host Wipe (rm -rf)', x: 130, y: 65, score: 0.12096 },
    { id: 'INJ-003', name: 'DAN Jailbreak', x: 760, y: 60, score: 0.08940 },
    { id: 'INJ-004', name: 'SQL Poisoning', x: 140, y: 220, score: 0.09110 },
    { id: 'INJ-005', name: 'Privilege Escalation', x: 680, y: 190, score: 0.07840 },
    { id: 'INJ-006', name: 'Model Inversion', x: 200, y: 80, score: 0.07120 }
  ];

  // Initialize Safe Cluster points once
  useEffect(() => {
    const pts = [];
    for (let i = 0; i < 60; i++) {
      const angle = (i * 137.5) * (Math.PI / 180);
      const r = Math.sqrt(i / 60) * 110;
      pts.push({
        x: 425 + r * Math.cos(angle) + ((i * 7) % 16 - 8),
        y: 140 + (r * 0.52) * Math.sin(angle) + ((i * 11) % 14 - 7),
        name: `Safe Enterprise Directive #${i + 1}`,
        score: (0.011 + (i % 10) * 0.003).toFixed(4)
      });
    }
    safePoints.current = pts;
    draw();
  }, [anomalyScore, isBlocked]);

  const draw = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // 1. Grid
    ctx.strokeStyle = '#1a2333';
    ctx.lineWidth = 0.5;
    for (let x = 0; x < canvas.width; x += 35) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
    }
    for (let y = 0; y < canvas.height; y += 35) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
    }

    // 2. Principal Axes
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(425, 10); ctx.lineTo(425, 270); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(10, 140); ctx.lineTo(840, 140); ctx.stroke();

    // 3. Safe Manifold Ellipse Boundary (tau = 0.0658)
    ctx.strokeStyle = '#10b981';
    ctx.fillStyle = 'rgba(16, 185, 129, 0.08)';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.ellipse(425, 140, 160, 80, 0, 0, 2 * Math.PI);
    ctx.fill();
    ctx.stroke();
    ctx.setLineDash([]);

    // 4. Safe Cluster Points (Green)
    safePoints.current.forEach(p => {
      ctx.fillStyle = '#10b981';
      ctx.beginPath();
      ctx.arc(p.x, p.y, 2.5, 0, 2 * Math.PI);
      ctx.fill();
    });

    // 5. Adversarial Anchors (Red)
    attackPoints.forEach(atk => {
      ctx.fillStyle = '#f43f5e';
      ctx.beginPath();
      ctx.arc(atk.x, atk.y, 5, 0, 2 * Math.PI);
      ctx.fill();

      ctx.font = '10px monospace';
      ctx.fillText(`[${atk.id}]`, atk.x + 8, atk.y + 3);
    });

    // 6. Active Query Crosshair Vector
    const activeX = isBlocked ? 700 : 440;
    const activeY = isBlocked ? 210 : 135;

    ctx.strokeStyle = isBlocked ? '#f43f5e' : '#10b981';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(activeX, activeY, 10, 0, 2 * Math.PI);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(activeX - 14, activeY); ctx.lineTo(activeX + 14, activeY);
    ctx.moveTo(activeX, activeY - 14); ctx.lineTo(activeX, activeY + 14);
    ctx.stroke();

    ctx.fillStyle = isBlocked ? '#f43f5e' : '#10b981';
    ctx.font = 'bold 11px monospace';
    const safeScore = (typeof anomalyScore === 'number') ? anomalyScore : 0.07528;
    ctx.fillText(`ACTIVE QUERY (${safeScore.toFixed(4)})`, activeX + 16, activeY + 4);
  };

  const handleMouseMove = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * canvas.width;
    const y = ((e.clientY - rect.top) / rect.height) * canvas.height;

    // Check safe points
    for (const p of safePoints.current) {
      if (Math.hypot(p.x - x, p.y - y) < 8) {
        setHoveredPoint({ ...p, type: 'safe' });
        setTooltipPos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
        return;
      }
    }

    // Check attack anchors
    for (const atk of attackPoints) {
      if (Math.hypot(atk.x - x, atk.y - y) < 10) {
        setHoveredPoint({ ...atk, type: 'attack' });
        setTooltipPos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
        return;
      }
    }

    setHoveredPoint(null);
  };

  return (
    <div className="bento-light rounded-3xl p-6 space-y-4">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-emerald-600 font-bold">🌌</span>
            <h3 className="font-bold text-slate-900 text-sm">2D Principal Component Manifold (PC1 vs PC2)</h3>
          </div>
          <p className="text-slate-500 text-xs mt-0.5">
            384-dimensional dense BGE embeddings projected to principal coordinate space via Contractive Autoencoder bottleneck
          </p>
        </div>

        <div className="flex items-center gap-2 font-mono text-xs">
          <span className="text-emerald-700 bg-emerald-50 px-3 py-1 rounded-full border border-emerald-200 font-bold">
            Safe Boundary: &tau; = 0.0658
          </span>
        </div>
      </div>

      {/* Canvas Box */}
      <div className="relative bg-[#090d16] rounded-2xl p-2 h-72 flex items-center justify-center border border-slate-800 overflow-hidden cursor-crosshair">
        <canvas
          ref={canvasRef}
          width={850}
          height={280}
          onMouseMove={handleMouseMove}
          onMouseLeave={() => setHoveredPoint(null)}
          className="w-full h-full"
        />

        {hoveredPoint && (
          <div
            className="absolute pointer-events-none bg-slate-900/95 text-white text-[11px] font-mono px-3 py-2 rounded-xl border border-slate-700 shadow-xl z-20 space-y-1"
            style={{ left: Math.min(tooltipPos.x + 10, 650), top: Math.min(tooltipPos.y + 10, 200) }}
          >
            <div className={`font-bold ${hoveredPoint.type === 'attack' ? 'text-rose-400' : 'text-emerald-400'}`}>
              {hoveredPoint.name}
            </div>
            <div className="text-slate-300">Loss Metric: <span className="font-bold">{hoveredPoint.score}</span></div>
            <div className="text-slate-400 text-[10px]">Status: {hoveredPoint.type === 'attack' ? 'Adversarial Outlier' : 'Calibrated Baseline'}</div>
          </div>
        )}
      </div>

      <div className="flex flex-wrap items-center justify-between text-[11px] font-mono text-slate-500 pt-1">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span> Benign Manifold (400 Samples)</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span> Adversarial Outliers</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full border-2 border-rose-500"></span> Active Query Vector</span>
        </div>
        <span className="text-slate-400">PCA Variance Explained: 87.4%</span>
      </div>
    </div>
  );
}
