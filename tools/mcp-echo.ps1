[Console]::InputEncoding  = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

while ($null -ne ($line = [Console]::In.ReadLine())) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    try {
        $req = $line | ConvertFrom-Json
    } catch {
        continue
    }

    $id = $req.id
    $method = $req.method

    if ($method -eq "initialize") {
        $res = @{
            jsonrpc = "2.0"
            id      = $id
            result  = @{
                protocolVersion = "2024-11-05"
                capabilities    = @{ tools = @{} }
                serverInfo      = @{ name = "mcp-echo-ps"; version = "1.0.0" }
            }
        } | ConvertTo-Json -Depth 10 -Compress
        [Console]::Out.WriteLine($res)
        [Console]::Out.Flush()
    }
    elseif ($method -eq "tools/list") {
        $res = @{
            jsonrpc = "2.0"
            id      = $id
            result  = @{
                tools = @(
                    @{
                        name        = "echo"
                        description = "Echoes back the provided message"
                        inputSchema = @{
                            type       = "object"
                            properties = @{
                                message = @{ type = "string"; description = "Text to echo" }
                            }
                            required   = @("message")
                        }
                    },
                    @{
                        name        = "get_time"
                        description = "Returns the current local date and time"
                        inputSchema = @{
                            type       = "object"
                            properties = @{}
                        }
                    },
                    @{
                        name        = "calculate"
                        description = "Performs basic arithmetic on two numbers"
                        inputSchema = @{
                            type       = "object"
                            properties = @{
                                a         = @{ type = "number"; description = "First number" }
                                b         = @{ type = "number"; description = "Second number" }
                                operation = @{ type = "string"; enum = @("add", "subtract", "multiply", "divide") }
                            }
                            required   = @("a", "b", "operation")
                        }
                    }
                )
            }
        } | ConvertTo-Json -Depth 10 -Compress
        [Console]::Out.WriteLine($res)
        [Console]::Out.Flush()
    }
    elseif ($method -eq "tools/call") {
        $toolName = $req.params.name
        $argsObj  = $req.params.arguments
        $text     = ""

        if ($toolName -eq "echo") {
            $text = "Echo: $($argsObj.message)"
        }
        elseif ($toolName -eq "get_time") {
            $text = "Current time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')"
        }
        elseif ($toolName -eq "calculate") {
            $a = [double]$argsObj.a
            $b = [double]$argsObj.b
            switch ($argsObj.operation) {
                "add"      { $text = [string]($a + $b) }
                "subtract" { $text = [string]($a - $b) }
                "multiply" { $text = [string]($a * $b) }
                "divide"   { $text = if ($b -ne 0) { [string]($a / $b) } else { "Error: Division by zero" } }
            }
        }

        $res = @{
            jsonrpc = "2.0"
            id      = $id
            result  = @{
                content = @(
                    @{ type = "text"; text = $text }
                )
            }
        } | ConvertTo-Json -Depth 10 -Compress
        [Console]::Out.WriteLine($res)
        [Console]::Out.Flush()
    }
}