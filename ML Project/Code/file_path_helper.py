# -*- coding: utf-8 -*-
"""
Created on Fri Dec 11 15:29:43 2026

@author: jgasbarre
"""
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
data_dir = project_root / "Data"
code_dir = project_root / "Code"
paper_dir = project_root / "Paper"

def resolve_data_file(filename: str, legacy_path: str) -> Path:
    repo_candidate = data_dir / filename
    if repo_candidate.exists():
        return repo_candidate
    return Path(legacy_path)