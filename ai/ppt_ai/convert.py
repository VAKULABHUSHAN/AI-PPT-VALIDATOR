"""PPTX/PPT -> PDF conversion (LibreOffice headless). PDFs are passed through unchanged."""
import hashlib, os, shutil, subprocess, tempfile
from pathlib import Path

SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")


def to_pdf(path, out_dir, timeout=240):
    """Return a PDF path for `path`. PDF inputs are returned as-is."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        return path
    if path.suffix.lower() not in (".pptx", ".ppt", ".pptm", ".odp"):
        raise ValueError(f"Unsupported file type: {path.suffix}")
    if SOFFICE is None:
        raise RuntimeError("LibreOffice (soffice) is required to read PPT/PPTX files. "
                           "Install it, or supply the deck as a PDF.")
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    tag = hashlib.md5(str(path.resolve()).encode()).hexdigest()[:8]
    target = out_dir / f"{path.stem}.{tag}.pdf"
    if target.exists() and target.stat().st_size > 0:
        return target
    with tempfile.TemporaryDirectory() as prof, tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / ("in" + path.suffix.lower())
        shutil.copy(path, src)
        cmd = [SOFFICE, f"-env:UserInstallation=file://{prof}", "--headless",
               "--convert-to", "pdf", "--outdir", tmp, str(src)]
        subprocess.run(cmd, check=True, timeout=timeout, capture_output=True)
        produced = Path(tmp) / "in.pdf"
        if not produced.exists():
            raise RuntimeError(f"LibreOffice failed to convert {path.name}")
        shutil.move(str(produced), target)
    return target
