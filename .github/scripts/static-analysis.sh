#!/usr/bin/env bash
set -euo pipefail

report=${1:-static-analysis.md}
output=$(mktemp)
trap 'rm -f -- "$output"' EXIT

{
    printf '# Результаты статического анализа и тестов\n\n'
    printf -- '- Python: %s\n' "$(python --version)"
    java_version=$(java -version 2>&1)
    printf -- '- Java: %s\n' "${java_version%%$'\n'*}"
    if [[ -n ${GITHUB_SHA:-} ]]; then
        printf -- '- Commit: `%s`\n' "$GITHUB_SHA"
    fi
} > "$report"

run_check() {
    local title=$1 status=0
    shift
    printf '\n%s\n' "$title"
    if "$@" 2>&1 | tee "$output"; then
        status=0
    else
        status=$?
    fi

    {
        printf '\n## %s\n\n' "$title"
        printf 'Код выхода — `%d`\n\n' "$status"
        printf '~~~text\n'
        if [[ -s $output ]]; then
            cat "$output"
        else
            printf '(без вывода)\n'
        fi
        printf '~~~\n'
    } >> "$report"

    return "$status"
}

run_check '1. Black' black --check --diff src
run_check '2. Flake8' flake8 src --extend-ignore=CCR001
run_check '3. Когнитивная сложность' flake8 src --select=CCR001 --max-cognitive-complexity=7
run_check '4. Pyrefly' pyrefly check --python-interpreter-path "$(command -v python)"
run_check '5. Vulture' vulture src vulture_whitelist.py
run_check '6. Bandit' bandit -r src
run_check '7. Pytest' python -m pytest -q
