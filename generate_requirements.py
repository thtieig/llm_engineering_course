#!/usr/bin/env python3
"""
generate_requirements.py

Scans a Python project (recursively) and generates a requirements.txt file
based on all imported modules found in .py files.

Usage:
    python generate_requirements.py
        → Generates a clean requirements.txt with just package names

    python generate_requirements.py --with-versions
        → Adds pinned versions (e.g. requests==2.31.0) based on what's installed
           in the current Python environment

Notes:
    - Ignores standard library modules
    - Maps common aliases like 'bs4' to 'beautifulsoup4', etc.
    - Skips folders defined in EXCLUDED_DIRS (e.g. virtualenvs, .git)
"""

import os
import ast
import sys

# 🔧 Configurable exclusions
EXCLUDED_DIRS = {'.venv', '__pycache__', '.git'}

# Static list of standard library modules (Python 3.10+ baseline)
STANDARD_LIBS = {
    'abc', 'ast' ,'argparse', 'array', 'asyncio', 'base64', 'binascii', 'calendar',
    'collections', 'concurrent', 'contextlib', 'copy', 'csv', 'datetime', 'decimal',
    'enum', 'errno', 'faulthandler', 'fnmatch', 'functools', 'gc', 'getopt',
    'getpass', 'gettext', 'glob', 'gzip', 'hashlib', 'heapq', 'hmac', 'html', 'http',
    'importlib', 'inspect', 'io', 'itertools', 'json', 'logging', 'math', 'mimetypes',
    'multiprocessing', 'numbers', 'operator', 'os', 'pathlib', 'pickle', 'platform',
    'plistlib', 'pprint', 'queue', 'random', 're', 'sched', 'secrets', 'selectors',
    'shlex', 'shutil', 'signal', 'site', 'socket', 'sqlite3', 'ssl', 'stat',
    'string', 'struct', 'subprocess', 'sys', 'tempfile', 'textwrap', 'threading',
    'time', 'timeit', 'traceback', 'types', 'typing', 'unittest', 'urllib',
    'uuid', 'warnings', 'weakref', 'xml', 'zipfile', 'zoneinfo'
}

MODULE_TO_PYPI = {
    "bs4": "beautifulsoup4",
    "cv2": "opencv-python",
    "dotenv": "python-dotenv",
    "PIL": "Pillow",
    "sklearn": "scikit-learn",
    "yaml": "pyyaml",
    "Crypto": "pycryptodome",
    "Image": "Pillow",
    "setuptools": "setuptools",
    "pkg_resources": "setuptools", # pkg_resources part of setuptools
    "httpx": "httpx",
    "gradio": "gradio",
    "plotly": "plotly",
    "requests": "requests",
    "openai": "openai",
    "langchain": "langchain",
    "tiktoken": "tiktoken",
    "chroma": "chromadb",
    "tqdm": "tqdm",
    "fastapi": "fastapi",
    "flask": "flask",
}

def extract_imports_from_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            tree = ast.parse(f.read(), filename=filepath)
        except SyntaxError:
            return set()
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split('.')[0])
    return imports

def scan_python_files(root_dir):
    all_imports = set()
    for dirpath, _, filenames in os.walk(root_dir):
        if any(excluded in dirpath for excluded in EXCLUDED_DIRS):
            continue
        for filename in filenames:
            if filename.endswith('.py'):
                path = os.path.join(dirpath, filename)
                all_imports.update(extract_imports_from_file(path))
    return all_imports

def generate_requirements(imports, with_versions=False):
    packages = set()
    for mod in imports:
        if mod in STANDARD_LIBS:
            continue
        pkg = MODULE_TO_PYPI.get(mod, mod)
        packages.add(pkg)

    if with_versions:
        try:
            import pkg_resources
            installed = {p.key: p.version for p in pkg_resources.working_set}
            result = []
            for pkg in sorted(packages):
                key = pkg.lower().replace('_', '-')
                version = installed.get(key)
                result.append(f"{pkg}=={version}" if version else pkg)
            return result
        except ImportError:
            print("⚠️  'setuptools' not available — skipping version pins.")
    return sorted(packages)

if __name__ == "__main__":
    with_versions = "--with-versions" in sys.argv

    print("📁 Scanning Python files in:", os.path.abspath("."))
    all_imports = scan_python_files(".")
    requirements = generate_requirements(all_imports, with_versions=with_versions)

    with open("requirements.txt", "w") as req_file:
        for pkg in requirements:
            req_file.write(pkg + "\n")

    print("✅ Done! Generated requirements.txt with the following packages:\n")
    for pkg in requirements:
        print("  -", pkg)
