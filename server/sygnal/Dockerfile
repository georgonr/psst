# PSST (R-2701 F, DECISIONS D133): Sygnal v0.15.1 + APNs push type "pushtotalk" (Apple PushToTalk framework).
# Sygnal's push_type whitelist and aioapns' PushType enum predate PushToTalk; this adds the one value and nothing else.
FROM docker.io/matrixdotorg/sygnal:v0.15.1
RUN set -eu; \
    d="$(python -c 'import os,aioapns;print(os.path.dirname(aioapns.__file__))')"; \
    s="$(python -c 'import os,sygnal;print(os.path.dirname(sygnal.__file__))')"; \
    grep -q 'PUSHTOTALK' "$d/common.py" || sed -i 's/^    LIVEACTIVITY = "liveactivity"$/    LIVEACTIVITY = "liveactivity"\n    PUSHTOTALK = "pushtotalk"/' "$d/common.py"; \
    grep -q '"pushtotalk"' "$s/apnspushkin.py" || sed -i 's/^        "mdm": PushType.MDM,$/        "mdm": PushType.MDM,\n        "pushtotalk": PushType.PUSHTOTALK,/' "$s/apnspushkin.py"; \
    python -c 'from aioapns.common import PushType; from sygnal.apnspushkin import ApnsPushkin as A; assert A.APNS_PUSH_TYPES["pushtotalk"] is PushType.PUSHTOTALK'
