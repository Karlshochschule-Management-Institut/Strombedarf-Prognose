A3=GRUPPENAUFGABE.md
[ -L "${WORKSPACE_ROOT}/team/${A3}" ] && rm "${WORKSPACE_ROOT}/team/${A3}"
[ -f "${WORKSPACE_ROOT}/team/${A3}" ] || ln -s "${WORKSPACE_ROOT}/team/${PROJECT_LANGUAGE}/${A3}" "${WORKSPACE_ROOT}/team/${A3}"
