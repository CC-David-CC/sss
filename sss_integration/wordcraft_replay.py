"""Replay generated references against an explicitly supplied native WordCraft CLI."""

from pathlib import Path
import argparse, json, os, subprocess, tempfile, zipfile
from xml.etree import ElementTree as ET
from sss.suites.wordcraft import example
from sss.records import file_sha256


def replay(cli):
    cli = cli.resolve(strict=True)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        env = dict(
            HOME=temp,
            PATH=os.defpath,
            XDG_CONFIG_HOME=temp,
            XDG_DATA_HOME=temp,
            XDG_CACHE_HOME=temp,
            XDG_RUNTIME_DIR=temp,
            TMPDIR=temp,
        )
        with subprocess.Popen(
            [
                cli,
                "mcp",
                "--headless",
                "--automation-read-root",
                root,
                "--automation-write-root",
                root,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            cwd=temp,
            env=env,
        ) as proc:
            counter = 0

            def rpc(method, **params):
                nonlocal counter
                counter += 1
                item = dict(jsonrpc="2.0", method=method, params=params)
                if method != "notifications/initialized":
                    item["id"] = counter
                proc.stdin.write(json.dumps(item) + "\n")
                proc.stdin.flush()
                if "id" not in item:
                    return
                data = json.loads(proc.stdout.readline())
                if data.get("id") != counter or "error" in data:
                    raise RuntimeError(method)
                return data["result"]

            rpc(
                "initialize",
                protocolVersion="2025-06-18",
                capabilities={},
                clientInfo=dict(name="sss", version="1"),
            )
            rpc("notifications/initialized")
            tools = {t["name"]: t for t in rpc("tools/list")["tools"]}
            calls = []

            def call(skill, doc=None, **bindings):
                act = example("native-smoke", skill, 1, 0)["expected"]
                name = act["name"]
                args = act["arguments"]
                if doc is not None:
                    args["doc"] = doc
                args.update(bindings)
                schema = tools[name]["inputSchema"]
                if (
                    not set(schema.get("required", []))
                    <= set(args)
                    <= set(schema["properties"])
                ):
                    raise ValueError(name)
                reply = rpc("tools/call", name=name, arguments=args)
                value = reply["content"][0]["text"]
                if reply.get("isError"):
                    raise RuntimeError(skill, value[:180])
                calls.append(skill)
                try:
                    return json.loads(value)
                except ValueError:
                    return value

            first = call("create")["id"]
            call("write", first, text="First note")
            second = call("create")["id"]
            call("write", second, text="Second note")
            call("select", first, text="First")
            call("bold", first)
            call("undo", first)
            call("redo", first)
            if call("read", second)["text"].strip() != "Second note":
                raise ValueError("Other document changed")
            if call("inspect", first)["blocks"][0]["text"] != "First note":
                raise ValueError("Wrong document")
            path = root / "Note.docx"
            call("save", first, path=str(path))
            with zipfile.ZipFile(path) as f:
                xml = ET.fromstring(f.read("word/document.xml"))
            if not any(
                "First" in "".join(r.itertext()) and r.find(".//{*}b") is not None
                for r in xml.findall(".//{*}r")
            ):
                raise ValueError("Missing bold text")
            reloaded = call("open", path=str(path))["id"]
            if call("read", reloaded)["text"].strip() != "First note":
                raise ValueError("Wrong text")
            proc.stdin.close()
            proc.wait(timeout=10)
            return dict(
                cli=file_sha256(cli),
                tools=len(tools),
                skills=sorted(set(calls)),
                calls=len(calls),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cli", type=Path)
    print(json.dumps(replay(parser.parse_args().cli)))
