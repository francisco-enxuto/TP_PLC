"""
Corre o parser sobre os ficheiros .f da pasta tests.

Uso (a partir de qualquer pasta):
    python tests/run_tests.py                 # testa todos os .f de tests/
    python tests/run_tests.py primo.f hello.f # testa só estes
    python tests/run_tests.py -v primo.f      # mostra também a AST
"""
import sys
from pathlib import Path
from pprint import pprint

TESTS = Path(__file__).resolve().parent
SRC = TESTS.parent / "src"
sys.path.insert(0, str(SRC))           # para conseguir importar parser.py e lexer.py

from parser import parser              # noqa: E402
from lexer import lexer                # noqa: E402


def testar(caminho, verbose=False):
    codigo = caminho.read_text(encoding="utf-8")
    parser.success = True
    lexer.lineno = 1
    print(f"--- {caminho.name} ---")
    ast = parser.parse(codigo, lexer=lexer)
    if parser.success:
        print(f"✓ VÁLIDO:   {caminho.name}")
        if verbose:
            pprint(ast, width=100)
    else:
        print(f"✗ INVÁLIDO: {caminho.name}")
    print()
    return parser.success


def main():
    args = sys.argv[1:]
    verbose = "-v" in args
    nomes = [a for a in args if a != "-v"]

    if nomes:
        ficheiros = [Path(n) if Path(n).exists() else TESTS / n for n in nomes]
    else:
        ficheiros = sorted(TESTS.glob("*.f"))

    resultados = {f.name: testar(f, verbose) for f in ficheiros}

    ok = sum(resultados.values())
    print(f"Resultado: {ok}/{len(resultados)} válidos")
    falhados = [n for n, r in resultados.items() if not r]
    if falhados:
        print("Falharam:", ", ".join(falhados))


if __name__ == "__main__":
    main()