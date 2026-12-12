import os
import shutil
import time
import pytest
from subprocess import Popen, PIPE, STDOUT, TimeoutExpired
from pathlib import Path
from random import randint

from ru.hse.client.Client import Client


def _wait_for_server(process: Popen, log_path: Path, timeout_s: float = 12.0) -> None:
    deadline = time.monotonic() + timeout_s
    ready = "Server is running on http://localhost:7000"
    while time.monotonic() < deadline and process.poll() is None:
        if ready in log_path.read_text(encoding="utf-8", errors="replace"):
            return
        time.sleep(0.1)
    output = log_path.read_text(encoding="utf-8", errors="replace")
    raise RuntimeError(f"Server did not become ready:\n{output}")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = shutil.which("java")
        if java is None:
            pytest.fail("Java 17+ is required for the system tests")

        workdir = tmp_path_factory.mktemp("account-server")
        log_path = workdir / "server.log"
        with log_path.open("w", encoding="utf-8") as log:
            process = Popen(
                [java, "-jar", str(jar_path)],
                cwd=workdir,
                stdin=PIPE,
                stdout=log,
                stderr=STDOUT,
                text=True,
            )
            try:
                _wait_for_server(process, log_path)
                yield "local-server"
            finally:
                try:
                    process.communicate(input="stop\n", timeout=5)
                except TimeoutExpired:
                    process.kill()
                    process.communicate()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        #arrange
        rand_value = randint(0, 2000)
        login = f"loginRegisterCorrect_{rand_value}"

        #act
        account = self.client.register(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        #arrange
        rand_value = randint(0, 2000)
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        #act
        account = self.client.login(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
