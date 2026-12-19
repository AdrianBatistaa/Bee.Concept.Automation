"""Single entry point for the Abi evals suite (standard library only, no interactive menu).

    python run.py                 install, run pytest and the suite, print the summary
    python run.py --check         diagnose Python, dependencies and judge variables (never prints values)
    python run.py --open          open reports/report.html in the browser
    python run.py --clean         delete reports/, .pytest_cache/ and __pycache__/ folders

Exit code of `python run.py`: the suite's (0, 1 or 2), or the failing step's.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MIN_PYTHON = (3, 12)
REQUIREMENTS = ROOT / "requirements.txt"
ENV_EXAMPLE = ROOT / ".env.example"
DEFAULT_OUT = ROOT / "reports"
PROTECTED = ("artifacts", "data", ".git", ".github", ".claude", "docs", "ai-evidence")


def child_env() -> dict:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    src = str(ROOT / "src")
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return env


def run(cmd: list, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, env=child_env(), text=True, encoding="utf-8",
                          errors="replace", capture_output=capture)


def python_ok() -> bool:
    return sys.version_info[:2] >= MIN_PYTHON


def requirement_names() -> list:
    names = []
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            names.append(re.split(r"[<>=!~\[; ]", line, maxsplit=1)[0])
    return names


def env_variable_names() -> list:
    if not ENV_EXAMPLE.exists():
        return []
    names = []
    for line in ENV_EXAMPLE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            names.append(line.split("=", 1)[0].strip())
    return names


def check() -> int:
    from importlib import metadata

    version = ".".join(str(n) for n in sys.version_info[:3])
    needed = ".".join(str(n) for n in MIN_PYTHON)
    ok = python_ok()
    print(f"Python: {version} ({'ok' if ok else 'insuficiente'}; mínimo {needed})")
    for name in requirement_names():
        try:
            print(f"Dependencia {name}: instalada ({metadata.version(name)})")
        except metadata.PackageNotFoundError:
            print(f"Dependencia {name}: no instalada (ejecuta: python run.py)")
            ok = False
    for name in env_variable_names():
        state = "presente" if os.environ.get(name) else "ausente"
        print(f"Variable del juez {name}: {state}")
    print("Las variables del juez solo se usan con --judge real; el modo mock no las necesita.")
    return 0 if ok else 1


def open_report(out_dir: Path) -> int:
    path = (out_dir / "report.html").resolve()
    if not path.exists():
        print(f"No existe {path}. Genera el reporte con: python run.py")
        return 2
    webbrowser.open(path.as_uri())
    print(f"Abierto: {path}")
    return 0


def is_safe(path: Path) -> bool:
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(ROOT)
    except ValueError:
        return False
    return bool(relative.parts) and relative.parts[0] not in PROTECTED


def clean() -> int:
    targets = [ROOT / "reports", ROOT / ".pytest_cache"]
    targets += [p for p in ROOT.rglob("__pycache__") if p.is_dir()]
    removed = []
    for target in targets:
        if target.is_dir() and is_safe(target):
            shutil.rmtree(target)
            removed.append(str(target.relative_to(ROOT)))
    print("Borrado:" if removed else "Nada que borrar.")
    for item in removed:
        print(f"- {item}")
    return 0


def count_tests(output: str) -> tuple:
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", output))
    failed = sum(int(n) for n in re.findall(r"(\d+) (?:failed|error)", output))
    return passed, passed + failed


def display(path: Path) -> str:
    """Path relative to the repo root, with forward slashes, when possible."""
    resolved = path.resolve()
    return resolved.relative_to(ROOT).as_posix() if resolved.is_relative_to(ROOT) else str(resolved)


def summary(out_dir: Path, tests: tuple, code: int) -> None:
    print()
    print(f"Pruebas unitarias: {tests[0]} pasan / {tests[1]}")
    report_path = out_dir / "report.json"
    if code != 2 and report_path.exists():
        data = json.loads(report_path.read_text(encoding="utf-8"))["summary"]
        rate = data["deterministic_compliance"]
        print(f"Tasa de cumplimiento determinista: {rate['rate']:.0%} ({rate['passed']}/{rate['total']} conversaciones)")
        violations = data["critical_violations"]
        detail = ", ".join(f"{v['rule']} en {v['conversation_id']}" for v in violations)
        print(f"Violaciones críticas: {len(violations)}" + (f" ({detail})" if detail else "")
              + " · por celda conversación × regla, no por defecto")
        files = [out_dir / n for n in ("report.html", "report.json", "report.md") if (out_dir / n).exists()]
        print("Reporte: " + " · ".join(display(f) for f in files))
    else:
        print("Tasa de cumplimiento determinista: — (la suite no generó reporte)")
    print(f"Código de salida: {code}")


def full_run(args) -> int:
    if not python_ok():
        print(f"ERROR: se necesita Python ≥ {'.'.join(map(str, MIN_PYTHON))}; tienes {sys.version.split()[0]}")
        return 1
    print("== 1/3 Instalando dependencias (requirements.txt)")
    install = run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(REQUIREMENTS)])
    if install.returncode != 0:
        print("ERROR: falló la instalación de dependencias")
        return install.returncode
    print("== 2/3 Pruebas unitarias (pytest)")
    tests = run([sys.executable, "-m", "pytest"], capture=True)
    print(tests.stdout + tests.stderr, end="")
    counts = count_tests(tests.stdout)
    if tests.returncode != 0:
        summary(args.out, counts, tests.returncode)
        return tests.returncode
    print(f"== 3/3 Suite de evals (judge={args.judge})")
    cmd = [sys.executable, "-m", "abi_evals", "--out", str(args.out), "--judge", args.judge]
    if args.input:
        cmd += ["--input", str(args.input)]
    code = run(cmd).returncode
    summary(args.out, counts, code)
    return code


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Suite de evals de Abi: instala, prueba, evalúa y resume.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="diagnóstico sin instalar ni ejecutar nada")
    mode.add_argument("--open", action="store_true", help="abre el reporte HTML en el navegador")
    mode.add_argument("--clean", action="store_true", help="borra reports/, .pytest_cache/ y __pycache__/")
    parser.add_argument("--input", type=Path, help="archivo con el formato de conversations.json")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="carpeta del reporte (por defecto reports/)")
    parser.add_argument("--judge", choices=("mock", "real"), default="mock", help="modo del LLM-as-judge")
    args = parser.parse_args(argv)
    args.out = args.out if args.out.is_absolute() else (Path.cwd() / args.out)
    if args.input and not args.input.is_absolute():
        args.input = Path.cwd() / args.input
    return args


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", line_buffering=True)
    args = parse_args(argv)
    if args.check:
        return check()
    if args.open:
        return open_report(args.out)
    if args.clean:
        return clean()
    return full_run(args)


if __name__ == "__main__":
    sys.exit(main())
