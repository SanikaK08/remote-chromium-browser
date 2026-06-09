import os
from pathlib import Path
import docker
from docker.errors import ImageNotFound, DockerException


class DockerManager:
    def __init__(self):
        self.client = None
        self.built = False

    def get_client(self):
        if self.client is None:
            try:
                self.client = docker.from_env()
            except DockerException as e:
                raise RuntimeError(f"Cannot connect to Docker daemon: {e}")
        return self.client

    def ensure_image(self):
        client = self.get_client()
        try:
            client.images.get("browser-instance:latest")
            self.built = True
            return
        except ImageNotFound:
            pass

        # Compute container context path relative to this file
        repo_root = Path(__file__).resolve().parents[1]
        path = repo_root / "container"
        if not path.exists():
            raise RuntimeError(f"Container build path does not exist: {path}")

        print(f"Building container image from: {path}")
        # docker sdk expects a string path
        client.images.build(path=str(path), tag="browser-instance:latest")
        self.built = True

    def start_container(self, session_id: str) -> str:
        client = self.get_client()
        # ensure image exists (build if necessary)
        self.ensure_image()
        # Use host.docker.internal so container can reach host on Windows/macOS
        backend_ws = f"ws://host.docker.internal:8000/ws/container/{session_id}"
        env = {
            "SESSION_ID": session_id,
            "BACKEND_WS_URL": backend_ws,
        }
        container = client.containers.run(
            "browser-instance:latest",
            environment=env,
            detach=True,
            name=f"browser_{session_id[:8]}",
        )
        return container.id

    def stop_container(self, container_id: str) -> bool:
        try:
            client = self.get_client()
            c = client.containers.get(container_id)
            c.remove(force=True)
            return True
        except Exception as e:
            print("Error stopping container:", e)
            return False
