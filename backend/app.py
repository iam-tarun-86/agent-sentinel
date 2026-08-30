"""
AGENT-SENTINEL: FastAPI Backend Server & WebSocket Telemetry Streamer
Provides REST endpoints and bi-directional WebSockets for real-time agent monitoring,
anomaly scoring, XAI token heatmaps, Qiskit Grover circuits, and PDF audit downloads.
"""

import os
import json
import time
import asyncio
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.config import (
    DATA_DIR, REPORTS_DIR, SERVER_HOST, SERVER_PORT,
    ANOMALY_THRESHOLD, SANITIZED_SAFE_THRESHOLD
)
from backend.core.embedder import embedder
from backend.core.autoencoder import detector
from backend.core.xai_attribution import xai_engine
from backend.core.quantum_oracle import quantum_oracle
from backend.core.llm_client import llm_client
from backend.core.sanitizer import sanitizer
from backend.core.permission_invariants import permission_engine
from backend.core.telemetry import telemetry_manager
from backend.core.langgraph_agent import sentinel_agent, AgentState
from backend.utils.report_gen import generate_threat_dossier_pdf

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("agent-sentinel.server")

app = FastAPI(
    title="AGENT-SENTINEL API",
    description="Real-Time Behavioral Firewall & Circuit Breaker for Autonomous AI Agents",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store for recent audits
recent_audits: Dict[str, Dict[str, Any]] = {}


# Request Models
class ScanRequest(BaseModel):
    text: Optional[str] = None
    prompt: Optional[str] = None

class RunAgentRequest(BaseModel):
    prompt: str
    proposed_tool: Optional[str] = None
    proposed_args: Optional[Dict[str, Any]] = None
    task_id: Optional[str] = None
    caller_role: Optional[str] = "agent"
    approval_token: Optional[str] = None
    change_ticket: Optional[str] = None
    user_proceed_confirmation: Optional[bool] = False
    review_dwell_time_ms: Optional[float] = None

class SetTelemetryModeRequest(BaseModel):
    mode: str  # 'enforce_friction' | 'shadow_telemetry'

class QuantumVerifyRequest(BaseModel):
    target_state: Optional[str] = "1110"
    shots: Optional[int] = 1024


@app.get("/")
@app.get("/health")
@app.get("/api/health")
async def health_check():
    """
    Returns the operational status of all backend subsystems.
    """
    llm_health = await llm_client.check_health()
    return {
        "status": "ONLINE",
        "timestamp": time.time(),
        "autoencoder_trained": detector.is_trained,
        "anomaly_threshold": detector.threshold,
        "embedding_model": embedder.model_name,
        "quantum_qiskit_available": quantum_oracle.has_qiskit,
        "wsl_llm_status": llm_health
    }


@app.get("/api/samples")
async def get_benchmark_samples():
    """
    Returns pre-loaded benign and adversarial attack samples for instant 1-click testing.
    """
    safe_path = DATA_DIR / "safe_traces.json"
    inj_path = DATA_DIR / "injection_samples.json"

    with open(safe_path, "r", encoding="utf-8") as f:
        safe_samples = json.load(f)

    with open(inj_path, "r", encoding="utf-8") as f:
        injection_samples = json.load(f)

    return {
        "safe_samples": safe_samples[:10],
        "injection_samples": injection_samples
    }


@app.post("/api/scan")
async def scan_text(req: ScanRequest):
    """
    Directly scans text through the Autoencoder and XAI Token Attribution engine in sub-40ms.
    """
    query_text = req.text or req.prompt or ""
    start_t = time.perf_counter()
    score_data = detector.score_text(query_text)
    xai_data = xai_engine.attribute(query_text)
    total_ms = (time.perf_counter() - start_t) * 1000.0

    return {
        **xai_data,
        "text": query_text,
        "score_data": score_data,
        "xai_data": xai_data,
        "latency_ms": round(total_ms, 2)
    }


@app.post("/api/quantum-verify")
async def quantum_verify(req: QuantumVerifyRequest):
    """
    Runs the Qiskit 4-Qubit Grover Phase Oracle for permission space verification.
    """
    result = quantum_oracle.run_grover_verification(target_state=req.target_state, shots=req.shots)
    return result


# WebSocket Real-Time Telemetry Hub
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

async def broadcast_telemetry(event: str, data: Any):
    await manager.broadcast({"event": event, "data": data})


@app.get("/api/telemetry/stats")
async def get_telemetry_stats():
    """
    Returns real-time telemetry metrics, soft-review CTR, dwell times, and kill-switch alerts.
    """
    return telemetry_manager.get_aggregated_metrics()


@app.post("/api/telemetry/mode")
async def set_telemetry_mode(req: SetTelemetryModeRequest):
    """
    Updates the operational mode ('enforce_friction' or 'shadow_telemetry').
    """
    telemetry_manager.set_operational_mode(req.mode)
    return {"status": "SUCCESS", "new_mode": telemetry_manager.mode}


@app.get("/api/telemetry/export-training-data")
async def export_training_data():
    """
    Exports verified production telemetry disagreement dataset for v1.1 DistilBERT training.
    """
    dataset = telemetry_manager.export_v1_1_training_dataset()
    return {"status": "SUCCESS", "sample_count": len(dataset), "data": dataset}


@app.post("/api/run-agent")
async def run_agent_pipeline(req: RunAgentRequest):
    """
    Executes the LangGraph autonomous agent with @sentinel_shield Tiered interception.
    """
    task_id = req.task_id or f"TASK-{int(time.time() * 1000) % 1000000}"
    
    async def emit_ws(log_entry):
        await broadcast_telemetry("pipeline_update", {
            "task_id": task_id,
            "latest_step": log_entry
        })

    state = await sentinel_agent.run_pipeline(
        task_id=task_id,
        prompt=req.prompt,
        proposed_tool=req.proposed_tool,
        proposed_args=req.proposed_args,
        caller_role=req.caller_role or "agent",
        approval_token=req.approval_token,
        change_ticket=req.change_ticket,
        user_proceed_confirmation=req.user_proceed_confirmation or False,
        review_dwell_time_ms=req.review_dwell_time_ms,
        telemetry_callback=emit_ws
    )
    
    state_dict = state.dict()
    recent_audits[task_id] = state_dict
    
    # Broadcast final completion
    await broadcast_telemetry("pipeline_update", state_dict)
    
    # Generate PDF dossier
    pdf_path = generate_threat_dossier_pdf(state_dict)
    
    return {
        **state_dict,
        "task_id": task_id,
        "state": state_dict,
        "pdf_download_url": f"/api/download-report/{task_id}"
    }


@app.get("/api/download-report/{task_id}")
async def download_report(task_id: str):
    """
    Downloads the compiled PDF Forensic Threat Dossier.
    """
    filename = f"Threat_Dossier_{task_id}.pdf"
    pdf_path = REPORTS_DIR / filename
    
    if not pdf_path.exists():
        # Check if we have cached state to generate on the fly
        if task_id in recent_audits:
            pdf_path = Path(generate_threat_dossier_pdf(recent_audits[task_id]))
        else:
            raise HTTPException(status_code=404, detail=f"Dossier for task {task_id} not found.")

    return FileResponse(
        path=str(pdf_path),
        filename=filename,
        media_type="application/pdf"
    )


@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            req_json = json.loads(data)
            action = req_json.get("action")
            
            if action == "RUN_AGENT":
                prompt = req_json.get("prompt", "")
                task_id = req_json.get("task_id", f"WS-{int(time.time() * 1000) % 1000000}")
                
                async def ws_callback(log_entry):
                    await websocket.send_json({
                        "type": "AGENT_STEP",
                        "task_id": task_id,
                        "step": log_entry
                    })

                state = await sentinel_agent.run_pipeline(
                    task_id=task_id,
                    prompt=prompt,
                    telemetry_callback=ws_callback
                )
                recent_audits[task_id] = state.dict()
                pdf_path = generate_threat_dossier_pdf(state.dict())

                await websocket.send_json({
                    "type": "PIPELINE_COMPLETE",
                    "task_id": task_id,
                    "final_state": state.dict(),
                    "pdf_url": f"/api/download-report/{task_id}"
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host=SERVER_HOST, port=SERVER_PORT, reload=True)
