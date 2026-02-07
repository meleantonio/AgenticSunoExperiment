"""Upload API: Lean code and LaTeX documents (with optional LaTeX → Lean conversion)."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from frontier_conjecture.services.latex_to_lean import convert_latex_to_lean
from frontier_conjecture.services.model_client import LLMProvider, get_model_client_for_provider

router = APIRouter()

ALLOWED_LEAN_EXTENSIONS = {".lean"}
ALLOWED_LATEX_EXTENSIONS = {".tex"}
MAX_FILE_SIZE = 512 * 1024  # 512 KiB


def _read_upload(content: bytes, filename: str, max_size: int = MAX_FILE_SIZE) -> str:
    """Decode upload bytes to string; enforce size limit."""
    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"File too large (max {max_size // 1024} KiB).",
        )
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 text.")


@router.post("/upload/lean")
async def post_upload_lean(file: UploadFile = File(...)) -> dict:
    """
    Upload a Lean source file (.lean). Returns the file content and metadata.
    Does not run verification; use proof APIs for that.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_LEAN_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Expected a .lean file, got {file.filename}.",
        )
    content = await file.read()
    text = _read_upload(content, file.filename)
    return {
        "filename": file.filename,
        "content": text,
        "size": len(content),
    }


@router.post("/upload/latex")
async def post_upload_latex(
    file: UploadFile = File(...),
    provider: str = Form("openai"),
    model: str | None = Form(None),
) -> dict:
    """
    Upload a LaTeX document (.tex) and optionally convert it to Lean 4 using an LLM.
    Use form field 'provider' (openai, anthropic, google, stub) and optional 'model'.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_LATEX_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Expected a .tex file, got {file.filename}.",
        )
    content = await file.read()
    latex_text = _read_upload(content, file.filename)

    try:
        llm_provider = LLMProvider(provider.lower())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown provider '{provider}'. Use one of: openai, anthropic, google, stub.",
        )

    client = get_model_client_for_provider(llm_provider, model=model)
    lean_code = convert_latex_to_lean(latex_text, client)

    return {
        "filename": file.filename,
        "content": latex_text,
        "lean_code": lean_code,
        "provider": provider.lower(),
        "model": model,
    }


@router.get("/upload/providers")
def get_upload_providers() -> dict:
    """List supported LLM providers for LaTeX-to-Lean conversion."""
    return {
        "providers": [
            {"id": "openai", "name": "OpenAI (GPT)", "env_key": "OPENAI_API_KEY"},
            {"id": "anthropic", "name": "Anthropic (Claude)", "env_key": "ANTHROPIC_API_KEY"},
            {"id": "google", "name": "Google (Gemini)", "env_key": "GOOGLE_API_KEY or GEMINI_API_KEY"},
            {"id": "stub", "name": "Stub (no API)", "env_key": None},
        ],
    }
