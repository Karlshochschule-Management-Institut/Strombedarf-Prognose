A1=SELBSTLERNAUFGABE.md
A2=MITMACHTUTORIUM.md
A3=GRUPPENAUFGABE.md
for I in ${A1} ${A2}; do
  [ -L "${WORKSPACE_ROOT}/team/${I}" ] && rm "${WORKSPACE_ROOT}/team/${I}"
  [ -f "${WORKSPACE_ROOT}/taxi/${I}" ] || ln -s "${WORKSPACE_ROOT}/taxi/${PROJECT_LANGUAGE}/${I}" "${WORKSPACE_ROOT}/taxi/${I}"
done
[ -L "${WORKSPACE_ROOT}/team/${A3}" ] && rm "${WORKSPACE_ROOT}/team/${A3}"
[ -f "${WORKSPACE_ROOT}/team/${A3}" ] || ln -s "${WORKSPACE_ROOT}/team/${PROJECT_LANGUAGE}/${A3}" "${WORKSPACE_ROOT}/team/${A3}"
