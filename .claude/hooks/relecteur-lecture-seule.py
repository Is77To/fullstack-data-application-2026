"""Hook PreToolUse de l'agent relecteur : n'autorise que des commandes Bash en lecture seule.

Claude Code envoie l'appel d'outil en JSON sur l'entrée standard. Code de sortie 0 : la
commande s'exécute ; code 2 : elle est bloquée et le message d'erreur est renvoyé à l'agent.

Liste blanche (tout le reste est refusé) :
  - git diff | log | show | status | merge-base | ls-files | blame, sans option qui écrit
    un fichier ou lance un programme externe ;
  - docker compose run --rm backend pytest, avec des options sans effet de bord.
"""

import json
import re
import shlex
import sys

GIT_LECTURE = {"diff", "log", "show", "status", "merge-base", "ls-files", "blame"}
# --output écrit un fichier ; -c, --ext-diff et --textconv peuvent lancer un programme.
GIT_OPTIONS_INTERDITES = re.compile(r"^(-c|--output(=.*)?|--ext-diff|--textconv|--exec-path.*)$")

PYTEST = ["docker", "compose", "run", "--rm", "backend", "pytest"]
PYTEST_OPTIONS = {"-q", "-v", "-vv", "-x", "-ra", "-rA", "-l",
                  "--tb=short", "--tb=line", "--tb=no", "--tb=long", "-p", "no:cacheprovider"}
PYTEST_EXPRESSION_K = re.compile(r"^[\w ()]+$")
PYTEST_CHEMIN = re.compile(r"^tests/[\w/.\-]*(::[\w\[\]\-]+)*$")

# Enchaîner, rediriger ou substituer permettrait de glisser une seconde commande.
METACARACTERES = re.compile(r"[;&|<>`$\n\\]")


def refuser(raison: str) -> None:
    sys.stderr.reconfigure(encoding="utf-8")  # sous Windows, la sortie n'est pas UTF-8 par défaut
    print(f"Commande refusée par le hook lecture seule du relecteur : {raison}", file=sys.stderr)
    sys.exit(2)


def verifier_git(arguments: list[str]) -> None:
    if not arguments or arguments[0] not in GIT_LECTURE:
        refuser(f"seules ces sous-commandes git sont permises : {', '.join(sorted(GIT_LECTURE))}.")
    for argument in arguments[1:]:
        if GIT_OPTIONS_INTERDITES.match(argument):
            refuser(f"l'option git {argument!r} peut écrire un fichier ou lancer un programme.")


def verifier_pytest(arguments: list[str]) -> None:
    attend_expression = attend_plugin = False
    for argument in arguments:
        if attend_expression:
            if not PYTEST_EXPRESSION_K.match(argument):
                refuser(f"expression -k non autorisée : {argument!r}.")
            attend_expression = False
        elif attend_plugin:
            if argument != "no:cacheprovider":
                refuser("-p n'est permis qu'avec no:cacheprovider.")
            attend_plugin = False
        elif argument == "-k":
            attend_expression = True
        elif argument == "-p":
            attend_plugin = True
        elif argument not in PYTEST_OPTIONS and not (PYTEST_CHEMIN.match(argument) and ".." not in argument):
            refuser(f"option pytest non autorisée : {argument!r}.")
    if attend_expression or attend_plugin:
        refuser("option pytest incomplète.")


def main() -> None:
    try:
        appel = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        refuser("entrée du hook illisible.")
    if appel.get("tool_name") != "Bash":
        sys.exit(0)

    commande = str(appel.get("tool_input", {}).get("command", "")).strip()
    if METACARACTERES.search(commande):
        refuser("une seule commande à la fois, sans ; & | < > $ ` ni redirection.")
    try:
        mots = shlex.split(commande)
    except ValueError:
        refuser("commande mal formée.")

    if mots[:1] == ["git"]:
        verifier_git(mots[1:])
    elif mots[: len(PYTEST)] == PYTEST:
        verifier_pytest(mots[len(PYTEST):])
    else:
        refuser("seules les lectures git et « docker compose run --rm backend pytest » sont permises.")
    sys.exit(0)


if __name__ == "__main__":
    main()
