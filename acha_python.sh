# Fonte (source) deste arquivo pra achar um Python 3.9+ DO SISTEMA (só o instalar.sh precisa).
# No Windows, "python3" costuma ser o atalho da Microsoft Store que não roda nada: testamos de verdade.
acha_python() {
  local c
  for c in python3 python "py -3"; do
    if $c -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then echo "$c"; return 0; fi
  done
  return 1
}
