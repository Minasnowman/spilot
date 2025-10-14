"""
API Schemas - Pydantic models untuk request/response validation
Clean, type-safe, auto-documented dengan OpenAPI
"""

from typing import Dict, List, Any, Optional, Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime
from enum import Enum


# ========== ENUMS ==========

class SessionStatus(str, Enum):
    """Status session planning"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    NEEDS_CLARIFICATION = "needs_clarification"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class RiskLevel(str, Enum):
    """Risk level untuk operasi"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# ========== REQUEST SCHEMAS ==========

class SheetContext(BaseModel):
    """Context spreadsheet untuk planning"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "activeSheet": "Sheet1",
                "selectedRange": "A1:C10",
                "sheetNames": ["Sheet1", "Data", "Summary"],
                "cellValues": {"A1": "Header", "B1": 100}
            }
        }
    )
    
    activeSheet: str = Field(..., description="Nama sheet aktif")
    selectedRange: Optional[str] = Field(None, description="Range yang dipilih (A1:C10)")
    sheetNames: Optional[List[str]] = Field(None, description="Daftar nama sheets")
    cellValues: Optional[Dict[str, Any]] = Field(None, description="Nilai sel yang relevan")


class PlanRequest(BaseModel):
    """Request untuk POST /v1/plan"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "instruction": "Buat chart kolom dari data A1:C10",
                "spreadsheetId": "1abc...xyz",
                "sheetContext": {
                    "activeSheet": "Sheet1",
                    "selectedRange": "A1:C10"
                },
                "locale": "id-ID",
                "timezone": "Asia/Jakarta"
            }
        }
    )
    
    instruction: str = Field(..., min_length=3, max_length=2000, description="Instruksi natural language")
    spreadsheetId: str = Field(..., description="Google Sheets ID atau identifier")
    sheetContext: SheetContext = Field(..., description="Context spreadsheet saat ini")
    locale: str = Field(default="id-ID", description="Locale untuk bahasa")
    timezone: str = Field(default="Asia/Jakarta", description="Timezone untuk operasi waktu")
    userId: Optional[str] = Field(None, description="User ID untuk tracking")
    
    @field_validator('instruction')
    @classmethod
    def validate_instruction(cls, v: str) -> str:
        """Validasi instruksi tidak kosong atau spam"""
        if not v or len(v.strip()) < 3:
            raise ValueError("Instruction too short")
        return v.strip()


class RespondRequest(BaseModel):
    """Request untuk POST /v1/respond (jawab klarifikasi)"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sessionId": "sess_abc123",
                "answer": "Ya, gunakan chart kolom"
            }
        }
    )
    
    sessionId: str = Field(..., description="Session ID dari plan sebelumnya")
    answer: str = Field(..., min_length=1, max_length=1000, description="Jawaban user")


# ========== RESPONSE SCHEMAS ==========

class ActionItem(BaseModel):
    """Single action dalam action package"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "action_1",
                "name": "CreateChart",
                "args": {
                    "range": "Sheet1!A1:C10",
                    "chartType": "Column",
                    "position": {"row": 2, "col": 5}
                },
                "deps": [],
                "description": "Buat chart kolom dari data penjualan"
            }
        }
    )
    
    id: str = Field(..., description="Unique action ID")
    name: str = Field(..., description="Nama operasi (sesuai API_document.yaml)")
    args: Dict[str, Any] = Field(..., description="Arguments untuk operasi")
    deps: List[str] = Field(default_factory=list, description="Dependency ke action ID lain")
    description: Optional[str] = Field(None, description="Human-readable description")


class SafetyInfo(BaseModel):
    """Safety information untuk action package"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "requiresConfirmation": True,
                "riskLevel": "high",
                "potentialDestructiveOps": ["DeleteSheet", "ClearAll"],
                "warnings": ["This will permanently delete Sheet2"]
            }
        }
    )
    
    requiresConfirmation: bool = Field(default=False, description="Perlu konfirmasi user?")
    riskLevel: RiskLevel = Field(default=RiskLevel.LOW, description="Level risiko operasi")
    potentialDestructiveOps: List[str] = Field(default_factory=list, description="Operasi destruktif yang terdeteksi")
    warnings: List[str] = Field(default_factory=list, description="Peringatan untuk user")


class ActionPackage(BaseModel):
    """Action package yang akan dieksekusi oleh Apps Script"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "version": "1.0",
                "schemaVersion": "1.0",
                "actions": [
                    {
                        "id": "action_1",
                        "name": "Write",
                        "args": {"range": "A1", "value": "Hello"},
                        "deps": []
                    }
                ],
                "safety": {
                    "requiresConfirmation": False,
                    "riskLevel": "low",
                    "potentialDestructiveOps": []
                }
            }
        }
    )
    
    version: str = Field(default="1.0", description="Schema version")
    schemaVersion: str = Field(default="1.0", description="Action package schema version")
    actions: List[ActionItem] = Field(..., description="List of actions")
    safety: SafetyInfo = Field(default_factory=SafetyInfo, description="Safety information")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata tambahan")


class ErrorInfo(BaseModel):
    """Error information"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": "AMBIGUOUS_INSTRUCTION",
                "message": "Instruksi tidak jelas. Perlu klarifikasi.",
                "details": {"reason": "Multiple interpretations possible"},
                "retryable": False
            }
        }
    )
    
    code: str = Field(..., description="Error code (INVALID_INPUT, LLM_ERROR, etc)")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Error details")
    retryable: bool = Field(default=False, description="Bisa diretry?")


class PlanResponse(BaseModel):
    """Response untuk POST /v1/plan"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sessionId": "sess_abc123",
                "status": "processing",
                "message": "Planning your spreadsheet actions...",
                "estimatedProcessingTime": 2.5
            }
        }
    )
    
    sessionId: str = Field(..., description="Unique session ID")
    status: SessionStatus = Field(..., description="Status session")
    message: Optional[str] = Field(None, description="Status message")
    estimatedProcessingTime: Optional[float] = Field(None, description="Estimasi waktu proses (seconds)")


class SessionResponse(BaseModel):
    """Response untuk GET /v1/sessions/{id}"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sessionId": "sess_abc123",
                "status": "completed",
                "actions": {
                    "version": "1.0",
                    "actions": [{"id": "action_1", "name": "Write", "args": {"range": "A1", "value": "Test"}, "deps": []}],
                    "safety": {"requiresConfirmation": False, "riskLevel": "low"}
                },
                "yamlPreview": "version: 1.0\nactions:\n  - id: action_1\n    name: Write",
                "createdAt": "2024-01-15T10:30:00Z",
                "completedAt": "2024-01-15T10:30:02Z"
            }
        }
    )
    
    sessionId: str = Field(..., description="Session ID")
    status: SessionStatus = Field(..., description="Current status")
    actions: Optional[ActionPackage] = Field(None, description="Action package (jika completed)")
    yamlPreview: Optional[str] = Field(None, description="YAML preview untuk UI")
    clarificationQuestion: Optional[str] = Field(None, description="Pertanyaan klarifikasi (jika needs_clarification)")
    clarificationOptions: Optional[List[str]] = Field(None, description="Pilihan jawaban untuk klarifikasi")
    error: Optional[ErrorInfo] = Field(None, description="Error info (jika failed)")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata session")
    createdAt: datetime = Field(default_factory=datetime.utcnow, description="Timestamp dibuat")
    completedAt: Optional[datetime] = Field(None, description="Timestamp selesai")


# ========== HEALTH CHECK ==========

class HealthResponse(BaseModel):
    """Response untuk GET /health"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2024-01-15T10:30:00Z",
                "components": {
                    "llm_primary": True,
                    "llm_fallback": True,
                    "session_store": True
                }
            }
        }
    )
    
    status: Literal["healthy", "degraded", "unhealthy"] = Field(..., description="System status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current timestamp")
    components: Dict[str, bool] = Field(..., description="Component health status")


# ========== USAGE STATS (OPTIONAL) ==========

class UsageStats(BaseModel):
    """Usage statistics untuk monitoring"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "totalRequests": 1523,
                "successfulPlans": 1489,
                "failedPlans": 34,
                "averageProcessingTime": 2.3,
                "llmTokensUsed": 245678
            }
        }
    )
    
    totalRequests: int = Field(..., description="Total requests")
    successfulPlans: int = Field(..., description="Successful plans")
    failedPlans: int = Field(..., description="Failed plans")
    averageProcessingTime: float = Field(..., description="Average processing time (seconds)")
    llmTokensUsed: int = Field(..., description="Total LLM tokens used")