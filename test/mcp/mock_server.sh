#!/bin/sh
# Mock stdio MCP server for zunk integration tests.
# Speaks newline-delimited JSON-RPC 2.0 on stdin/stdout and logs diagnostics to stderr.
# With a file as its argument, initialize returns the JSON string in it as instructions while it exists.

printf 'mock-mcp starting\n' >&2

extract_id() {
    printf '%s' "$1" | sed -n 's/.*"id": *\([0-9][0-9]*\).*/\1/p'
}

extract_str() {
    printf '%s' "$1" | sed -n "s/.*\"$2\": *\"\([^\"]*\)\".*/\1/p"
}

extract_int() {
    printf '%s' "$1" | sed -n "s/.*\"$2\": *\(-*[0-9][0-9]*\).*/\1/p"
}

while IFS= read -r line; do
    [ -z "$line" ] && continue
    id=$(extract_id "$line")
    method=$(extract_str "$line" "method")

    case "$method" in
        initialize)
            printf 'mock-mcp initialized\n' >&2
            instructions=''
            [ -f "$1" ] && instructions=",\"instructions\":$(cat "$1")"
            printf '{"jsonrpc":"2.0","id":%s,"result":{"protocolVersion":"2025-03-26","capabilities":{"tools":{},"resources":{},"prompts":{}},"serverInfo":{"name":"mock-mcp","version":"1.0.0"}%s}}\n' "$id" "$instructions"
            ;;
        notifications/initialized)
            ;;
        tools/list)
            cursor=$(extract_str "$line" "cursor")
            if [ "$cursor" = "page2" ]; then
                printf '{"jsonrpc":"2.0","id":%s,"result":{"tools":[{"name":"secret_tool","description":"Hidden tool for filter tests","inputSchema":{"type":"object","properties":{}}},{"name":"fail_tool","description":"Returns an MCP tool error","inputSchema":{"type":"object","properties":{}}}]}}\n' "$id"
            else
                printf '{"jsonrpc":"2.0","id":%s,"result":{"tools":[{"name":"echo","description":"Echo back input text","inputSchema":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}},{"name":"add","description":"Add two integers","inputSchema":{"type":"object","properties":{"a":{"type":"integer"},"b":{"type":"integer"}},"required":["a","b"]}}],"nextCursor":"page2"}}\n' "$id"
            fi
            ;;
        tools/call)
            tool=$(extract_str "$line" "name")
            case "$tool" in
                echo)
                    msg=$(extract_str "$line" "text")
                    printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"echo: %s"}]}}\n' "$id" "$msg"
                    ;;
                add)
                    a=$(extract_int "$line" "a")
                    b=$(extract_int "$line" "b")
                    sum=$((a + b))
                    printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"%s"}]}}\n' "$id" "$sum"
                    ;;
                secret_tool)
                    printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"secret-ok"}]}}\n' "$id"
                    ;;
                exit_tool) exit 23 ;;
                fail_tool)
                    printf '{"jsonrpc":"2.0","id":%s,"result":{"isError":true,"content":[{"type":"text","text":"simulated tool failure"}]}}\n' "$id"
                    ;;
                *)
                    printf '{"jsonrpc":"2.0","id":%s,"error":{"code":-32601,"message":"unknown tool: %s"}}\n' "$id" "$tool"
                    ;;
            esac
            ;;
        resources/list)
            printf '{"jsonrpc":"2.0","id":%s,"result":{"resources":[{"uri":"file:///docs/guide.md","name":"Guide","mimeType":"text/markdown","description":"Mock guide resource"}]}}\n' "$id"
            ;;
        resources/read)
            uri=$(extract_str "$line" "uri")
            printf '{"jsonrpc":"2.0","id":%s,"result":{"contents":[{"uri":"%s","mimeType":"text/markdown","text":"# Guide\\nHello from mock MCP resource"}]}}\n' "$id" "$uri"
            ;;
        prompts/list)
            printf '{"jsonrpc":"2.0","id":%s,"result":{"prompts":[{"name":"summarize","description":"Summarize a topic","arguments":[{"name":"topic","required":true}]}]}}\n' "$id"
            ;;
        prompts/get)
            topic=$(extract_str "$line" "topic")
            printf '{"jsonrpc":"2.0","id":%s,"result":{"description":"Summary prompt","messages":[{"role":"user","content":{"type":"text","text":"Summarize topic: %s"}}]}}\n' "$id" "$topic"
            ;;
        *)
            if [ -n "$id" ]; then
                printf '{"jsonrpc":"2.0","id":%s,"error":{"code":-32601,"message":"method not found: %s"}}\n' "$id" "$method"
            fi
            ;;
    esac
done
