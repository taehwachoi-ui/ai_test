"""하네스 전용 설정. 개발 설정을 그대로 쓰되, 테스트가 작업 디렉터리를 더럽히지 않게만 바꾼다."""
import atexit
import shutil
import tempfile

from bakerydemo.settings.dev import *  # noqa: F401,F403

# load_initial_data 가 미디어 파일을 복사하므로 임시 폴더로 돌린다.
MEDIA_ROOT = tempfile.mkdtemp(prefix="bakerydemo-harness-media-")
atexit.register(shutil.rmtree, MEDIA_ROOT, ignore_errors=True)

# 테스트 속도용. 동작 비교에는 영향이 없다.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
