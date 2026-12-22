"""Starts the whole Kubernetes cluster on this PC. It needs Docker Desktop and nothing else.

    python cluster/cluster.py start     create the cluster, update it after a change, or bring it back after a restart of the PC
    python cluster/cluster.py add       put all experiments into the queue
    python cluster/cluster.py table     show the results so far
    python cluster/cluster.py stop      stop it. The results stay, and start brings it back
    python cluster/cluster.py kubectl get pods      any kubectl command, for this cluster

The cluster is k3s, a small Kubernetes that fits into one Docker container.
"""

import secrets
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).parent.parent
ACCESS = PROJECT / "runs" / "cluster-access.yaml"  # the key to the cluster. runs/ is never committed
NAME = "storm-pilot-cluster"
K3S = "rancher/k3s:v1.33.4-k3s1"
IMAGE = "storm-pilot:latest"


def start() -> None:
    run("docker", "build", "-q", "-f", "cluster/Dockerfile", "-t", IMAGE, ".")
    if not container_exists():
        create_container()
    run("docker", "start", NAME)
    wait_until_ready()
    copy_image()
    kubectl("apply", "-f", "cluster/kubernetes/namespace.yaml")
    create_password()
    kubectl("apply", "-k", "cluster/kubernetes")
    # The image always has the same name, so Kubernetes doesn't notice a new one by itself.
    kubectl("rollout", "restart", "deployment/workers", "deployment/scoreboard")
    for part in ("statefulset/database", "deployment/scoreboard", "deployment/workers", "deployment/grafana"):
        kubectl("rollout", "status", part, "--timeout=300s")
    print("\nReady. Grafana: http://localhost:3000")


def create_container() -> None:
    """Only this PC can reach the two ports. privileged is needed, because k3s starts containers inside a container."""
    run(
        "docker", "run", "-d", "--name", NAME, "--hostname", NAME, "--privileged",
        "--tmpfs", "/run", "--tmpfs", "/var/run",
        "-v", f"{NAME}:/var/lib/rancher/k3s",
        "-p", "127.0.0.1:6550:6443",
        "-p", "127.0.0.1:3000:30300",
        K3S, "server", "--disable=traefik", "--disable=metrics-server", "--tls-san=127.0.0.1",
        # Docker may give the container another address after a restart. The part for network rules then stops everything, and
        # we have no such rules.
        "--disable-network-policy",
    )  # fmt: skip


def wait_until_ready() -> None:
    for _ in range(60):
        access = run("docker", "exec", NAME, "cat", "/etc/rancher/k3s/k3s.yaml", quiet=True, check=False)
        if access.returncode == 0:
            ACCESS.parent.mkdir(exist_ok=True)
            ACCESS.write_text(access.stdout.replace("127.0.0.1:6443", "127.0.0.1:6550"))
            if " Ready" in kubectl("get", "nodes", quiet=True, check=False).stdout:
                return
        time.sleep(2)
    sys.exit(f"The cluster didn't start. Look at: docker logs {NAME}")


def copy_image() -> None:
    """The cluster can't see the images of Docker Desktop, so it gets a copy."""
    save = subprocess.Popen(["docker", "save", IMAGE], stdout=subprocess.PIPE)
    subprocess.run(["docker", "exec", "-i", NAME, "ctr", "images", "import", "-"], stdin=save.stdout, check=True)
    if save.wait() != 0:
        sys.exit("Docker couldn't save the image")


def create_password() -> None:
    """A random password for the database. It exists only inside the cluster."""
    if kubectl("get", "secret", "database", quiet=True, check=False).returncode == 0:
        return
    password = secrets.token_hex(16)
    secret = f"""
apiVersion: v1
kind: Secret
metadata: {{ name: database, namespace: storm-pilot }}
stringData:
  password: {password}
  address: postgresql://storm:{password}@database:5432/storm
"""
    # Through stdin, because every program on this PC can read the arguments of a command.
    kubectl("create", "-f", "-", input=secret)


def container_exists() -> bool:
    return run("docker", "container", "inspect", NAME, quiet=True, check=False).returncode == 0


def kubectl(*arguments: str, **options) -> subprocess.CompletedProcess:
    return run("kubectl", "--kubeconfig", str(ACCESS), "-n", "storm-pilot", *arguments, **options)


def run(*command: str, quiet: bool = False, check: bool = True, input: str | None = None):
    return subprocess.run(command, cwd=PROJECT, capture_output=quiet, text=True, check=check, input=input)


def main() -> None:
    match sys.argv[1:]:
        case ["start"]:
            start()
        case ["stop"]:
            run("docker", "stop", NAME)
        case ["add" | "table" as command, *more]:
            kubectl("exec", "deployment/scoreboard", "--", "python", "-m", "storm_pilot.experiments", command, *more)
        case ["kubectl", *arguments]:
            sys.exit(kubectl(*arguments, check=False).returncode)
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main()
