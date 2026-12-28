#!/usr/bin/env python3
"""Portable mock stdio LSP server speaking Content-Length framed JSON-RPC 2.0."""

import json
import sys
import time


def send_raw(payload: dict, split_chunks: bool = False) -> None:
    body = json.dumps(payload).encode("utf-8")
    frame = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body
    if split_chunks and len(frame) > 12:
        mid1 = len(frame) // 3
        mid2 = (len(frame) * 2) // 3
        for part in (frame[:mid1], frame[mid1:mid2], frame[mid2:]):
            sys.stdout.buffer.write(part)
            sys.stdout.buffer.flush()
            time.sleep(0.01)
        return
    sys.stdout.buffer.write(frame)
    sys.stdout.buffer.flush()


def send_multi(payloads: list) -> None:
    buf = bytearray()
    for p in payloads:
        body = json.dumps(p).encode("utf-8")
        buf.extend(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
        buf.extend(body)
    sys.stdout.buffer.write(bytes(buf))
    sys.stdout.buffer.flush()


def read_frame():
    header = bytearray()
    while True:
        ch = sys.stdin.buffer.read(1)
        if not ch:
            return None
        header.extend(ch)
        if header.endswith(b"\r\n\r\n"):
            break

    content_len = None
    for line in header[:-4].decode("ascii", errors="replace").split("\r\n"):
        if ":" in line:
            k, v = line.split(":", 1)
            if k.strip().lower() == "content-length":
                content_len = int(v.strip())
    if content_len is None:
        raise ValueError("Missing Content-Length header")

    body = bytearray()
    while len(body) < content_len:
        chunk = sys.stdin.buffer.read(content_len - len(body))
        if not chunk:
            return None
        body.extend(chunk)
    return json.loads(body.decode("utf-8"))


def find_token_pos(text: str, token: str):
    for line_idx, line in enumerate(text.splitlines()):
        col_idx = line.find(token)
        if col_idx >= 0:
            return line_idx, col_idx
    return None


def compute_diagnostics(text: str) -> list:
    diags = []
    for line_idx, line in enumerate(text.splitlines()):
        err_col = line.find("ERROR_TOKEN")
        if err_col >= 0:
            diags.append({
                "range": {
                    "start": {"line": line_idx, "character": err_col},
                    "end": {"line": line_idx, "character": err_col + len("ERROR_TOKEN")},
                },
                "severity": 1,
                "code": "E100",
                "source": "mock-lsp",
                "message": "unexpected ERROR_TOKEN (caf\u00e9)",
            })
        warn_col = line.find("WARN_TOKEN")
        if warn_col >= 0:
            diags.append({
                "range": {
                    "start": {"line": line_idx, "character": warn_col},
                    "end": {"line": line_idx, "character": warn_col + len("WARN_TOKEN")},
                },
                "severity": 2,
                "source": "mock-lsp",
                "message": "discouraged WARN_TOKEN",
            })
    return diags


def main() -> int:
    sys.stderr.write("mock-lsp booting\n")
    sys.stderr.flush()

    # how it behaves: "pull" answers for diagnostics and never sends them, and knows no symbols of a project, "mute" says nothing of them,
    # "load" works on something first, "stuck" does so without an end, and "alone" takes no folders
    modes = set(sys.argv[1:])
    folders = []
    told = []
    docs = {}
    shutdown_seen = False
    pending_init_id = None
    awaited_server_reqs = set()

    while True:
        msg = read_frame()
        if msg is None:
            break

        method = msg.get("method")
        msg_id = msg.get("id")
        params = msg.get("params") or {}

        # Response to a server-to-client request
        if method is None and msg_id is not None:
            awaited_server_reqs.discard(msg_id)
            if pending_init_id is not None and not awaited_server_reqs:
                init_reply = {
                    "jsonrpc": "2.0",
                    "id": pending_init_id,
                    "result": {
                        "capabilities": {
                            "textDocumentSync": 1,
                            "hoverProvider": True,
                            "definitionProvider": True,
                            "referencesProvider": True,
                            "documentSymbolProvider": True,
                            **({} if "pull" in modes else {"workspaceSymbolProvider": True}),
                            "renameProvider": True,
                            **({"diagnosticProvider": {"interFileDependencies": True}} if "pull" in modes else {}),
                            **({} if "alone" in modes else {"workspace": {"workspaceFolders": {"supported": True, "changeNotifications": True}}}),
                        }
                    },
                }
                pending_init_id = None
                send_raw(init_reply, split_chunks=True)
            continue

        if method == "initialize":
            pending_init_id = msg_id
            folders = [f["uri"] for f in params.get("workspaceFolders") or []]
            awaited_server_reqs = {9001, 9002}
            # Exercise server-to-client requests during initialize handshake
            send_raw({
                "jsonrpc": "2.0",
                "id": 9001,
                "method": "workspace/configuration",
                "params": {"items": [{"section": "mock"}]},
            })
            send_raw({
                "jsonrpc": "2.0",
                "id": 9002,
                "method": "client/registerCapability",
                "params": {"registrations": [{"id": "watch", "method": "workspace/didChangeWatchedFiles"}]},
            })
            continue

        if method == "initialized":
            sys.stderr.write("mock-lsp initialized\n")
            sys.stderr.flush()
            if modes & {"load", "stuck"}:
                send_raw({"jsonrpc": "2.0", "method": "$/progress", "params": {"token": 1, "value": {"kind": "begin", "title": "Loading", "message": "crates"}}})
            if "load" in modes:
                time.sleep(0.5)
                send_raw({"jsonrpc": "2.0", "method": "$/progress", "params": {"token": 1, "value": {"kind": "end"}}})
            continue

        if method == "workspace/didChangeWorkspaceFolders":
            folders += [f["uri"] for f in params["event"]["added"]]
            continue

        if method == "workspace/didChangeWatchedFiles":
            told += [f"{c['type']}:{c['uri'].rsplit('/', 1)[-1]}" for c in params["changes"]]
            continue

        if method == "textDocument/diagnostic":
            uri = params["textDocument"]["uri"]
            send_raw({"jsonrpc": "2.0", "id": msg_id, "result": {"kind": "full", "items": compute_diagnostics(docs[uri]["text"])}})
            continue

        if method == "textDocument/didOpen":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            text = td.get("text", "")
            version = td.get("version", 1)
            docs[uri] = {"text": text, "version": version}
            diags = compute_diagnostics(text)
            # Send log + publishDiagnostics in a single write to test multi-frame chunking
            if modes & {"pull", "mute"}:
                continue
            send_multi([
                {"jsonrpc": "2.0", "method": "window/logMessage", "params": {"type": 3, "message": f"opened {uri}"}},
                {"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics", "params": {"uri": uri, "diagnostics": diags}},
            ])
            continue

        if method == "textDocument/didChange":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            version = td.get("version", 1)
            changes = params.get("contentChanges") or []
            text = changes[-1].get("text", "") if changes else ""
            docs[uri] = {"text": text, "version": version}
            diags = compute_diagnostics(text)
            if modes & {"pull", "mute"}:
                continue
            send_raw({
                "jsonrpc": "2.0",
                "method": "textDocument/publishDiagnostics",
                "params": {"uri": uri, "diagnostics": diags},
            })
            continue

        if method == "textDocument/didClose":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            docs.pop(uri, None)
            send_raw({
                "jsonrpc": "2.0",
                "method": "textDocument/publishDiagnostics",
                "params": {"uri": uri, "diagnostics": []},
            })
            continue

        if method == "textDocument/hover":
            td = params.get("textDocument") or {}
            pos = params.get("position") or {}
            uri = td.get("uri", "")
            doc = docs.get(uri, {"text": "", "version": 0})
            line = pos.get("line", 0)
            char = pos.get("character", 0)
            send_raw({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "contents": {
                        "kind": "markdown",
                        "value": f"```mach\nfun helper(x: i64) i64\n```\nDoc v{doc['version']} at {line}:{char}",
                    },
                    "range": {
                        "start": {"line": line, "character": char},
                        "end": {"line": line, "character": char + 6},
                    },
                },
            })
            continue

        if method == "textDocument/definition":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            target_uri = uri
            if uri.endswith("/main.mach"):
                target_uri = uri[:-len("/main.mach")] + "/lib.mach"
            send_raw({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": [{
                    "uri": target_uri,
                    "range": {
                        "start": {"line": 0, "character": 4},
                        "end": {"line": 0, "character": 10},
                    },
                }],
            })
            continue

        if method == "textDocument/references":
            td = params.get("textDocument") or {}
            pos = params.get("position") or {}
            ctx = params.get("context") or {}
            uri = td.get("uri", "")
            include_decl = ctx.get("includeDeclaration", True)
            refs = []
            if include_decl:
                refs.append({
                    "uri": uri,
                    "range": {"start": {"line": 0, "character": 4}, "end": {"line": 0, "character": 10}},
                })
            refs.append({
                "uri": uri,
                "range": {"start": {"line": pos.get("line", 0), "character": pos.get("character", 0)}, "end": {"line": pos.get("line", 0), "character": pos.get("character", 0) + 6}},
            })
            send_raw({"jsonrpc": "2.0", "id": msg_id, "result": refs})
            continue

        if method == "textDocument/documentSymbol":
            send_raw({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": [{
                    "name": "main",
                    "kind": 2,
                    "range": {"start": {"line": 0, "character": 0}, "end": {"line": 5, "character": 1}},
                    "selectionRange": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 4}},
                    "children": [{
                        "name": "helper",
                        "kind": 12,
                        "detail": "fun(i64) i64",
                        "range": {"start": {"line": 1, "character": 0}, "end": {"line": 3, "character": 1}},
                        "selectionRange": {"start": {"line": 1, "character": 4}, "end": {"line": 1, "character": 10}},
                    }],
                }],
            })
            continue

        if method == "workspace/symbol":
            query = params.get("query", "")
            if query == "what do you know":
                names = [f"folder {f.rsplit('/', 1)[-1]}" for f in folders] + [f"told {x}" for x in told]
                send_raw({"jsonrpc": "2.0", "id": msg_id, "result": [{"name": n, "kind": 1} for n in names]})
                continue
            first_uri = next(iter(docs.keys()), "file:///workspace/src/main.mach")
            symbols = []
            if query in ("", "helper", "help"):
                symbols.append({
                    "name": "helper",
                    "kind": 12,
                    "containerName": "main",
                    "location": {
                        "uri": first_uri,
                        "range": {"start": {"line": 1, "character": 4}, "end": {"line": 1, "character": 10}},
                    },
                })
            send_raw({"jsonrpc": "2.0", "id": msg_id, "result": symbols})
            continue

        if method == "textDocument/rename":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            new_name = params.get("newName", "renamed")
            changes = {}
            for doc_uri, doc in docs.items():
                edits = []
                for line_idx, line in enumerate(doc["text"].splitlines()):
                    idx = 0
                    while True:
                        found = line.find("helper", idx)
                        if found < 0:
                            break
                        edits.append({
                            "range": {
                                "start": {"line": line_idx, "character": found},
                                "end": {"line": line_idx, "character": found + len("helper")},
                            },
                            "newText": new_name,
                        })
                        idx = found + len("helper")
                if edits:
                    changes[doc_uri] = edits
            if not changes:
                changes[uri] = [{
                    "range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 6}},
                    "newText": new_name,
                }]
            send_raw({"jsonrpc": "2.0", "id": msg_id, "result": {"changes": changes}})
            continue

        if method == "shutdown":
            shutdown_seen = True
            send_raw({"jsonrpc": "2.0", "id": msg_id, "result": None})
            continue

        if method == "exit":
            return 0 if shutdown_seen else 1

        if msg_id is not None:
            send_raw({
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            })

    return 0


if __name__ == "__main__":
    sys.exit(main())
