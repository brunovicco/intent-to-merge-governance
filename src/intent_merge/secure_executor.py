"""Bounded execution for application fixtures and the legacy integrated adapter."""
from __future__ import annotations
import json, os, selectors, signal, subprocess, tempfile, time, uuid
from pathlib import Path
from .core import unique_json_members
from .verification import Executor as LegacyExecutor

def bounded_capture(command, payload, *, timeout, cwd, env=None, stdout_limit=2_000_000, stderr_limit=131072):
    """POSIX bounded pipe capture; no unbounded communicate() allocation.

    Docker container cleanup is the caller's responsibility. A process group
    is not a sandbox; descendants that escape it are outside this guarantee.
    """
    deadline=time.monotonic()+timeout
    with tempfile.TemporaryFile() as stdin:
        stdin.write(payload); stdin.seek(0)
        with subprocess.Popen(command,stdin=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=cwd,env=env,start_new_session=True) as p:
            completed=False
            try:
                with selectors.DefaultSelector() as sel:
                    buffers={'stdout':bytearray(),'stderr':bytearray()}
                    for stream,label in ((p.stdout,'stdout'),(p.stderr,'stderr')):sel.register(stream,selectors.EVENT_READ,label)
                    while sel.get_map():
                        remaining=deadline-time.monotonic()
                        if remaining<=0:raise subprocess.TimeoutExpired(command,timeout)
                        for k,_ in sel.select(remaining):
                            chunk=os.read(k.fileobj.fileno(),65536)
                            if not chunk:sel.unregister(k.fileobj);continue
                            buf=buffers[k.data];limit=stdout_limit if k.data=='stdout' else stderr_limit
                            if len(buf)+len(chunk)>limit:return 'output_limit',None
                            buf.extend(chunk)
                    remaining=deadline-time.monotonic()
                    if remaining<=0:raise subprocess.TimeoutExpired(command,timeout)
                    rc=p.wait(timeout=remaining);completed=True
                    if rc:return 'execution_failed',None
                    return 'ok',bytes(buffers['stdout'])
            finally:
                # Kill the group even if the leader exited but a descendant
                # retained a pipe. Only invoked for this newly created session.
                if not completed:
                    try:os.killpg(p.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                p.wait()


class Executor(LegacyExecutor):
    def metadata(self):
        from platform import python_version

        metadata = super().metadata()
        metadata["local_python_version"] = python_version() if self.backend == "local" else None
        metadata["interpreter_flags"] = ["-I", "-B"]
        return metadata

    def execute(self, source, worker, plan_data):
        with tempfile.TemporaryDirectory(prefix='itm-worker-') as tmp:
            d=Path(tmp); d.chmod(0o755)
            for n,content in [('candidate.py',source),('worker.py',worker)]:
                f=d/n; f.write_text(content); f.chmod(0o444)
            return self._capture(d, plan_data['cases'])

    def execute_package(self, files, module, context, adapter, cases, *, argv=()):
        with tempfile.TemporaryDirectory(prefix="itm-application-") as tmp:
            directory = Path(tmp)
            directory.chmod(0o755)
            worker = directory / "worker.py"
            worker.write_bytes(Path(__file__).with_name("application_worker.py").read_bytes())
            worker.chmod(0o444)
            for name, content in files.items():
                path = directory / "source" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
                path.chmod(0o444)
            configuration = {"module": module, "context": context, "adapter": adapter,
                             "cases": cases, "argv": argv}
            return self._capture(directory, configuration, application=True)

    def _capture(self, directory, payload, *, application=False):
        name = "itm-" + uuid.uuid4().hex
        command = self.command(directory, name)
        if application:
            command.pop()  # Legacy worker candidate path.
        try:
            status, output = bounded_capture(
                command, json.dumps(payload).encode(), timeout=self.timeout,
                cwd=directory, env={"PATH": os.environ.get("PATH", "")}
                if self.backend == "local" else None,
            )
            if status != "ok":
                return {"status": status, "observations": None}
            try:
                obs = json.loads(
                    output, object_pairs_hook=unique_json_members if application else None,
                    parse_constant=reject_constant,
                )
                if not application:
                    return {"status": "ok", "observations": obs}
                if isinstance(obs, dict) and set(obs) == {"status", "observations"}:
                    if obs["status"] == "ok" and isinstance(obs["observations"], dict):
                        return obs
                    if obs["status"] == "application_failed" and obs["observations"] is None:
                        return obs
                return {"status": "invalid_output", "observations": None}
            except (ValueError, RecursionError):
                return {"status": "invalid_output", "observations": None}
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "observations": None}
        except OSError:
            return {"status": "execution_failed", "observations": None}
        finally:
            if self.backend == "docker":
                try:
                    subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=5)
                except (OSError, subprocess.SubprocessError):
                    pass


def reject_constant(value):
    raise ValueError(value)
