# 판 올리기 전용: 실제 DB(bakerydemodb) 대신 사본(bakerydemodb-upgrade)을 쓴다.
from .dev import *  # noqa: F403, F401

DATABASES['default']['NAME'] = os.path.join(BASE_DIR, 'bakerydemodb-upgrade')  # noqa: F405
